"""Compare atualização e desenho de paredes, piso e teto em 320 × 200."""

from math import ceil
from pathlib import Path
from platform import python_version
from statistics import fmean
from time import perf_counter_ns

import pygame

from retro_fps import MapData, MovementCommand, SceneMaterials, Session, load_map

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
    scene: MapData,
    surface: pygame.Surface,
    wall_texture: pygame.Surface | None,
    *,
    materials: SceneMaterials | None = None,
) -> list[int]:
    """Meça cada passo do percurso em nanossegundos, após o aquecimento."""
    session = Session(
        scene.world, scene.player, wall_texture=wall_texture, materials=materials
    )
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
    stripes = pygame.image.load(str(PROJECT / "assets/textures/wall-stripes.png"))
    checker = pygame.image.load(str(PROJECT / "assets/textures/wall-checker.png"))
    surface = pygame.Surface(SIZE)
    print(
        f"Python {python_version()} | Pygame {pygame.version.ver} | "
        f"{SIZE[0]} × {SIZE[1]} | texturas de 64 × 64"
    )
    print("Mapa | Modo | Quadros | Média (ms) | P95 (ms) | FPS estimados", flush=True)
    for filename in ("room.map", "corridor.map"):
        scene = load_map(PROJECT / "maps" / filename)
        floors = {
            (x, y): stripes
            for y, row in enumerate(scene.world.grid)
            for x, cell in enumerate(row)
            if cell == 0
        }
        materials = SceneMaterials(
            floors=floors, ceilings=dict.fromkeys(floors, checker)
        )
        modes = (
            ("Sólido", None, None),
            ("Paredes texturizadas", stripes, None),
            ("Paredes, piso e teto", stripes, materials),
        )
        samples = {mode: [] for mode, _, _ in modes}
        for repetition in range(REPETITIONS):
            first = repetition % len(modes)
            for mode, wall_texture, layout in modes[first:] + modes[:first]:
                samples[mode].extend(
                    measure_route(scene, surface, wall_texture, materials=layout)
                )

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
