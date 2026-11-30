"""Desenho de paredes com cor sólida ou textura numa superfície Pygame."""

from itertools import groupby
from math import floor

import pygame

from retro_fps.camera import Camera
from retro_fps.materials import SceneMaterials
from retro_fps.projection import projected_wall_height, wall_span
from retro_fps.raycasting import cast_ray, wall_face, wall_texture_column
from retro_fps.world import World

CEILING_COLOR = (40, 80, 120)
FLOOR_COLOR = (70, 60, 50)
WALL_X_COLOR = (190, 150, 90)
WALL_Y_COLOR = (133, 105, 63)


def render_scene(
    surface: pygame.Surface,
    world: World,
    origin: tuple[float, float],
    camera: Camera,
    *,
    wall_texture: pygame.Surface | None = None,
    materials: SceneMaterials | None = None,
) -> None:
    """Desenhe a cena na superfície fornecida pelo chamador.

    Colunas sem impacto mostram teto e piso. As paredes são opacas.
    A imagem específica da parede tem prioridade sobre a imagem geral.
    """
    width, height = surface.get_size()
    surface.fill(CEILING_COLOR)
    surface.fill(FLOOR_COLOR, (0, height // 2, width, height - height // 2))
    for column in range(width):
        direction = camera.ray_direction(column, width)
        hit = cast_ray(world, origin, direction)
        if hit is None:
            continue
        projected_height = projected_wall_height(
            hit.parameter, width, camera.field_of_view
        )
        span = wall_span(projected_height, height)
        top, bottom = span
        texture = wall_texture
        if materials is not None:
            selected = materials.wall_texture_at(
                hit.cell_x, hit.cell_y, wall_face(hit, direction)
            )
            if selected is not None:
                texture = selected
        if texture is None:
            color = WALL_X_COLOR if hit.side == "x" else WALL_Y_COLOR
            surface.fill(color, (column, top, 1, bottom - top))
        elif top < bottom:
            source_column = wall_texture_column(
                hit, origin, direction, texture.get_width()
            )
            _draw_textured_column(
                surface, texture, column, source_column, span, projected_height
            )


def _draw_textured_column(
    surface: pygame.Surface,
    texture: pygame.Surface,
    column: int,
    source_column: int,
    span: tuple[int, int],
    projected_height: float,
) -> None:
    top, bottom = span
    texture_height = texture.get_height()
    # y - screen_center equivale a y + 0.5 - altura da tela / 2.
    screen_center = (surface.get_height() - 1) / 2
    texture_center = texture_height / 2
    rows_per_pixel = texture_height / projected_height

    def source_row(y: int) -> int:
        return floor(texture_center + (y - screen_center) * rows_per_pixel)

    band_top = top
    for row, screen_rows in groupby(range(top, bottom), key=source_row):
        band_height = len(list(screen_rows))
        sample_row = min(max(row, 0), texture_height - 1)
        color = texture.get_at((source_column, sample_row))[:3]
        surface.fill(color, (column, band_top, 1, band_height))
        band_top += band_height
