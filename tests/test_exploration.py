"""Seleção de mapa, perfil e materiais na aplicação externa de exploração."""

import runpy
import subprocess
import sys
from math import pi
from pathlib import Path
from shutil import copyfile
from textwrap import dedent

import pygame
import pytest

import retro_fps
from retro_fps import engine
from retro_fps.renderer import CEILING_COLOR, FLOOR_COLOR, WALL_X_COLOR

PROJECT = Path(__file__).resolve().parents[1]
EXPLORATION = PROJECT / "examples" / "exploration" / "main.py"
MAPS = PROJECT / "maps"
WALL_TEXTURE = PROJECT / "assets" / "textures" / "wall-stripes.png"
CORRIDOR_MATERIALS = MAPS / "corridor.materials.toml"
STRIPES_TABLE = '[textures]\nstripes = "faixas.png"\n'


@pytest.mark.parametrize(
    "arguments, code, message",
    [
        (["--help"], 0, "WASD"),
        ([], 2, "MAPA"),
        (["invalid.map"], 2, "invalid.map:3"),
        (["invalid.map", "--texture", "unused.png"], 2, "invalid.map:3"),
        (["invalid.map", "--texture"], 2, "--texture"),
        (["invalid.map", "--materials", "unused.toml"], 2, "invalid.map:3"),
        (["invalid.map", "--materials"], 2, "--materials"),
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
    if code == 0:
        assert "--texture IMAGEM" in result.stdout
        assert "--materials ARQUIVO" in result.stdout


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
    assert call["wall_texture"] is None
    assert call["materials"] is None
    window, render = call["config"], call["render_config"]
    assert (window.width, window.height) == window_size
    assert (render.internal_width, render.internal_height) == render_size


@pytest.mark.parametrize("has_file", [False, True], ids=["missing", "corrupt"])
def test_example_reports_texture_error_before_display(
    monkeypatch, tmp_path, capsys, has_file
):
    texture = tmp_path / "imagem inválida.png"
    if has_file:
        texture.write_bytes(b"Este arquivo nao tem pixels.")

    def unexpected_run(**kwargs):
        pytest.fail("O executor deve ser chamado somente com uma imagem válida.")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(engine, "run", unexpected_run)
    main = runpy.run_path(str(EXPLORATION))["main"]

    with pytest.raises(SystemExit) as exit_info:
        main([str(MAPS / "room.map"), "--texture", texture.name])
    assert exit_info.value.code == 2
    error = capsys.readouterr().err
    assert "Não foi possível carregar a textura" in error
    assert texture.name in error
    assert "Traceback" not in error
    assert not pygame.display.get_init()


@pytest.mark.parametrize(
    "content, message",
    [
        (None, "materiais da fase.toml"),
        ("[textures\n", "materiais da fase.toml"),
        ('[textures]\nstripes = "ausente.png"\n', "ausente.png"),
        (
            STRIPES_TABLE + '[[walls]]\ncell = [2, 2]\nmaterial = "outro"\n',
            "'outro' da entrada 1 é desconhecido",
        ),
        (
            STRIPES_TABLE
            + '[[walls]]\ncell = [2, 2]\nface = "north"\nmaterial = "stripes"\n' * 2,
            "repetido para (2, 2, 'north')",
        ),
        (
            STRIPES_TABLE + '[[walls]]\ncell = [1, 1]\nmaterial = "stripes"\n',
            "(1, 1) precisa ser uma parede",
        ),
        (
            STRIPES_TABLE
            + '[[walls]]\ncell = [2, 2]\nface = "up"\nmaterial = "stripes"\n',
            "Face de parede inválida",
        ),
        (
            STRIPES_TABLE + '[[walls]]\ncell = [true, 2]\nmaterial = "stripes"\n',
            "exige dois inteiros",
        ),
        (
            STRIPES_TABLE + '[[floors]]\ncell = [2, 2]\nmaterial = "stripes"\n',
            "(2, 2) precisa ser livre",
        ),
        (
            STRIPES_TABLE
            + '[[floors]]\ncell = [2, 1]\nface = "north"\nmaterial = "stripes"\n',
            "[[floors]] exige somente cell e material",
        ),
        (
            STRIPES_TABLE + '[[floors]]\ncell = [2, 1]\nmaterial = "stripes"\n' * 2,
            "repetido para (2, 1) em [[floors]]",
        ),
        (
            STRIPES_TABLE + '[[ceilings]]\ncell = [2, 2]\nmaterial = "stripes"\n',
            "(2, 2) precisa ser livre",
        ),
        (
            STRIPES_TABLE
            + '[[ceilings]]\ncell = [2, 1]\nface = "north"\nmaterial = "stripes"\n',
            "[[ceilings]] exige somente cell e material",
        ),
    ],
)
def test_example_rejects_invalid_material_files_before_display(
    monkeypatch, tmp_path, capsys, content, message
):
    path = tmp_path / "materiais da fase.toml"
    copyfile(WALL_TEXTURE, tmp_path / "faixas.png")
    if content is not None:
        path.write_text(content, encoding="utf-8")

    def unexpected_run(**kwargs):
        pytest.fail("O executor deve ser chamado somente com materiais válidos.")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(engine, "run", unexpected_run)
    main = runpy.run_path(str(EXPLORATION))["main"]
    with pytest.raises(SystemExit) as exit_info:
        main([str(MAPS / "corridor.map"), "--materials", str(path)])
    assert exit_info.value.code == 2
    error = capsys.readouterr().err
    assert "Não foi possível carregar os materiais" in error
    assert path.name in error
    assert message in error
    assert "Traceback" not in error
    assert not pygame.display.get_init()


@pytest.fixture(params=["relative", "absolute", "symlink"])
def outside_material_directory(monkeypatch, tmp_path, request):
    workspace = tmp_path / "cena"
    outside = tmp_path / "cena-vizinha"
    workspace.mkdir()
    outside.mkdir()
    (outside / "materiais.toml").write_text("[textures]\n", encoding="utf-8")
    copyfile(WALL_TEXTURE, outside / "faixas.png")
    monkeypatch.chdir(workspace)

    if request.param == "relative":
        reference = Path("..") / outside.name
    elif request.param == "absolute":
        reference = outside
    else:
        reference = Path("vizinha")
        try:
            (workspace / reference).symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            pytest.skip(f"Links simbólicos indisponíveis: {error}")
    return outside, reference


def test_example_rejects_toml_outside_material_directories(
    monkeypatch, capsys, outside_material_directory
):
    outside, reference = outside_material_directory
    outside_file = (outside / "materiais.toml").resolve()
    open_file = Path.open

    def check_file(path, *args, **kwargs):
        if path.resolve() == outside_file:
            pytest.fail("A CLI tentou abrir o TOML da pasta vizinha.")
        return open_file(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", check_file)
    main = runpy.run_path(str(EXPLORATION))["main"]
    with pytest.raises(SystemExit) as exit_info:
        main(
            [
                str(MAPS / "corridor.map"),
                "--materials",
                str(reference / outside_file.name),
            ]
        )

    assert exit_info.value.code == 2
    assert "fora dos diretórios permitidos" in capsys.readouterr().err
    assert not pygame.display.get_init()


def test_toml_rejects_texture_outside_material_directories(
    monkeypatch, capsys, outside_material_directory
):
    _, reference = outside_material_directory
    image = (reference / "faixas.png").as_posix()
    path = Path("materiais.toml")
    path.write_text(
        f'[textures]\nstripes = "{image}"\n'
        '[[walls]]\ncell = [2, 2]\nmaterial = "stripes"\n',
        encoding="utf-8",
    )

    def unexpected_load(*args, **kwargs):
        pytest.fail("A CLI tentou carregar a imagem da pasta vizinha.")

    monkeypatch.setattr(pygame.image, "load", unexpected_load)
    main = runpy.run_path(str(EXPLORATION))["main"]
    with pytest.raises(SystemExit) as exit_info:
        main([str(MAPS / "corridor.map"), "--materials", str(path)])

    assert exit_info.value.code == 2
    error = capsys.readouterr().err
    assert "materiais.toml" in error
    assert "fora dos diretórios permitidos" in error
    assert not pygame.display.get_init()


def test_example_reuses_images_from_the_toml_and_general_texture(monkeypatch, tmp_path):
    folder = tmp_path / "cena"
    folder.mkdir()
    image = folder / "faixas.png"
    copyfile(WALL_TEXTURE, image)
    path = folder / "materiais.toml"
    path.write_text(
        dedent("""\
            [textures]
            stripes = "faixas.png"
            alias = "../cena/faixas.png"

            [[walls]]
            cell = [2, 2]
            material = "stripes"

            [[walls]]
            cell = [2, 2]
            face = "north"
            material = "alias"

            [[floors]]
            cell = [2, 1]
            material = "alias"

            [[ceilings]]
            cell = [2, 1]
            material = "stripes"
            """),
        encoding="utf-8",
    )
    load = pygame.image.load
    opened = []
    calls = []

    def load_image(filename):
        opened.append(Path(filename))
        return load(filename)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pygame.image, "load", load_image)
    monkeypatch.setattr(engine, "run", lambda **kwargs: calls.append(kwargs))
    main = runpy.run_path(str(EXPLORATION))["main"]
    main(
        [
            str(MAPS / "corridor.map"),
            "--materials",
            "cena/materiais.toml",
            "--texture",
            "cena/faixas.png",
        ]
    )
    assert opened == [image.resolve()]
    (call,) = calls
    assert call["materials"].walls[(2, 2)] is call["wall_texture"]
    assert call["materials"].wall_faces[(2, 2, "north")] is call["wall_texture"]
    assert call["materials"].floors[(2, 1)] is call["wall_texture"]
    assert call["materials"].ceilings[(2, 1)] is call["wall_texture"]


def test_example_presents_all_surface_materials_in_the_same_frame(
    monkeypatch, tmp_path
):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)
    main = runpy.run_path(str(EXPLORATION))["main"]
    flip = pygame.display.flip
    sampled_colors = []

    def inspect_frame():
        screen = pygame.display.get_surface()
        sampled_colors.append(
            (
                screen.get_at((320, 240))[:3],
                screen.get_at((600, 240))[:3],
                screen.get_at((320, 438))[:3],
                screen.get_at((320, 400))[:3],
                screen.get_at((320, 40))[:3],
                screen.get_at((320, 78))[:3],
            )
        )
        flip()
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    monkeypatch.setattr(pygame.display, "flip", inspect_frame)
    main([str(MAPS / "corridor.map"), "--materials", str(CORRIDOR_MATERIALS)])

    # Em 320 × 200, a coluna 160 chega à parede leste (7, 1). A coluna 300
    # cruza y=2 em x≈2.49, na face norte de (2, 2). A janela dobra as
    # colunas e acrescenta 40 pixels de margem acima da imagem.
    # Na coluna 160, as linhas 199 e 180 têm profundidade de cerca de
    # 1.39 e 1.72. O piso cai em x≈2.89 e x≈3.22, ambos na linha 1 do mapa.
    # Na textura, as colunas 57 e 14 com linha 32 dão as duas cores abaixo.
    # As linhas 0 e 19 consultam as mesmas células para o teto.
    assert sampled_colors == [
        (
            (170, 140, 80),
            (18, 90, 150),
            (101, 190, 175),
            (30, 140, 80),
            (235, 140, 80),
            (101, 190, 175),
        )
    ]
    assert not pygame.display.get_init()


def test_fortress_presents_textured_frame_and_closes_with_escape(monkeypatch, tmp_path):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)
    main = runpy.run_path(str(EXPLORATION))["main"]
    textures = PROJECT / "assets" / "textures" / "fortress"
    basalt = textures / "basalt-wall.png"
    plaque = pygame.image.load(textures / "compass-plaque.png")
    carpet = pygame.image.load(textures / "wine-carpet.png")
    ceiling = pygame.image.load(textures / "stone-ceiling.png")
    flip = pygame.display.flip
    sampled_colors = []

    def inspect_frame():
        screen = pygame.display.get_surface()
        assert screen.get_size() == (1280, 720)
        sampled_colors.append(
            (
                screen.get_at((195, 360))[:3],
                screen.get_at((199, 364))[:3],
                screen.get_at((640, 719))[:3],
                screen.get_at((640, 0))[:3],
            )
        )
        flip()
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    monkeypatch.setattr(pygame.display, "flip", inspect_frame)
    main(
        [
            str(MAPS / "fortress.map"),
            "--materials",
            str(MAPS / "fortress.materials.toml"),
            "--texture",
            str(basalt),
            "--profile",
            "presentation",
        ]
    )

    # O raio da coluna 39 atinge x=5 a 2,5 unidades do início, em y≈2,50.
    # O pixel (39, 72) lê o centro da placa e vira um bloco de 5 × 5.
    # As extremidades da coluna 128 consultam x≈4,05 e y≈3,50 em ambos
    # os planos. O ponto da célula (4, 3) ocupa o texel (1, 16).
    plaque_center = plaque.get_at((16, 16))[:3]
    assert sampled_colors == [
        (
            plaque_center,
            plaque_center,
            carpet.get_at((1, 16))[:3],
            ceiling.get_at((1, 16))[:3],
        )
    ]
    assert not pygame.display.get_init()


