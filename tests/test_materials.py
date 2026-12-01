"""Contrato das associações por célula e face antes de abrir a janela."""

import pygame
import pytest

from retro_fps import PlayerState, SceneMaterials, World, engine


def test_materials_keep_a_copy_of_the_associations():
    cell_texture = pygame.Surface((1, 1))
    face_texture = pygame.Surface((2, 1))
    floor_texture = pygame.Surface((1, 2))
    ceiling_texture = pygame.Surface((2, 2))
    walls = {(1, 0): cell_texture}
    wall_faces = {(1, 0, "west"): face_texture}
    floors = {(0, 0): floor_texture}
    ceilings = {(0, 0): ceiling_texture}
    materials = SceneMaterials(
        walls=walls, wall_faces=wall_faces, floors=floors, ceilings=ceilings
    )
    walls.clear()
    wall_faces.clear()
    floors.clear()
    ceilings.clear()

    assert materials.wall_texture_at(1, 0, "east") is cell_texture
    assert materials.wall_texture_at(1, 0, "west") is face_texture
    assert materials.wall_texture_at(4, 4, "west") is None
    assert materials.floors[(0, 0)] is floor_texture
    assert materials.ceilings[(0, 0)] is ceiling_texture


@pytest.mark.parametrize(
    "field, target, texture, error, message",
    [
        ("walls", (0, 0), pygame.Surface((1, 1)), ValueError, "precisa ser uma parede"),
        ("walls", (2, 0), pygame.Surface((1, 1)), ValueError, "fora da grade"),
        ("walls", (True, 0), pygame.Surface((1, 1)), TypeError, "índices"),
        ("walls", (1, 0, "west"), pygame.Surface((1, 1)), TypeError, "chave de parede"),
        ("wall_faces", (1, 0), pygame.Surface((1, 1)), TypeError, "chave de face"),
        (
            "wall_faces",
            (1, 0, "up"),
            pygame.Surface((1, 1)),
            ValueError,
            "Face de parede",
        ),
        ("walls", (1, 0), None, TypeError, "superfície Pygame"),
        ("wall_faces", (1, 0, "west"), pygame.Surface((0, 1)), ValueError, "dimensões"),
        ("floors", (1, 0), pygame.Surface((1, 1)), ValueError, "precisa ser livre"),
        ("floors", (2, 0), pygame.Surface((1, 1)), ValueError, "fora da grade"),
        ("floors", (0,), pygame.Surface((1, 1)), TypeError, "chave de piso"),
        ("floors", (0, 0), pygame.Surface((1, 0)), ValueError, "dimensões"),
        ("ceilings", (1, 0), pygame.Surface((1, 1)), ValueError, "precisa ser livre"),
        ("ceilings", (0, 0), pygame.Surface((0, 1)), ValueError, "textura de teto"),
    ],
)
def test_invalid_materials_are_rejected_before_display(
    monkeypatch, field, target, texture, error, message
):
    def unexpected_init():
        pytest.fail("Os materiais devem ser validados antes de inicializar o display.")

    monkeypatch.setattr(pygame.display, "init", unexpected_init)
    with pytest.raises(error, match=message):
        engine.run(
            world=World([[0, 1]]),
            player=PlayerState((0.5, 0.5), 0),
            materials=SceneMaterials(**{field: {target: texture}}),
        )
