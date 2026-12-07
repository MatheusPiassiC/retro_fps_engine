"""Aplicação de exploração que usa o pacote retro_fps instalado."""

from __future__ import annotations

import argparse
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING

from retro_fps import (
    MapLoadError,
    MovementConfig,
    RenderConfig,
    SceneMaterials,
    WindowConfig,
    World,
    load_map,
)

if TYPE_CHECKING:
    from pygame import Surface

PROJECT = Path(__file__).resolve().parents[2]


def _resolve_material_path(path: Path, example_directory: Path) -> Path:
    """Resolva o destino antes de conferir os limites dos materiais."""
    try:
        resolved = path.resolve()
    except RuntimeError as error:
        raise ValueError(f"Não foi possível resolver {str(path)!r}. {error}") from error

    working_directory = Path.cwd().resolve()
    if not (
        resolved.is_relative_to(working_directory)
        or resolved.is_relative_to(example_directory)
    ):
        raise ValueError(
            f"O caminho {str(path)!r} está fora dos diretórios permitidos "
            f"para materiais. Use o diretório de execução ou {example_directory}."
        )
    return resolved


def _load_texture(
    path: Path,
    cache: dict[Path, Surface],
    *,
    example_directory: Path | None = None,
) -> Surface:
    import pygame

    try:
        image_path = (
            path.resolve()
            if example_directory is None
            else _resolve_material_path(path, example_directory)
        )
        texture = cache.get(image_path)
        if texture is None:
            texture = pygame.image.load(str(image_path))
            cache[image_path] = texture
    except (OSError, RuntimeError, ValueError) as error:
        raise ValueError(
            f"Não foi possível carregar a textura {str(path)!r}. {error}"
        ) from error
    return texture


def _load_materials(
    path: Path, world: World, texture_cache: dict[Path, Surface]
) -> SceneMaterials:
    materials_path = _resolve_material_path(path, PROJECT / "maps")
    with materials_path.open("rb") as file:
        data = tomllib.load(file)

    unknown_sections = data.keys() - {"textures", "walls", "floors", "ceilings"}
    if unknown_sections:
        section = min(unknown_sections)
        raise ValueError(f"A seção {section!r} é desconhecida no TOML de materiais.")
    texture_paths = data.get("textures")
    if not isinstance(texture_paths, dict):
        raise TypeError("Defina a tabela [textures] com os caminhos das imagens.")
    textures = {}
    for name, image in texture_paths.items():
        if not name or not isinstance(image, str) or not image:
            raise ValueError(
                "A tabela [textures] precisa de nomes e caminhos de imagem."
            )
        textures[name] = _load_texture(
            path.parent / image,
            texture_cache,
            example_directory=PROJECT / "assets" / "textures",
        )

    wall_targets = _read_material_assignments(
        data.get("walls", []), "walls", textures, allow_face=True
    )
    materials = SceneMaterials(
        walls={
            target: texture
            for target, texture in wall_targets.items()
            if len(target) == 2
        },
        wall_faces={
            target: texture
            for target, texture in wall_targets.items()
            if len(target) == 3
        },
        floors=_read_material_assignments(data.get("floors", []), "floors", textures),
        ceilings=_read_material_assignments(
            data.get("ceilings", []), "ceilings", textures
        ),
    )
    materials.validate_for(world)
    return materials


def _read_material_assignments(
    entries: object,
    section: str,
    textures: dict[str, Surface],
    *,
    allow_face: bool = False,
) -> dict[tuple, Surface]:
    if not isinstance(entries, list):
        raise TypeError(f"Use entradas [[{section}]] para definir materiais.")

    required = {"cell", "material"}
    allowed = required | {"face"} if allow_face else required
    assignments = {}
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict) or not (required <= entry.keys() <= allowed):
            fields = (
                "cell e material, com face opcional"
                if allow_face
                else "somente cell e material"
            )
            raise ValueError(f"A entrada {index} de [[{section}]] exige {fields}.")
        cell = entry["cell"]
        if (
            not isinstance(cell, list)
            or len(cell) != 2
            or any(type(coordinate) is not int for coordinate in cell)
        ):
            raise ValueError(
                f"O campo cell da entrada {index} exige dois inteiros [x, y]."
            )
        name = entry["material"]
        if not isinstance(name, str) or name not in textures:
            raise ValueError(f"O material {name!r} da entrada {index} é desconhecido.")
        target = tuple(cell)
        if "face" in entry:
            face = entry["face"]
            if not isinstance(face, str):
                raise ValueError(
                    f"O campo face da entrada {index} exige um nome de face."
                )
            target = (*target, face)
        if target in assignments:
            raise ValueError(f"Material repetido para {target} em [[{section}]].")
        assignments[target] = textures[name]
    return assignments


def main(argv: list[str] | None = None) -> None:
    """Escolha o cenário, o perfil e os materiais antes de iniciar a janela."""
    parser = argparse.ArgumentParser(
        description=(
            "Explore um mapa com WASD, gire com as setas esquerda e direita "
            "e encerre com Escape."
        ),
    )
    parser.add_argument(
        "map_path", type=Path, metavar="MAPA", help="caminho do arquivo .map UTF-8"
    )
    parser.add_argument(
        "--profile",
        choices=("default", "large", "presentation"),
        default="default",
        help=(
            "tamanho da janela e da imagem interna. Use presentation para "
            "1280 × 720. O padrão é %(default)s."
        ),
    )
    parser.add_argument(
        "--texture",
        type=Path,
        metavar="IMAGEM",
        help="imagem geral das paredes sem material. O padrão usa cores sólidas.",
    )
    parser.add_argument(
        "--materials",
        type=Path,
        metavar="ARQUIVO",
        help="caminho do TOML de materiais de parede, piso e teto.",
    )
    args = parser.parse_args(argv)

    movement = MovementConfig()
    try:
        data = load_map(args.map_path, movement_config=movement)
    except MapLoadError as error:
        parser.error(str(error))

    wall_texture = None
    texture_cache: dict[Path, Surface] = {}
    if args.texture is not None:
        try:
            wall_texture = _load_texture(args.texture, texture_cache)
        except ValueError as error:
            parser.error(str(error))
    materials = None
    if args.materials is not None:
        try:
            materials = _load_materials(args.materials, data.world, texture_cache)
        except (OSError, TypeError, ValueError) as error:
            parser.error(
                f"Não foi possível carregar os materiais de {str(args.materials)!r}. "
                f"{error}"
            )

    if args.profile == "presentation":
        window = WindowConfig(width=1280, height=720)
        render = RenderConfig(internal_width=256, internal_height=144)
    elif args.profile == "large":
        window = WindowConfig(width=800, height=600)
        render = RenderConfig(internal_width=400, internal_height=250)
    else:
        window = WindowConfig()
        render = RenderConfig()

    from retro_fps.engine import run

    run(
        config=window,
        world=data.world,
        player=data.player,
        movement_config=movement,
        render_config=render,
        wall_texture=wall_texture,
        materials=materials,
    )


if __name__ == "__main__":
    main()
