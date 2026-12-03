"""Camada de engine reutilizável: loop de cenas e gerenciamento de assets."""

from src.engine.assets import Animation, AssetManager
from src.engine.scene import Scene, SceneManager

__all__ = ["Animation", "AssetManager", "Scene", "SceneManager"]
