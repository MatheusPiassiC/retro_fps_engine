"""Uso da sessão pela aplicação, com tempo e superfície fornecidos por ela."""

import subprocess
import sys
from math import pi
from pathlib import Path
from textwrap import dedent

import pygame
import pytest

from retro_fps import (
    MovementCommand,
    MovementConfig,
    PlayerState,
    SceneMaterials,
    Session,
    load_map,
)
from retro_fps.renderer import FLOOR_COLOR, WALL_X_COLOR, WALL_Y_COLOR

ROOM = Path(__file__).resolve().parents[1] / "maps" / "room.map"
CORRIDOR = ROOM.with_name("corridor.map")


def test_installed_api_loads_and_updates_without_pygame(tmp_path):
    script = dedent("""\
        import sys
        from math import isclose

        from retro_fps import (
            MovementCommand, MovementConfig, SceneMaterials, Session, load_map,
        )

        movement = MovementConfig()
        data = load_map(sys.argv[1], movement_config=movement)
        session = Session(
            data.world, data.player, movement_config=movement, materials=SceneMaterials()
        )
        state = session.update(MovementCommand(forward=1), 0.1)

        # Uma velocidade de 1 unidade/s por 0.1 s desloca 0.1 para leste.
        assert isclose(state.position[0], 2.6, rel_tol=0, abs_tol=1e-12)
        assert state.position[1] == 2.5 and state.angle == 0
        assert session.player is state
        assert data.player.position == (2.5, 2.5)
        assert "pygame" not in sys.modules
        """)
    result = subprocess.run(
        [sys.executable, "-I", "-c", script, str(ROOM)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr


def test_draw_reflects_rotation_without_opening_window():
    data = load_map(ROOM)
    movement = MovementConfig(turn_speed=5 * pi)
    session = Session(data.world, data.player, movement_config=movement)
    surface = pygame.Surface((21, 21))
    center = (10, 10)

    session.draw(surface)
    # De início, a coluna central olha a leste e encontra a face em x = 4.
    assert surface.get_at(center)[:3] == WALL_X_COLOR

    session.update(MovementCommand(turn=1), 0.1)
    session.draw(surface)
    # Em 0.1 s, 5*pi rad/s gira 90 graus para sul, onde a face está em y = 4.
    assert session.player.position == (2.5, 2.5)
    assert surface.get_at(center)[:3] == WALL_Y_COLOR
    assert not pygame.display.get_init()


def test_draw_uses_texture_column_after_rotation_without_opening_window():
    data = load_map(ROOM)
    start = PlayerState((2.375, 2.375), 0)
    texture = pygame.Surface((4, 1))
    east_color = (240, 160, 20)
    south_color = (100, 230, 80)
    texture.set_at((1, 0), east_color)
    texture.set_at((2, 0), south_color)
    session = Session(
        data.world,
        start,
        movement_config=MovementConfig(turn_speed=5 * pi),
        wall_texture=texture,
    )
    surface = pygame.Surface((1, 3))

    session.draw(surface)
    # A leste, o raio toca a face em y=2.375, na segunda coluna.
    assert surface.get_at((0, 1))[:3] == east_color

    session.update(MovementCommand(turn=1), 0.1)
    session.draw(surface)
    # Após 90° de giro, x=2.375 cai na terceira coluna, lida em x decrescente.
    assert surface.get_at((0, 1))[:3] == south_color
    assert not pygame.display.get_init()


@pytest.mark.parametrize(
    "position, angle, use_fallback, expected",
    [
        ((2.5, 1.5), pi / 2, True, (18, 90, 150)),
        ((1.5, 2.5), 0, True, (160, 35, 66)),
        ((1.5, 1.5), 0, True, (70, 200, 35)),
        ((1.5, 1.5), 0, False, WALL_X_COLOR),
    ],
)
def test_session_draw_selects_the_most_specific_texture(
    position, angle, use_fallback, expected
):
    # Os dois primeiros raios acertam (2, 2), pelas faces norte e oeste.
    # Da posição inicial, o raio a leste só encontra a parede em (7, 1).
    scene = load_map(CORRIDOR)
    cell_texture = pygame.Surface((1, 1))
    cell_texture.fill((160, 35, 66))
    face_texture = pygame.Surface((1, 1))
    face_texture.fill((18, 90, 150))
    fallback = pygame.Surface((1, 1)) if use_fallback else None
    if fallback is not None:
        fallback.fill((70, 200, 35))
    session = Session(
        scene.world,
        PlayerState(position, angle),
        wall_texture=fallback,
        materials=SceneMaterials(
            walls={(2, 2): cell_texture},
            wall_faces={(2, 2, "north"): face_texture},
        ),
    )
    surface = pygame.Surface((1, 3))
    session.draw(surface)
    assert surface.get_at((0, 1))[:3] == expected


def test_plane_materials_follow_translation_and_turn():
    scene = load_map(ROOM)
    floor = pygame.Surface((8, 8))
    ceiling = pygame.Surface((8, 8))
    south_ceiling = pygame.Surface((1, 1))
    floor.set_at((3, 2), (96, 20, 14))
    floor.set_at((7, 2), (143, 21, 27))
    ceiling.set_at((3, 2), (30, 135, 200))
    ceiling.set_at((7, 2), (14, 91, 162))
    south_ceiling.fill((145, 110, 40))
    session = Session(
        scene.world,
        PlayerState((1.25, 2.25), 0),
        field_of_view=pi / 2,
        materials=SceneMaterials(
            floors={(2, 2): floor},
            ceilings={(2, 2): ceiling, (1, 3): south_ceiling},
        ),
    )
    frame = pygame.Surface((9, 5))

    # Os raios centrais das linhas 0 e 4 encontram (2.375, 2.25).
    session.draw(frame)
    assert frame.get_at((4, 4))[:3] == (96, 20, 14)
    assert frame.get_at((4, 0))[:3] == (30, 135, 200)

    forward = MovementCommand(forward=1)
    for _ in range(5):
        session.update(forward, 0.1)
    # O avanço de 0.5 muda a amostra de x=2.375 para x=2.875.
    session.draw(frame)
    assert frame.get_at((4, 4))[:3] == (143, 21, 27)
    assert frame.get_at((4, 0))[:3] == (14, 91, 162)

    turn = MovementCommand(turn=1)
    for _ in range(10):
        session.update(turn, 0.1)
    # O giro de 90° muda a amostra para (1.75, 3.375), na célula (1, 3).
    session.draw(frame)
    assert frame.get_at((4, 4))[:3] == FLOOR_COLOR
    assert frame.get_at((4, 0))[:3] == (145, 110, 40)


def test_start_requires_clearance_for_configured_radius():
    data = load_map(ROOM)
    start = PlayerState((3.75, 2.5), 0)

    # A distância à parede em x = 4 é 0.25. O raio padrão de 0.2 cabe.
    assert Session(data.world, start).player is start
    with pytest.raises(ValueError, match="círculo sem contato"):
        Session(data.world, start, movement_config=MovementConfig(radius=0.25))


def test_zero_field_of_view_is_rejected_at_construction():
    data = load_map(ROOM)
    with pytest.raises(ValueError, match="campo de visão"):
        Session(data.world, data.player, field_of_view=0)


def test_failed_update_preserves_player_state():
    data = load_map(ROOM)
    session = Session(data.world, data.player)
    state = session.update(MovementCommand(forward=1), 0.1)

    with pytest.raises(ValueError, match="intervalo"):
        session.update(MovementCommand(forward=1), -0.1)
    assert session.player is state
