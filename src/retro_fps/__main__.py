"""Atalho para abrir um mapa com a configuração padrão da engine."""

import argparse
from pathlib import Path

from retro_fps import MapLoadError, MovementConfig, load_map


def main(argv: list[str] | None = None) -> None:
    """Carregue antes de abrir a janela; informe falhas sem traceback de mapa."""
    parser = argparse.ArgumentParser(
        description="Abra um mapa com a configuração padrão da engine.",
    )
    parser.add_argument(
        "map_path", type=Path, metavar="MAPA", help="caminho do arquivo .map UTF-8"
    )
    args = parser.parse_args(argv)
    movement_config = MovementConfig()
    try:
        data = load_map(args.map_path, movement_config=movement_config)
    except MapLoadError as error:
        parser.error(str(error))

    # O carregamento e --help funcionam sem importar/inicializar Pygame.
    from retro_fps.engine import run

    run(world=data.world, player=data.player, movement_config=movement_config)


if __name__ == "__main__":
    main()
