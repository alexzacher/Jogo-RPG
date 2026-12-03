from __future__ import annotations

from typing import Callable, Type

import pygame

from src.domain.models import Guerreiro, Mago, Orc, Personagem
from src.engine.assets import AssetManager
from src.engine.scene import Scene
from src.ui.sprites import CharacterSprite


class CharacterSelectScene(Scene):
    """Tela inicial onde o jogador escolhe sua classe (Guerreiro ou Mago)."""

    HERO_OPTIONS: list[tuple[str, Type[Personagem], str, tuple[int, int, int]]] = [
        (
            "Guerreiro",
            Guerreiro,
            "120 HP  •  Ataque físico firme  •  Escudo resistente",
            (92, 158, 255),
        ),
        (
            "Mago",
            Mago,
            "100 HP  •  Magias elementais  •  Cura arcana superior",
            (184, 120, 255),
        ),
    ]

    def __init__(
        self,
        assets: AssetManager,
        on_start_battle: Callable[[Personagem, Personagem], None],
    ) -> None:
        self._assets = assets
        self._on_start_battle = on_start_battle
        self._selected_index = 0

        self._title_font = assets.get_font(38, bold=True)
        self._subtitle_font = assets.get_font(18)
        self._card_title_font = assets.get_font(24, bold=True)
        self._body_font = assets.get_font(16)

        self._previews: list[CharacterSprite] = [
            CharacterSprite(Guerreiro("Arthur"), assets, (320, 410), sprite_size=(190, 190)),
            CharacterSprite(Mago("Merlin"), assets, (640, 410), sprite_size=(190, 190)),
        ]
        self._orc_preview = CharacterSprite(Orc("Grom"), assets, (480, 410), facing_left=True, sprite_size=(130, 130))

        self._card_rects = [
            pygame.Rect(190, 200, 260, 290),
            pygame.Rect(510, 200, 260, 290),
        ]
        self._start_btn = pygame.Rect(330, 520, 300, 52)

    def _launch(self) -> None:
        _, hero_cls, _, _ = self.HERO_OPTIONS[self._selected_index]
        hero_name = "Arthur" if hero_cls is Guerreiro else "Merlin"
        hero = hero_cls(hero_name)
        enemy = Orc("Grom, o Orc")
        self._on_start_battle(hero, enemy)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self._selected_index = 0
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self._selected_index = 1
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._launch()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self._card_rects):
                if rect.collidepoint(event.pos):
                    if self._selected_index == idx:
                        self._launch()
                    else:
                        self._selected_index = idx
                    return
            if self._start_btn.collidepoint(event.pos):
                self._launch()

    def update(self, dt: float) -> None:
        for preview in self._previews:
            preview.update(dt)
        self._orc_preview.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((18, 21, 32))

        # Grade sutil de fundo
        w, h = surface.get_size()
        for x in range(0, w, 40):
            pygame.draw.line(surface, (24, 28, 42), (x, 0), (x, h))
        for y in range(0, h, 40):
            pygame.draw.line(surface, (24, 28, 42), (0, y), (w, y))

        title = self._title_font.render("GRAVITY RPG", True, (244, 246, 255))
        subtitle = self._subtitle_font.render(
            "Escolha sua classe para enfrentar o Orc na arena (POO + Pygame)",
            True,
            (168, 178, 206),
        )
        surface.blit(title, title.get_rect(center=(w // 2, 72)))
        surface.blit(subtitle, subtitle.get_rect(center=(w // 2, 118)))

        for idx, (name, _, desc, accent) in enumerate(self.HERO_OPTIONS):
            rect = self._card_rects[idx]
            selected = idx == self._selected_index
            bg = (30, 36, 56) if selected else (23, 26, 39)
            border = accent if selected else (62, 70, 96)
            pygame.draw.rect(surface, bg, rect, border_radius=14)
            pygame.draw.rect(surface, border, rect, width=3 if selected else 2, border_radius=14)

            label = self._card_title_font.render(name, True, (245, 247, 255))
            surface.blit(label, label.get_rect(center=(rect.centerx, rect.top + 28)))

            preview = self._previews[idx]
            surface.blit(preview.image, preview.rect)

            # Quebra simples da descrição em linhas
            parts = desc.split("  •  ")
            for line_idx, part in enumerate(parts):
                txt = self._body_font.render(part, True, (195, 205, 228))
                surface.blit(txt, txt.get_rect(center=(rect.centerx, rect.bottom - 58 + line_idx * 20)))

        # Botão iniciar
        pygame.draw.rect(surface, (52, 138, 92), self._start_btn, border_radius=12)
        pygame.draw.rect(surface, (112, 224, 160), self._start_btn, width=2, border_radius=12)
        btn_txt = self._card_title_font.render("Iniciar Batalha [Enter]", True, (255, 255, 255))
        surface.blit(btn_txt, btn_txt.get_rect(center=self._start_btn.center))
