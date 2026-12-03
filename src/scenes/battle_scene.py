from __future__ import annotations

import random
from typing import Callable

import pygame

from src.domain.models import AcaoResultado, Personagem
from src.engine.assets import AssetManager
from src.engine.scene import Scene
from src.ui.sprites import CharacterSprite
from src.ui.widgets import ActionButton, FloatingText, HealthBar


class BattleScene(Scene):
    """Cena de combate por turnos conectando os modelos do RPG à UI do Pygame."""

    def __init__(
        self,
        hero: Personagem,
        enemy: Personagem,
        assets: AssetManager,
        on_return_menu: Callable[[], None],
        on_restart: Callable[[], None],
    ) -> None:
        self._hero = hero
        self._enemy = enemy
        self._assets = assets
        self._on_return_menu = on_return_menu
        self._on_restart = on_restart

        self._title_font = assets.get_font(22, bold=True)
        self._ui_font = assets.get_font(17, bold=True)
        self._small_font = assets.get_font(14)
        self._float_font = assets.get_font(24, bold=True)
        self._banner_font = assets.get_font(38, bold=True)

        self._hero_sprite = CharacterSprite(hero, assets, (240, 404), facing_left=False, sprite_size=(220, 220))
        self._enemy_sprite = CharacterSprite(enemy, assets, (720, 404), facing_left=True, sprite_size=(220, 220))
        self._sprite_group = pygame.sprite.Group(self._hero_sprite, self._enemy_sprite)

        self._hero_bar = HealthBar(hero, pygame.Rect(65, 78, 320, 24), self._ui_font, self._small_font)
        self._enemy_bar = HealthBar(enemy, pygame.Rect(575, 78, 320, 24), self._ui_font, self._small_font)

        self._buttons = [
            ActionButton(pygame.Rect(40, 455, 165, 50), "Atacar", "1", (232, 92, 92), self._ui_font, self._player_attack),
            ActionButton(pygame.Rect(218, 455, 165, 50), "Defender", "2", (92, 165, 245), self._ui_font, self._player_defend),
            ActionButton(pygame.Rect(396, 455, 165, 50), "Curar", "3", (88, 204, 128), self._ui_font, self._player_heal),
        ]

        self._restart_btn = pygame.Rect(280, 320, 190, 48)
        self._menu_btn = pygame.Rect(490, 320, 190, 48)

        self._turn_state = "player_input"  # "player_input" | "enemy_wait" | "battle_over"
        self._enemy_delay_timer = 0.0
        self._floating_texts: list[FloatingText] = []
        self._combat_log: list[str] = [
            f"{hero.nome} ({hero.classe_nome}) entrou na arena contra {enemy.nome}!",
            "Seu turno: escolha Atacar [1], Defender [2] ou Curar [3].",
        ]

    def _add_log(self, msg: str) -> None:
        self._combat_log.append(msg)
        if len(self._combat_log) > 4:
            self._combat_log.pop(0)

    def _spawn_feedback(self, resultado: AcaoResultado, actor_sprite: CharacterSprite, target_sprite: CharacterSprite) -> None:
        if resultado.tipo == "ataque":
            actor_sprite.play_attack()
            target_sprite.trigger_hit_flash()
            label = f"-{resultado.valor}" + (" (BLOQ!)" if resultado.bloqueado else "")
            color = (255, 200, 90) if resultado.bloqueado else (255, 95, 95)
            self._floating_texts.append(
                FloatingText(label, (target_sprite.rect.centerx, target_sprite.rect.top + 30), color, self._float_font)
            )
        elif resultado.tipo == "defesa":
            actor_sprite.play_defend()
            self._floating_texts.append(
                FloatingText("ESCUDO!", (actor_sprite.rect.centerx, actor_sprite.rect.top + 30), (110, 190, 255), self._float_font)
            )
        elif resultado.tipo == "cura":
            self._floating_texts.append(
                FloatingText(f"+{resultado.valor} HP", (actor_sprite.rect.centerx, actor_sprite.rect.top + 30), (105, 235, 145), self._float_font)
            )
        self._add_log(resultado.mensagem)

    def _finish_player_action(self) -> None:
        if not self._enemy.esta_vivo or not self._hero.esta_vivo:
            self._turn_state = "battle_over"
            return
        self._turn_state = "enemy_wait"
        self._enemy_delay_timer = 0.85

    def _player_attack(self) -> None:
        if self._turn_state != "player_input":
            return
        res = self._hero.atacar(self._enemy, dano_max=34)
        self._spawn_feedback(res, self._hero_sprite, self._enemy_sprite)
        self._finish_player_action()

    def _player_defend(self) -> None:
        if self._turn_state != "player_input":
            return
        res = self._hero.defender()
        self._spawn_feedback(res, self._hero_sprite, self._enemy_sprite)
        self._finish_player_action()

    def _player_heal(self) -> None:
        if self._turn_state != "player_input":
            return
        res = self._hero.curar()
        self._spawn_feedback(res, self._hero_sprite, self._enemy_sprite)
        self._finish_player_action()

    def _execute_enemy_turn(self) -> None:
        if not self._enemy.esta_vivo:
            self._turn_state = "battle_over"
            return

        # IA simples: pode curar se HP estiver baixo, defender ocasionalmente, ou atacar
        hp_ratio = self._enemy.vida / self._enemy.vida_maxima
        roll = random.random()
        if hp_ratio < 0.35 and roll < 0.35:
            res = self._enemy.curar()
        elif roll < 0.20 and not self._enemy.defendendo:
            res = self._enemy.defender()
        else:
            res = self._enemy.atacar(self._hero, dano_max=28)

        self._spawn_feedback(res, self._enemy_sprite, self._hero_sprite)

        if not self._hero.esta_vivo or not self._enemy.esta_vivo:
            self._turn_state = "battle_over"
        else:
            self._turn_state = "player_input"

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._turn_state == "battle_over":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self._on_restart()
                elif event.key == pygame.K_ESCAPE:
                    self._on_return_menu()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._restart_btn.collidepoint(event.pos):
                    self._on_restart()
                elif self._menu_btn.collidepoint(event.pos):
                    self._on_return_menu()
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self._player_attack()
            elif event.key == pygame.K_2:
                self._player_defend()
            elif event.key == pygame.K_3:
                self._player_heal()
            elif event.key == pygame.K_ESCAPE:
                self._on_return_menu()

        for btn in self._buttons:
            btn.handle_event(event)

    def update(self, dt: float) -> None:
        can_act = self._turn_state == "player_input" and not self._hero_sprite.is_animating_action
        for btn in self._buttons:
            btn.enabled = can_act

        if self._turn_state == "enemy_wait":
            self._enemy_delay_timer -= dt
            if self._enemy_delay_timer <= 0:
                self._execute_enemy_turn()

        self._sprite_group.update(dt)
        self._hero_bar.update(dt)
        self._enemy_bar.update(dt)

        for ft in self._floating_texts:
            ft.update(dt)
        self._floating_texts = [ft for ft in self._floating_texts if ft.alive]

    def _draw_arena_background(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()
        surface.fill((20, 23, 35))

        # Céu/fundo em camadas
        pygame.draw.rect(surface, (28, 32, 50), (0, 0, w, 300))
        pygame.draw.rect(surface, (36, 40, 56), (0, 300, w, 125))
        pygame.draw.line(surface, (68, 76, 104), (0, 300), (w, 300), 2)

        # Sombras dos personagens no chão
        pygame.draw.ellipse(surface, (18, 20, 29), (165, 378, 150, 28))
        pygame.draw.ellipse(surface, (18, 20, 29), (645, 378, 150, 28))

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_arena_background(surface)

        self._hero_bar.draw(surface)
        self._enemy_bar.draw(surface)

        turn_label = "SEU TURNO" if self._turn_state == "player_input" else (
            "TURNO DO ORC..." if self._turn_state == "enemy_wait" else "FIM DA BATALHA"
        )
        turn_color = (120, 225, 160) if self._turn_state == "player_input" else (245, 195, 95)
        turn_surf = self._title_font.render(turn_label, True, turn_color)
        surface.blit(turn_surf, turn_surf.get_rect(center=(surface.get_width() // 2, 34)))

        self._sprite_group.draw(surface)
        for ft in self._floating_texts:
            ft.draw(surface)

        # Painel inferior (ações + log de combate)
        panel_rect = pygame.Rect(20, 430, surface.get_width() - 40, 150)
        pygame.draw.rect(surface, (24, 27, 40), panel_rect, border_radius=12)
        pygame.draw.rect(surface, (68, 78, 108), panel_rect, width=2, border_radius=12)

        for btn in self._buttons:
            btn.draw(surface)

        # Log de combate ao lado dos botões (com quebra de linha simples)
        log_rect = pygame.Rect(580, 444, 345, 122)
        pygame.draw.rect(surface, (18, 20, 30), log_rect, border_radius=8)
        pygame.draw.rect(surface, (52, 58, 82), log_rect, width=1, border_radius=8)
        wrapped_lines: list[str] = []
        for entry in self._combat_log:
            words = entry.split(" ")
            current = ""
            for word in words:
                candidate = f"{current} {word}".strip()
                if self._small_font.size(candidate)[0] <= log_rect.width - 20:
                    current = candidate
                else:
                    if current:
                        wrapped_lines.append(current)
                    current = word
            if current:
                wrapped_lines.append(current)
        for i, line in enumerate(wrapped_lines[-5:]):
            txt = self._small_font.render(line, True, (206, 214, 236))
            surface.blit(txt, (log_rect.left + 10, log_rect.top + 8 + i * 21))

        hint = self._small_font.render("ESC: Voltar à seleção de personagem", True, (130, 140, 168))
        surface.blit(hint, (48, 526))

        if self._turn_state == "battle_over":
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            overlay.fill((10, 12, 18, 175))
            surface.blit(overlay, (0, 0))

            vitoria = self._hero.esta_vivo
            banner_txt = "VITÓRIA!" if vitoria else "DERROTA..."
            banner_color = (102, 235, 150) if vitoria else (245, 95, 105)
            banner = self._banner_font.render(banner_txt, True, banner_color)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 240)))

            pygame.draw.rect(surface, (48, 130, 88), self._restart_btn, border_radius=10)
            pygame.draw.rect(surface, (110, 220, 160), self._restart_btn, width=2, border_radius=10)
            r_txt = self._ui_font.render("Jogar Novamente [R]", True, (255, 255, 255))
            surface.blit(r_txt, r_txt.get_rect(center=self._restart_btn.center))

            pygame.draw.rect(surface, (45, 52, 74), self._menu_btn, border_radius=10)
            pygame.draw.rect(surface, (130, 145, 185), self._menu_btn, width=2, border_radius=10)
            m_txt = self._ui_font.render("Menu [ESC]", True, (255, 255, 255))
            surface.blit(m_txt, m_txt.get_rect(center=self._menu_btn.center))
