"""Seleção de mapa e perfil na aplicação externa de exploração."""

import runpy
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest

import retro_fps
from retro_fps import engine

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
