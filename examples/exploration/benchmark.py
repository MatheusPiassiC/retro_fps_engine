"""Compare o tempo de atualização e desenho de M6-4 em 320 × 200."""

from math import ceil
from pathlib import Path
from platform import python_version
from statistics import fmean
from time import perf_counter_ns

import pygame

from retro_fps import MapData, MovementCommand, Session, load_map

PROJECT = Path(__file__).resolve().parents[2]
SIZE = (320, 200)
STEPS_PER_SECOND = 30
STEP_SECONDS = 1 / STEPS_PER_SECOND
REPETITIONS = 3
ROUTE = (
    (6 * STEPS_PER_SECOND, MovementCommand(forward=1)),
    (STEPS_PER_SECOND, MovementCommand(turn=1)),
    (STEPS_PER_SECOND, MovementCommand(forward=1)),
    (STEPS_PER_SECOND // 2, MovementCommand(strafe=1)),
)


def measure_route(
    scene: MapData, surface: pygame.Surface, wall_texture: pygame.Surface | None
) -> list[int]:
    """Meça cada passo do percurso em nanossegundos, após o aquecimento."""
    session = Session(scene.world, scene.player, wall_texture=wall_texture)
    stationary = MovementCommand()
    for _ in range(STEPS_PER_SECOND):
        session.update(stationary, STEP_SECONDS)
        session.draw(surface)

    samples = []
    for count, command in ROUTE:
        for _ in range(count):
            start = perf_counter_ns()
            session.update(command, STEP_SECONDS)
            session.draw(surface)
            samples.append(perf_counter_ns() - start)
    return samples


def main() -> None:
    texture = pygame.image.load(str(PROJECT / "assets/textures/wall-stripes.png"))
    surface = pygame.Surface(SIZE)
    modes = (("Sólido", None), ("Texturizado", texture))
    print(
        f"Python {python_version()} | Pygame {pygame.version.ver} | "
        f"{SIZE[0]} × {SIZE[1]} | textura {texture.get_width()} × {texture.get_height()}"
    )
    print("Mapa | Modo | Quadros | Média (ms) | P95 (ms) | FPS estimados", flush=True)
    for filename in ("room.map", "corridor.map"):
        scene = load_map(PROJECT / "maps" / filename)
        samples = {mode: [] for mode, _ in modes}
        for repetition in range(REPETITIONS):
            order = modes if repetition % 2 == 0 else reversed(modes)
            for mode, wall_texture in order:
                samples[mode].extend(measure_route(scene, surface, wall_texture))

        for mode, times in samples.items():
            mean_ms = fmean(times) / 1_000_000
            p95_ms = sorted(times)[ceil(0.95 * len(times)) - 1] / 1_000_000
            print(
                f"{filename} | {mode} | {len(times)} | "
                f"{mean_ms:.2f} | {p95_ms:.2f} | {1000 / mean_ms:.1f}",
                flush=True,
            )


if __name__ == "__main__":
    main()
