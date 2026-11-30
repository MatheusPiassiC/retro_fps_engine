"""Associações de imagens a células e faces da cena."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, get_args

from retro_fps.raycasting import WallFace
from retro_fps.world import World

if TYPE_CHECKING:
    from pygame import Surface

_WALL_FACES = get_args(WallFace)


@dataclass(frozen=True, kw_only=True)
class SceneMaterials:
    """Associe imagens às paredes por célula (x, y) ou por face."""

    walls: Mapping[tuple[int, int], Surface] = field(default_factory=dict)
    wall_faces: Mapping[tuple[int, int, WallFace], Surface] = field(
        default_factory=dict
    )

    def __post_init__(self) -> None:
        object.__setattr__(self, "walls", MappingProxyType(dict(self.walls)))
        object.__setattr__(self, "wall_faces", MappingProxyType(dict(self.wall_faces)))

    def validate_for(self, world: World) -> None:
        """Confira as associações em relação à grade antes de desenhar."""
        for cell, texture in self.walls.items():
            _validate_wall_cell(world, cell)
            validate_wall_texture(texture)
        for target, texture in self.wall_faces.items():
            if not isinstance(target, tuple) or len(target) != 3:
                raise TypeError("Uma chave de face deve ser (x, y, face).")
            x, y, face = target
            _validate_wall_cell(world, (x, y))
            if face not in _WALL_FACES:
                raise ValueError(f"Face de parede inválida em ({x}, {y}): {face!r}.")
            validate_wall_texture(texture)

    def wall_texture_at(self, x: int, y: int, face: WallFace) -> Surface | None:
        """Consulte primeiro a face específica e depois a parede da célula."""
        texture = self.wall_faces.get((x, y, face))
        return self.walls.get((x, y)) if texture is None else texture


def _validate_wall_cell(world: World, cell: tuple[int, int]) -> None:
    if not isinstance(cell, tuple) or len(cell) != 2:
        raise TypeError("Uma chave de parede deve ser (x, y).")
    if not world.contains(*cell):
        raise ValueError(f"A célula {cell} do material de parede está fora da grade.")
    if not world.is_solid(*cell):
        raise ValueError(
            f"A célula {cell} precisa ser uma parede para receber material."
        )


def validate_wall_texture(texture: Surface) -> None:
    from pygame import Surface

    if not isinstance(texture, Surface):
        raise TypeError("A textura de parede deve ser uma superfície Pygame.")
    if min(texture.get_size()) <= 0:
        raise ValueError("As dimensões da textura de parede devem ser positivas.")
