from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame


@dataclass
class Animation:
    """Gerencia a reprodução temporal de uma sequência de frames (baseada em dt)."""

    frames: list[pygame.Surface]
    fps: float = 8.0
    loop: bool = True

    def __post_init__(self) -> None:
        self._elapsed: float = 0.0
        self._index: int = 0
        self._finished: bool = False

    def reset(self) -> None:
        self._elapsed = 0.0
        self._index = 0
        self._finished = False

    def update(self, dt: float) -> None:
        if not self.frames or self._finished:
            return
        frame_duration = 1.0 / max(0.1, self.fps)
        self._elapsed += dt
        while self._elapsed >= frame_duration:
            self._elapsed -= frame_duration
            if self._index + 1 < len(self.frames):
                self._index += 1
            elif self.loop:
                self._index = 0
            else:
                self._finished = True
                break

    @property
    def current_frame(self) -> pygame.Surface:
        return self.frames[self._index]

    @property
    def finished(self) -> bool:
        return self._finished


class AssetManager:
    """Carrega, fatia e armazena spritesheets e fontes em cache."""

    def __init__(self, assets_dir: Path) -> None:
        self._assets_dir = assets_dir
        self._spritesheet_cache: dict[tuple[str, int, int, tuple[int, int]], list[pygame.Surface]] = {}
        self._font_cache: dict[tuple[str | None, int], pygame.font.Font] = {}

    def load_spritesheet(
        self,
        relative_path: str,
        columns: int = 4,
        rows: int = 1,
        target_size: tuple[int, int] = (180, 180),
    ) -> list[pygame.Surface]:
        """Fatia um spritesheet em grade uniforme e aplica escala pixel-perfect."""
        cache_key = (relative_path, columns, rows, target_size)
        if cache_key in self._spritesheet_cache:
            return self._spritesheet_cache[cache_key]

        full_path = self._assets_dir / relative_path
        sheet = pygame.image.load(str(full_path)).convert_alpha()
        sheet_w, sheet_h = sheet.get_size()
        frame_w = sheet_w // columns
        frame_h = sheet_h // rows

        frames: list[pygame.Surface] = []
        for row in range(rows):
            for col in range(columns):
                rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                frame = sheet.subsurface(rect).copy()
                if target_size != (frame_w, frame_h):
                    frame = pygame.transform.scale(frame, target_size)
                frames.append(frame)

        self._spritesheet_cache[cache_key] = frames
        return frames

    def get_font(self, size: int, bold: bool = False) -> pygame.font.Font:
        key = ("arial_bold" if bold else "arial", size)
        if key not in self._font_cache:
            self._font_cache[key] = pygame.font.SysFont("segoeui", size, bold=bold)
        return self._font_cache[key]
