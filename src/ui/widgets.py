from __future__ import annotations

from typing import Callable

import pygame

from src.domain.models import Personagem


class HealthBar:
    """Barra de vida animada ligada por composição a um Personagem."""

    def __init__(
        self,
        model: Personagem,
        rect: pygame.Rect,
        font: pygame.font.Font,
        small_font: pygame.font.Font,
    ) -> None:
        self.model = model
        self.rect = rect
        self._font = font
        self._small_font = small_font
        self._displayed_hp = float(model.vida)

    def update(self, dt: float) -> None:
        target = float(self.model.vida)
        diff = target - self._displayed_hp
        self._displayed_hp += diff * min(1.0, 10.0 * dt)

    def draw(self, surface: pygame.Surface) -> None:
        panel_rect = self.rect.inflate(18, 42)
        panel_rect.top = self.rect.top - 30
        pygame.draw.rect(surface, (28, 32, 46), panel_rect, border_radius=10)
        pygame.draw.rect(surface, (74, 84, 114), panel_rect, width=2, border_radius=10)

        title = f"{self.model.nome} ({self.model.classe_nome})"
        if self.model.defendendo:
            title += "  [DEFENDENDO]"
        title_surf = self._font.render(title, True, (238, 241, 250))
        surface.blit(title_surf, (self.rect.left, self.rect.top - 24))

        # Fundo da barra
        pygame.draw.rect(surface, (18, 20, 28), self.rect, border_radius=6)

        ratio = max(0.0, min(1.0, self._displayed_hp / self.model.vida_maxima))
        fill_width = int(self.rect.width * ratio)
        if ratio > 0.55:
            color = (72, 199, 116)
        elif ratio > 0.25:
            color = (242, 183, 5)
        else:
            color = (232, 74, 95)

        if fill_width > 0:
            fill_rect = pygame.Rect(self.rect.left, self.rect.top, fill_width, self.rect.height)
            pygame.draw.rect(surface, color, fill_rect, border_radius=6)

        pygame.draw.rect(surface, (190, 200, 225), self.rect, width=1, border_radius=6)

        hp_text = self._small_font.render(f"{self.model.vida} / {self.model.vida_maxima} HP", True, (245, 247, 255))
        hp_pos = hp_text.get_rect(center=self.rect.center)
        surface.blit(hp_text, hp_pos)


class ActionButton:
    """Botão clicável com suporte a atalho de teclado e estado desabilitado."""

    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        shortcut: str,
        accent_color: tuple[int, int, int],
        font: pygame.font.Font,
        on_click: Callable[[], None],
    ) -> None:
        self.rect = rect
        self.label = label
        self.shortcut = shortcut
        self.accent_color = accent_color
        self._font = font
        self.on_click = on_click
        self.enabled = True
        self._hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            self._hovered = False
            return False

        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.enabled:
            bg = (38, 41, 52)
            border = (65, 70, 88)
            text_color = (120, 126, 145)
        elif self._hovered:
            bg = tuple(min(255, c // 2 + 30) for c in self.accent_color)
            border = self.accent_color
            text_color = (255, 255, 255)
        else:
            bg = (32, 37, 54)
            border = self.accent_color
            text_color = (235, 240, 252)

        pygame.draw.rect(surface, bg, self.rect, border_radius=10)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=10)

        text = self._font.render(f"[{self.shortcut}] {self.label}", True, text_color)
        surface.blit(text, text.get_rect(center=self.rect.center))


class FloatingText:
    """Texto flutuante animado para exibir dano, bloqueio ou cura na arena."""

    def __init__(
        self,
        text: str,
        pos: tuple[float, float],
        color: tuple[int, int, int],
        font: pygame.font.Font,
    ) -> None:
        self.text = text
        self.x, self.y = pos
        self.color = color
        self._font = font
        self.lifetime = 1.15
        self._elapsed = 0.0

    @property
    def alive(self) -> bool:
        return self._elapsed < self.lifetime

    def update(self, dt: float) -> None:
        self._elapsed += dt
        self.y -= 42.0 * dt

    def draw(self, surface: pygame.Surface) -> None:
        alpha = int(255 * max(0.0, 1.0 - (self._elapsed / self.lifetime)))
        surf = self._font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        shadow = self._font.render(self.text, True, (10, 10, 14))
        shadow.set_alpha(alpha)
        rect = surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(surf, rect)
