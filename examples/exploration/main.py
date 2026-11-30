"""Aplicação de exploração que usa o pacote retro_fps instalado."""

import argparse
from pathlib import Path

from retro_fps import MapLoadError, MovementConfig, RenderConfig, WindowConfig, load_map


def main(argv: list[str] | None = None) -> None:
    """Escolha o cenário, o perfil e a textura antes de iniciar a janela."""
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
        choices=("default", "large"),
        default="default",
        help="tamanho da janela e da imagem interna. O padrão é %(default)s.",
    )
    parser.add_argument(
        "--texture",
        type=Path,
        metavar="IMAGEM",
        help="caminho de uma imagem para as paredes. O padrão usa cores sólidas.",
    )
    args = parser.parse_args(argv)

    movement = MovementConfig()
    try:
        data = load_map(args.map_path, movement_config=movement)
    except MapLoadError as error:
        parser.error(str(error))

    wall_texture = None
    if args.texture is not None:
        import pygame

        try:
            wall_texture = pygame.image.load(str(args.texture))
        except (OSError, pygame.error) as error:
            parser.error(
                f"Não foi possível carregar a textura '{args.texture}'. {error}"
            )

    if args.profile == "large":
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
    )


if __name__ == "__main__":
    main()
