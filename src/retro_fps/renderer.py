"""Desenho da cena com paredes e piso texturizáveis numa superfície Pygame."""

from collections.abc import Mapping
from itertools import groupby
from math import floor, isfinite

import pygame

from retro_fps.camera import Camera
from retro_fps.materials import SceneMaterials
from retro_fps.projection import plane_row_depth, projected_wall_height, wall_span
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

    O piso visível pode usar uma textura por célula livre. As paredes
    são opacas e sua imagem específica tem prioridade sobre a imagem geral.
    """
    width, height = surface.get_size()
    surface.fill(CEILING_COLOR)
    surface.fill(FLOOR_COLOR, (0, height // 2, width, height - height // 2))
    floors = materials.floors if materials is not None else None
    floor_columns = []
    for column in range(width):
        direction = camera.ray_direction(column, width)
        hit = cast_ray(world, origin, direction)
        if hit is None:
            if floors:
                floor_columns.append((direction, 0))
            continue
        projected_height = projected_wall_height(
            hit.parameter, width, camera.field_of_view
        )
        span = wall_span(projected_height, height)
        top, bottom = span
        if floors:
            floor_columns.append((direction, bottom))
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

    if floors and floor_columns:
        _draw_floor(surface, origin, camera.field_of_view, floors, floor_columns)


def _draw_floor(
    surface: pygame.Surface,
    origin: tuple[float, float],
    field_of_view: float,
    textures: Mapping[tuple[int, int], pygame.Surface],
    columns: list[tuple[tuple[float, float], int]],
) -> None:
    width, height = surface.get_size()
    # A escala é a altura projetada de uma parede unitária à profundidade 1.
    scale = projected_wall_height(1.0, width, field_of_view)
    origin_x, origin_y = origin
    for row in range(height // 2, height):
        depth = plane_row_depth(row, height, scale)
        if depth is None or not isfinite(depth):
            continue
        for column, ((direction_x, direction_y), wall_bottom) in enumerate(columns):
            if row < wall_bottom:
                continue
            world_x = origin_x + depth * direction_x
            world_y = origin_y + depth * direction_y
            cell_x, cell_y = floor(world_x), floor(world_y)
            texture = textures.get((cell_x, cell_y))
            if texture is None:
                continue
            texture_width, texture_height = texture.get_size()
            source_x = int((world_x - cell_x) * texture_width)
            source_y = int((world_y - cell_y) * texture_height)
            color = texture.get_at((source_x, source_y))[:3]
            surface.set_at((column, row), color)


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
