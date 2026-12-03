from __future__ import annotations

from abc import ABC, abstractmethod

import pygame


class Scene(ABC):
    """Interface base (State Pattern) para todas as telas do jogo."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Processa um evento individual do Pygame."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """Atualiza lógica e animações com base no delta time (segundos)."""

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Renderiza a cena na superfície principal."""


class SceneManager:
    """Controla a cena ativa e transições limpas entre telas."""

    def __init__(self, initial_scene: Scene) -> None:
        self._current_scene: Scene = initial_scene

    @property
    def current_scene(self) -> Scene:
        return self._current_scene

    def switch_to(self, next_scene: Scene) -> None:
        self._current_scene = next_scene

    def handle_event(self, event: pygame.event.Event) -> None:
        self._current_scene.handle_event(event)

    def update(self, dt: float) -> None:
        self._current_scene.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        self._current_scene.draw(surface)
