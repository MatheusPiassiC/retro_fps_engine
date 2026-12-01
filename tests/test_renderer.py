"""Pixels reais de superfícies, sem depender de janela visível."""

from math import pi

import pygame
import pytest

from retro_fps import SceneMaterials
from retro_fps.camera import Camera
from retro_fps.renderer import (
    CEILING_COLOR,
    FLOOR_COLOR,
    WALL_X_COLOR,
    WALL_Y_COLOR,
    render_scene,
)
from retro_fps.study_world import create_study_world
from retro_fps.world import World


@pytest.fixture
def striped_texture():
    texture = pygame.Surface((4, 8))
    for column, red in enumerate((30, 90, 170, 235)):
        for row, green in enumerate((20, 45, 60, 105, 140, 180, 212, 246)):
            texture.set_at((column, row), (red, green, 80))
    return texture


@pytest.mark.parametrize("with_texture", [False, True])
def test_no_hit_preserves_ceiling_and_floor(striped_texture, with_texture):
    surface = pygame.Surface((8, 10))
    render_scene(
        surface,
        World([[0]]),
        (0.5, 0.5),
        Camera(0),
        wall_texture=striped_texture if with_texture else None,
    )
    for x in range(8):
        for y in range(10):
            assert surface.get_at((x, y))[:3] == (
                CEILING_COLOR if y < 5 else FLOOR_COLOR
            )


@pytest.mark.parametrize("angle, color", [(0, WALL_X_COLOR), (pi / 2, WALL_Y_COLOR)])
def test_front_wall_height_and_side_color(angle, color):
    # Largura 12, FOV 60: escala 6*sqrt(3). Profundidade 1.5:
    # altura 4*sqrt(3), cerca de 6.928; intervalo [1,9). Os raios centrais
    # atingem a mesma face frontal e devem manter topo/base alinhados.
    surface = pygame.Surface((12, 10))
    render_scene(surface, create_study_world(), (2.5, 2.5), Camera(angle, pi / 3))
    for x in range(2, 10):
        for y in range(10):
            expected = CEILING_COLOR if y < 1 else color if y < 9 else FLOOR_COLOR
            assert surface.get_at((x, y))[:3] == expected


@pytest.mark.parametrize("origin", [(3.999999999, 2.5), (1.0, 2.5)])
def test_near_or_zero_depth_fills_column_without_error(origin):
    surface = pygame.Surface((1, 10))
    angle = 0 if origin[0] > 3 else pi
    render_scene(surface, create_study_world(), origin, Camera(angle))
    for y in range(10):
        assert surface.get_at((0, y))[:3] == WALL_X_COLOR


@pytest.mark.parametrize(
    "angle, source_column", [(0, 1), (pi, 2), (pi / 2, 2), (3 * pi / 2, 1)]
)
def test_texture_orientation_on_each_face(striped_texture, angle, source_column):
    # O raio central atinge a face a 3/8 da extremidade de menor coordenada.
    # É a segunda coluna de quatro, ou a terceira na leitura invertida.
    # O pixel central está na metade da altura da imagem, na linha 4 de 8.
    surface = pygame.Surface((1, 3))
    render_scene(
        surface,
        create_study_world(),
        (2.375, 2.375),
        Camera(angle),
        wall_texture=striped_texture,
    )
    assert surface.get_at((0, 1)) == striped_texture.get_at((source_column, 4))


@pytest.mark.parametrize(
    "height, margin, source_rows", [(10, 1, range(8)), (4, 0, range(2, 6))]
)
@pytest.mark.parametrize("use_face_material", [False, True])
def test_texture_uses_projected_scale_when_cropped(
    striped_texture, height, margin, source_rows, use_face_material
):
    # Profundidade 1/8 e largura 1 com visão de 60° dão altura 4*sqrt(3).
    # A tela de 10 pixels mostra as oito linhas. Na tela de 4, os centros
    # visíveis estão à distância de -1.5, -0.5, 0.5 e 1.5 do meio da parede.
    # Em unidades da textura, são cerca de 2.27, 3.42, 4.58 e 5.73.
    # Com material por face, a imagem geral de 1 × 1 teria outra escala.
    materials = (
        SceneMaterials(wall_faces={(4, 2, "west"): striped_texture})
        if use_face_material
        else None
    )
    surface = pygame.Surface((1, height))
    render_scene(
        surface,
        create_study_world(),
        (3.875, 2.25),
        Camera(0),
        wall_texture=pygame.Surface((1, 1)) if use_face_material else striped_texture,
        materials=materials,
    )
    texture_colors = [striped_texture.get_at((1, row))[:3] for row in source_rows]
    expected = [CEILING_COLOR] * margin + texture_colors + [FLOOR_COLOR] * margin
    assert [surface.get_at((0, y))[:3] for y in range(height)] == expected


def test_zero_depth_shows_only_middle_texture_rows(striped_texture):
    # Sobre a face x=1, o raio para oeste tem profundidade zero. A altura
    # projetada passa de 800 mil pixels. Os dois centros acima do meio
    # amostram a linha 3, e os dois abaixo amostram a linha 4.
    surface = pygame.Surface((1, 4))
    render_scene(
        surface,
        create_study_world(),
        (1, 2.375),
        Camera(pi),
        wall_texture=striped_texture,
    )
    assert [surface.get_at((0, y)) for y in range(4)] == [
        striped_texture.get_at((2, row)) for row in (3, 3, 4, 4)
    ]


