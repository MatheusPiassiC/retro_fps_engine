"""API pública da engine 2.5D educacional."""

from retro_fps.config import RenderConfig, WindowConfig
from retro_fps.map_loader import MapData, MapLoadError, load_map, parse_map
from retro_fps.materials import SceneMaterials
from retro_fps.player import MovementCommand, MovementConfig, PlayerState
from retro_fps.session import Session
from retro_fps.world import World

__all__ = [
    "MapData",
    "MapLoadError",
    "MovementCommand",
    "MovementConfig",
    "PlayerState",
    "RenderConfig",
    "SceneMaterials",
    "Session",
    "WindowConfig",
    "World",
    "load_map",
    "parse_map",
]
