from __future__ import annotations

import pygame

from src.domain.models import Personagem
from src.engine.assets import Animation, AssetManager


class CharacterSprite(pygame.sprite.Sprite):
    """Adaptador visual (View) que representa um Personagem do domínio em Pygame."""

    SPRITE_KEYS = {
        "Guerreiro": "guerreiro",
        "Mago": "mago",
        "Orc": "orc",
    }

    def __init__(
        self,
        model: Personagem,
        assets: AssetManager,
        position: tuple[int, int],
        facing_left: bool = False,
        sprite_size: tuple[int, int] = (200, 200),
    ) -> None:
        super().__init__()
        self.model = model
        self._facing_left = facing_left
        self._base_pos = pygame.math.Vector2(position)
        self._current_pos = pygame.math.Vector2(position)

        key = self.SPRITE_KEYS.get(model.classe_nome, "guerreiro")
        self._animations: dict[str, Animation] = {
            "idle": Animation(
                assets.load_spritesheet(f"sprites/{key}/idle.png", columns=4, target_size=sprite_size),
                fps=5.5,
                loop=True,
            ),
            "attack": Animation(
                assets.load_spritesheet(f"sprites/{key}/attack.png", columns=4, target_size=sprite_size),
                fps=9.5,
                loop=False,
            ),
            "defend": Animation(
                assets.load_spritesheet(f"sprites/{key}/defend.png", columns=4, target_size=sprite_size),
                fps=7.5,
                loop=False,
            ),
        }

        self._state = "idle"
        self._hit_flash_timer = 0.0
        self._lunge_offset = 0.0
        self._defend_loop_hold = False

        self.image = self._get_transformed_frame()
        self.rect = self.image.get_rect(midbottom=(int(self._current_pos.x), int(self._current_pos.y)))

    @property
    def is_animating_action(self) -> bool:
        return self._state in ("attack", "defend") and not self._animations[self._state].finished

    def play_attack(self) -> None:
        self._state = "attack"
        self._defend_loop_hold = False
        self._animations["attack"].reset()
        self._lunge_offset = -24.0 if self._facing_left else 24.0

    def play_defend(self) -> None:
        self._state = "defend"
        self._defend_loop_hold = True
        self._animations["defend"].reset()

    def play_idle(self) -> None:
        self._state = "idle"
        self._defend_loop_hold = False
        self._animations["idle"].reset()

    def trigger_hit_flash(self) -> None:
        self._hit_flash_timer = 0.24

    def _get_transformed_frame(self) -> pygame.Surface:
        frame = self._animations[self._state].current_frame
        if self._facing_left:
            frame = pygame.transform.flip(frame, True, False)
        else:
            frame = frame.copy()

        if not self.model.esta_vivo:
            frame.set_alpha(95)
        elif self._hit_flash_timer > 0:
            flash = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
            flash.fill((155, 20, 20, 0))
            frame.blit(flash, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return frame

    def update(self, dt: float) -> None:
        anim = self._animations[self._state]
        anim.update(dt)

        # Retorna para idle automaticamente após ataque, ou mantém última pose se defendendo
        if self._state == "attack" and anim.finished:
            self.play_idle()
        elif self._state == "defend" and anim.finished and not self.model.defendendo:
            self.play_idle()

        if self._hit_flash_timer > 0:
            self._hit_flash_timer = max(0.0, self._hit_flash_timer - dt)

        # Suaviza deslocamento da investida de ataque
        self._lunge_offset *= max(0.0, 1.0 - 8.0 * dt)
        shake_x = 6.0 if int(self._hit_flash_timer * 45) % 2 == 1 and self._hit_flash_timer > 0 else 0.0

        self._current_pos.x = self._base_pos.x + self._lunge_offset + shake_x
        self._current_pos.y = self._base_pos.y

        self.image = self._get_transformed_frame()
        self.rect = self.image.get_rect(midbottom=(int(self._current_pos.x), int(self._current_pos.y)))
