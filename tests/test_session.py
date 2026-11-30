"""Uso da sessão pela aplicação, com tempo e superfície fornecidos por ela."""

import subprocess
import sys
from math import pi
from pathlib import Path
from textwrap import dedent

import pygame
import pytest

from retro_fps import MovementCommand, MovementConfig, PlayerState, Session, load_map
from retro_fps.renderer import WALL_X_COLOR, WALL_Y_COLOR

ROOM = Path(__file__).resolve().parents[1] / "maps" / "room.map"


def test_installed_api_loads_and_updates_without_pygame(tmp_path):
    script = dedent("""\
        import sys
        from math import isclose

        from retro_fps import MovementCommand, MovementConfig, Session, load_map

        movement = MovementConfig()
        data = load_map(sys.argv[1], movement_config=movement)
        session = Session(data.world, data.player, movement_config=movement)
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
