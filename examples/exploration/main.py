"""Aplicação de exploração que usa o pacote retro_fps instalado."""

import argparse
from pathlib import Path

from retro_fps import MapLoadError, MovementConfig, RenderConfig, WindowConfig, load_map


def main(argv: list[str] | None = None) -> None:
    """Escolha o cenário e o perfil antes de iniciar a janela."""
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
    args = parser.parse_args(argv)

    movement = MovementConfig()
    try:
        data = load_map(args.map_path, movement_config=movement)
    except MapLoadError as error:
        parser.error(str(error))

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
    )


if __name__ == "__main__":
    main()
