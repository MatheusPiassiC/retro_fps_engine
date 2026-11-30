"""Seleção de mapa e perfil na aplicação externa de exploração."""

import runpy
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pygame
import pytest

import retro_fps
from retro_fps import engine
from retro_fps.renderer import CEILING_COLOR, FLOOR_COLOR, WALL_X_COLOR

PROJECT = Path(__file__).resolve().parents[1]
EXPLORATION = PROJECT / "examples" / "exploration" / "main.py"
MAPS = PROJECT / "maps"


@pytest.mark.parametrize(
    "arguments, code, message",
    [
        (["--help"], 0, "WASD"),
        ([], 2, "MAPA"),
        (["invalid.map"], 2, "invalid.map:3"),
        (["invalid.map", "--profile", "wide"], 2, "wide"),
    ],
)
def test_help_and_errors_work_outside_project_without_pygame(
    tmp_path, arguments, code, message
):
    (tmp_path / "invalid.map").write_text(
        "MAP\n111\n10\n111\nPLAYER 1.5 1.5 0\n", encoding="utf-8"
    )
    script = dedent("""\
        import runpy
        import sys

        sys.argv = sys.argv[1:]
        try:
            runpy.run_path(sys.argv[0], run_name="__main__")
        finally:
            assert "pygame" not in sys.modules
        """)
    result = subprocess.run(
        [sys.executable, "-I", "-c", script, str(EXPLORATION), *arguments],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == code, result.stderr
    assert "Traceback" not in result.stderr
    assert message in (result.stdout if code == 0 else result.stderr)


@pytest.mark.parametrize(
    "filename, options, start, window_size, render_size",
    [
        ("room.map", [], (2.5, 2.5), (640, 480), (320, 200)),
        ("corridor.map", ["--profile", "large"], (1.5, 1.5), (800, 600), (400, 250)),
    ],
)
def test_example_passes_scenario_and_profile_to_executor(
    monkeypatch, tmp_path, filename, options, start, window_size, render_size
):
    load_map = retro_fps.load_map
    map_calls = []
    run_calls = []

    def load(path, *, movement_config):
        map_calls.append(movement_config)
        return load_map(path, movement_config=movement_config)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(retro_fps, "load_map", load)
    monkeypatch.setattr(engine, "run", lambda **kwargs: run_calls.append(kwargs))
    main = runpy.run_path(str(EXPLORATION))["main"]

    main([str(MAPS / filename), *options])

    (movement,) = map_calls
    (call,) = run_calls
    assert call["movement_config"] is movement
    assert call["player"].position == start
    window, render = call["config"], call["render_config"]
    assert (window.width, window.height) == window_size
    assert (render.internal_width, render.internal_height) == render_size


@pytest.mark.parametrize("filename", ["room.map", "corridor.map"])
@pytest.mark.parametrize(
    "profile, window_size, image_height, exit_type",
    [
        ("default", (640, 480), 400, pygame.QUIT),
        ("large", (800, 600), 500, pygame.KEYDOWN),
    ],
)
def test_example_presents_frame_and_closes_for_map_and_profile(
    monkeypatch, tmp_path, filename, profile, window_size, image_height, exit_type
):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys, "argv", [str(EXPLORATION), str(MAPS / filename), "--profile", profile]
    )
    frames = []
    flip = pygame.display.flip

    def capture_and_close():
        assert not frames, "O evento de saída deve impedir outro quadro."
        frames.append(pygame.display.get_surface().copy())
        flip()
        attributes = {"key": pygame.K_ESCAPE} if exit_type == pygame.KEYDOWN else {}
        pygame.event.post(pygame.event.Event(exit_type, attributes))

    monkeypatch.setattr(pygame.display, "flip", capture_and_close)
    try:
        runpy.run_path(str(EXPLORATION), run_name="__main__")
        assert not pygame.display.get_init()
    finally:
        pygame.quit()

    (frame,) = frames
    assert frame.get_size() == window_size
    width, height = window_size
    x = width // 2
    padding = (height - image_height) // 2
    # A sala e o corredor começam olhando para uma face a leste.
    assert frame.get_at((x, height // 2))[:3] == WALL_X_COLOR
    # A imagem foi ampliada por um fator de 2 e centralizada com faixas pretas.
    assert frame.get_at((x, padding - 1))[:3] == (0, 0, 0)
    assert frame.get_at((x, padding))[:3] == CEILING_COLOR
    assert frame.get_at((x, height - padding - 1))[:3] == FLOOR_COLOR
    assert frame.get_at((x, height - padding))[:3] == (0, 0, 0)
