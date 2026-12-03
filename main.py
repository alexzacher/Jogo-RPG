from __future__ import annotations

from pathlib import Path

import pygame

from src.domain.models import Orc, Personagem
from src.engine.assets import AssetManager
from src.engine.scene import SceneManager
from src.scenes.battle_scene import BattleScene
from src.scenes.select_scene import CharacterSelectScene

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 600
FPS = 60


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Gravity RPG - POO & Pygame")
    clock = pygame.time.Clock()

    assets_dir = Path(__file__).resolve().parent / "assets"
    assets = AssetManager(assets_dir)

    manager: SceneManager

    def open_menu() -> None:
        manager.switch_to(CharacterSelectScene(assets, start_battle))

    def start_battle(hero: Personagem, enemy: Personagem) -> None:
        hero_cls = type(hero)
        hero_name = hero.nome

        def restart() -> None:
            start_battle(hero_cls(hero_name), Orc("Grom, o Orc"))

        manager.switch_to(BattleScene(hero, enemy, assets, open_menu, restart))

    manager = SceneManager(CharacterSelectScene(assets, start_battle))

    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                manager.handle_event(event)

        manager.update(dt)
        manager.draw(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
