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
    """Associe imagens a paredes, piso e teto da cena."""

    walls: Mapping[tuple[int, int], Surface] = field(default_factory=dict)
    wall_faces: Mapping[tuple[int, int, WallFace], Surface] = field(
        default_factory=dict
    )
    floors: Mapping[tuple[int, int], Surface] = field(default_factory=dict)
    ceilings: Mapping[tuple[int, int], Surface] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "walls", MappingProxyType(dict(self.walls)))
        object.__setattr__(self, "wall_faces", MappingProxyType(dict(self.wall_faces)))
        object.__setattr__(self, "floors", MappingProxyType(dict(self.floors)))
        object.__setattr__(self, "ceilings", MappingProxyType(dict(self.ceilings)))

    def validate_for(self, world: World) -> None:
        """Confira as associações em relação à grade antes de desenhar."""
        for cell, texture in self.walls.items():
            _validate_material_cell(world, cell)
            validate_texture(texture)
        for target, texture in self.wall_faces.items():
            if not isinstance(target, tuple) or len(target) != 3:
                raise TypeError("Uma chave de face deve ser (x, y, face).")
            x, y, face = target
            _validate_material_cell(world, (x, y))
            if face not in _WALL_FACES:
                raise ValueError(f"Face de parede inválida em ({x}, {y}): {face!r}.")
            validate_texture(texture)
        for surface_name, textures in (("piso", self.floors), ("teto", self.ceilings)):
            for cell, texture in textures.items():
                _validate_material_cell(
                    world, cell, surface_name=surface_name, solid=False
                )
                validate_texture(texture, surface_name=surface_name)

    def wall_texture_at(self, x: int, y: int, face: WallFace) -> Surface | None:
        """Consulte primeiro a face específica e depois a parede da célula."""
        texture = self.wall_faces.get((x, y, face))
        return self.walls.get((x, y)) if texture is None else texture


def _validate_material_cell(
    world: World,
    cell: tuple[int, int],
    *,
    surface_name: str = "parede",
    solid: bool = True,
) -> None:
    if not isinstance(cell, tuple) or len(cell) != 2:
        raise TypeError(f"Uma chave de {surface_name} deve ser (x, y).")
    if not world.contains(*cell):
        raise ValueError(
            f"A célula {cell} do material de {surface_name} está fora da grade."
        )
    if world.is_solid(*cell) != solid:
        expected_cell = "uma parede" if solid else "livre"
        raise ValueError(
            f"A célula {cell} precisa ser {expected_cell} para receber material."
        )


def validate_texture(texture: Surface, *, surface_name: str = "parede") -> None:
    from pygame import Surface

    if not isinstance(texture, Surface):
        raise TypeError(f"A textura de {surface_name} deve ser uma superfície Pygame.")
    if min(texture.get_size()) <= 0:
        raise ValueError(
            f"As dimensões da textura de {surface_name} devem ser positivas."
        )
