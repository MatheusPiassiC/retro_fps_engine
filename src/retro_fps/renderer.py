"""Desenho de paredes, piso e teto numa superfície Pygame."""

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

    Piso e teto podem usar texturas independentes nas células livres. As
    paredes são opacas e sua imagem específica tem prioridade sobre a geral.
    """
    width, height = surface.get_size()
    surface.fill(CEILING_COLOR)
    surface.fill(FLOOR_COLOR, (0, height // 2, width, height - height // 2))
    plane_materials = (
        materials
        if materials is not None and (materials.floors or materials.ceilings)
        else None
    )
    columns = []
    for column in range(width):
        direction = camera.ray_direction(column, width)
        hit = cast_ray(world, origin, direction)
        if hit is None:
            if plane_materials is not None:
                columns.append((direction, height, 0))
            continue
        projected_height = projected_wall_height(
            hit.parameter, width, camera.field_of_view
        )
        span = wall_span(projected_height, height)
        top, bottom = span
        if plane_materials is not None:
            columns.append((direction, top, bottom))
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

    if plane_materials is not None and columns:
        _draw_horizontal_planes(
            surface, origin, camera.field_of_view, plane_materials, columns
        )


def _draw_horizontal_planes(
    surface: pygame.Surface,
    origin: tuple[float, float],
    field_of_view: float,
    materials: SceneMaterials,
    columns: list[tuple[tuple[float, float], int, int]],
) -> None:
    width, height = surface.get_size()
    # A escala é a altura projetada de uma parede unitária à profundidade 1.
    scale = projected_wall_height(1.0, width, field_of_view)
    origin_x, origin_y = origin
    floors, ceilings = materials.floors, materials.ceilings
    has_floor, has_ceiling = bool(floors), bool(ceilings)
    for floor_row in range((height + 1) // 2, height):
        ceiling_row = height - 1 - floor_row
        # Linhas equidistantes do horizonte usam o mesmo ponto no mapa.
        depth = plane_row_depth(floor_row, height, scale)
        if depth is None or not isfinite(depth):
            continue
        for column, ((direction_x, direction_y), wall_top, wall_bottom) in enumerate(
            columns
        ):
            floor_visible = has_floor and floor_row >= wall_bottom
            ceiling_visible = has_ceiling and ceiling_row < wall_top
            if not floor_visible and not ceiling_visible:
                continue
            world_x = origin_x + depth * direction_x
            world_y = origin_y + depth * direction_y
            cell_x, cell_y = floor(world_x), floor(world_y)
            cell = (cell_x, cell_y)
            local_x, local_y = world_x - cell_x, world_y - cell_y
            if floor_visible and (texture := floors.get(cell)) is not None:
                _draw_plane_pixel(
                    surface, (column, floor_row), texture, local_x, local_y
                )
            if ceiling_visible and (texture := ceilings.get(cell)) is not None:
                _draw_plane_pixel(
                    surface, (column, ceiling_row), texture, local_x, local_y
                )


def _draw_plane_pixel(
    surface: pygame.Surface,
    pixel: tuple[int, int],
    texture: pygame.Surface,
    local_x: float,
    local_y: float,
) -> None:
    texture_width, texture_height = texture.get_size()
    source_x = int(local_x * texture_width)
    source_y = int(local_y * texture_height)
    surface.set_at(pixel, texture.get_at((source_x, source_y))[:3])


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