@pytest.mark.parametrize("with_texture", [False, True], ids=["solid", "textured"])
@pytest.mark.parametrize("filename", ["room.map", "corridor.map"])
@pytest.mark.parametrize(
    "profile, window_size, image_height, exit_type",
    [
        ("default", (640, 480), 400, pygame.QUIT),
        ("large", (800, 600), 500, pygame.KEYDOWN),
    ],
)
def test_example_presents_frame_and_closes_for_map_and_profile(
    monkeypatch,
    tmp_path,
    filename,
    profile,
    window_size,
    image_height,
    exit_type,
    with_texture,
):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.chdir(tmp_path)
    arguments = [str(EXPLORATION), str(MAPS / filename), "--profile", profile]
    if with_texture:
        texture = tmp_path / "faixas da parede.png"
        copyfile(WALL_TEXTURE, texture)
        arguments.extend(("--texture", texture.name))
    monkeypatch.setattr(sys, "argv", arguments)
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
    # O pixel logo à direita e abaixo do meio lê a terceira faixa vertical
    # e a quinta horizontal, com vermelho 170, verde 140 e azul 80.
    expected_color = (170, 140, 80) if with_texture else WALL_X_COLOR
    assert frame.get_at((x, height // 2))[:3] == expected_color
    # A imagem foi ampliada por um fator de 2 e centralizada com faixas pretas.
    assert frame.get_at((x, padding - 1))[:3] == (0, 0, 0)
    assert frame.get_at((x, padding))[:3] == CEILING_COLOR
    assert frame.get_at((x, height - padding - 1))[:3] == FLOOR_COLOR
    assert frame.get_at((x, height - padding))[:3] == (0, 0, 0)


@pytest.mark.parametrize("filename, east_face", [("room.map", 4), ("corridor.map", 7)])
def test_textured_exploration_through_collision_and_turn(filename, east_face):
    scene = retro_fps.load_map(MAPS / filename)
    texture = pygame.image.load(str(WALL_TEXTURE))
    session = retro_fps.Session(scene.world, scene.player, wall_texture=texture)
    frame = pygame.Surface((320, 200))
    start_y = scene.player.position[1]
    forward = retro_fps.MovementCommand(forward=1)
    step = 1 / 30

    session.draw(frame)
    # As paredes iniciais estão a 1.5 e 5.5 unidades. Nas duas, a altura
    # projetada fica abaixo de 200 pixels, deixando teto e piso visíveis.
    assert frame.get_at((160, 0))[:3] == CEILING_COLOR
    assert frame.get_at((160, 199))[:3] == FLOOR_COLOR

    for _ in range(180):
        session.update(forward, step)
    blocked = session.player
    x, y = blocked.position
    # O círculo para a até um passo de 1/30 da posição de contato em x.
    limit = east_face - 0.2
    assert limit - step - 1e-12 <= x < limit
    assert y == start_y
    assert session.update(forward, step) == blocked

    session.draw(frame)
    # Perto da parede, a projeção passa de 1100 pixels. Do topo à base
    # da tela, a faixa visível da textura fica nas duas bandas do meio.
    assert frame.get_at((160, 0))[:3] == (170, 105, 80)
    assert frame.get_at((160, 199))[:3] == (170, 140, 80)

    turn = retro_fps.MovementCommand(turn=1)
    for _ in range(30):
        session.update(turn, step)
    assert session.player.angle == pytest.approx(pi / 2)
    assert session.player.position == blocked.position
    session.draw(frame)
    # A vista sul amostra x a mais de 3/4 da célula. Lê x em ordem
    # decrescente, portanto aparece a primeira faixa vermelha, de valor 30.
    assert frame.get_at((160, 100))[:3] == (30, 140, 80)

    for _ in range(30):
        session.update(forward, step)
    assert session.player.position == pytest.approx((x, y + 1))
    strafe = retro_fps.MovementCommand(strafe=1)
    for _ in range(15):
        session.update(strafe, step)
    # Olhando para sul, a direita aponta para oeste. Meio segundo a
    # 1 unidade/s desloca x em -0.5, chegando à terceira faixa invertida.
    assert session.player.position == pytest.approx((x - 0.5, y + 1))
    session.draw(frame)
    assert frame.get_at((160, 100))[:3] == (170, 140, 80)
