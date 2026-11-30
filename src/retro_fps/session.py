"""Sessão móvel controlada por comandos e chamadas explícitas de desenho."""

from __future__ import annotations

from typing import TYPE_CHECKING

from retro_fps.camera import Camera
from retro_fps.collision import can_occupy
from retro_fps.materials import SceneMaterials, validate_wall_texture
from retro_fps.player import (
    MovementCommand,
    MovementConfig,
    PlayerState,
    update_player_in_world,
)
from retro_fps.world import World

if TYPE_CHECKING:
    from pygame import Surface


class Session:
    """Atualize um jogador no mundo e desenhe seu ponto de vista sob demanda."""

    def __init__(
        self,
        world: World,
        player: PlayerState,
        *,
        movement_config: MovementConfig | None = None,
        field_of_view: float | None = None,
        wall_texture: Surface | None = None,
        materials: SceneMaterials | None = None,
    ) -> None:
        if movement_config is None:
            movement_config = MovementConfig()
        camera = (
            Camera(player.angle)
            if field_of_view is None
            else Camera(player.angle, field_of_view)
        )
        if not can_occupy(world, player.position, movement_config.radius):
            raise ValueError("A posição inicial deve acomodar o círculo sem contato.")
        if wall_texture is not None:
            validate_wall_texture(wall_texture)
        if materials is not None:
            if not isinstance(materials, SceneMaterials):
                raise TypeError(
                    "Use SceneMaterials para fornecer os materiais da cena."
                )
            materials.validate_for(world)

        self._world = world
        self._player = player
        self._movement_config = movement_config
        self._field_of_view = camera.field_of_view
        self._wall_texture = wall_texture
        self._materials = materials

    @property
    def player(self) -> PlayerState:
        """Estado imutável do jogador após a última atualização."""
        return self._player

    def update(self, command: MovementCommand, delta_time: float) -> PlayerState:
        """Aplique um comando com colisões, usando um intervalo em segundos."""
        self._player = update_player_in_world(
            self._world, self._player, command, self._movement_config, delta_time
        )
        return self._player

    def draw(self, surface: Surface) -> None:
        """Desenhe o estado atual na superfície fornecida pela aplicação."""
        from retro_fps.renderer import render_scene

        player = self._player
        camera = Camera(player.angle, self._field_of_view)
        render_scene(
            surface,
            self._world,
            player.position,
            camera,
            wall_texture=self._wall_texture,
            materials=self._materials,
        )