def test_wall_texture_draws_rgb_as_opaque():
    texture = pygame.Surface((1, 1), pygame.SRCALPHA)
    texture.fill((200, 30, 55, 0))
    surface = pygame.Surface((1, 3), pygame.SRCALPHA)
    render_scene(
        surface, create_study_world(), (2.5, 2.5), Camera(0), wall_texture=texture
    )
    assert tuple(surface.get_at((0, 1))) == (200, 30, 55, 255)


@pytest.mark.parametrize(
    "origin, angle, farther_color",
    [((1.125, 3.5), 0, (123, 45, 67)), ((2.25, 2.375), pi / 2, FLOOR_COLOR)],
)
def test_floor_samples_the_same_world_point_from_two_poses(
    origin, angle, farther_color
):
    # Largura 9 com FOV 90 dá escala 4.5. Na linha 4, dois pixels
    # abaixo do horizonte, a profundidade é 1.125. A coluna central
    # chega a (2.25, 3.5) a partir das duas origens.
    texture = pygame.Surface((4, 4), pygame.SRCALPHA)
    texture.set_at((1, 2), (91, 151, 211, 0))
    farther = pygame.Surface((1, 1))
    farther.fill((123, 45, 67))
    frame = pygame.Surface((9, 5), pygame.SRCALPHA)
    render_scene(
        frame,
        World([[0] * 5 for _ in range(5)]),
        origin,
        Camera(angle, pi / 2),
        materials=SceneMaterials(floors={(2, 3): texture, (3, 3): farther}),
    )

    assert tuple(frame.get_at((4, 4))) == (91, 151, 211, 255)
    # Na linha 3, a profundidade dobra. A leste cai em (3, 3);
    # olhando para sul cai em (2, 4), cujo piso usa a cor de fundo.
    assert frame.get_at((4, 3))[:3] == farther_color
    assert frame.get_at((4, 2))[:3] == FLOOR_COLOR
    assert frame.get_at((4, 1))[:3] == CEILING_COLOR


@pytest.mark.parametrize("with_floor", [False, True])
def test_ceiling_uses_its_own_image_at_the_mirrored_world_point(with_floor):
    # Na imagem 9 × 5, as linhas 0 e 4 distam dois pixels do horizonte.
    # Com FOV 90, ambas leem (2.25, 3.5), a 1.125 unidade para leste.
    ceiling = pygame.Surface((8, 6), pygame.SRCALPHA)
    ceiling.set_at((2, 3), (211, 91, 151, 0))
    ground = pygame.Surface((1, 1))
    ground.fill((91, 151, 211))
    frame = pygame.Surface((9, 5), pygame.SRCALPHA)
    render_scene(
        frame,
        World([[0] * 5 for _ in range(5)]),
        (1.125, 3.5),
        Camera(0, pi / 2),
        materials=SceneMaterials(
            ceilings={(2, 3): ceiling}, floors={(2, 3): ground} if with_floor else {}
        ),
    )
    assert tuple(frame.get_at((4, 0))) == (211, 91, 151, 255)
    assert frame.get_at((4, 4))[:3] == ((91, 151, 211) if with_floor else FLOOR_COLOR)
    assert frame.get_at((4, 1))[:3] == CEILING_COLOR
    assert frame.get_at((4, 2))[:3] == FLOOR_COLOR


def test_planes_outside_the_grid_use_the_background_colors():
    frame = pygame.Surface((9, 5))
    texture = pygame.Surface((1, 1))
    texture.fill((91, 151, 211))
    render_scene(
        frame,
        World([[0]]),
        (0.5, 0.5),
        Camera(0, pi / 2),
        materials=SceneMaterials(floors={(0, 0): texture}, ceilings={(0, 0): texture}),
    )
    # Mesmo na linha mais próxima, x=0.5+1.125 fica fora da única célula.
    assert frame.get_at((4, 0))[:3] == CEILING_COLOR
    assert frame.get_at((4, 4))[:3] == FLOOR_COLOR


def test_wall_hides_the_planes_behind_it():
    frame = pygame.Surface((9, 9))
    texture = pygame.Surface((1, 1))
    texture.fill((91, 151, 211))
    render_scene(
        frame,
        World([[0, 0, 1, 0]]),
        (0.875, 0.5),
        Camera(0, pi / 2),
        materials=SceneMaterials(
            floors={(1, 0): texture, (3, 0): texture},
            ceilings={(1, 0): texture, (3, 0): texture},
        ),
    )
    # A parede em x=2 está a 1.125 e projeta 4 pixels em torno do centro.
    # Nas linhas 3 e 5 o ponto de ambos seria x=3.125, coberto pela parede.
    # Nas linhas 0 e 8, x=1.4375 está à frente da parede.
    assert frame.get_at((4, 3))[:3] == WALL_X_COLOR
    assert frame.get_at((4, 5))[:3] == WALL_X_COLOR
    assert frame.get_at((4, 0))[:3] == (91, 151, 211)
    assert frame.get_at((4, 8))[:3] == (91, 151, 211)
