"""Rendering module using pygame.

Draws the pixel owner buffer as a surface and overlays UI elements.
The renderer is deliberately separated from game logic and AI.
"""
from typing import Dict, List
import pygame
import numpy as np

from ..entities.seed import Seed
from ..config import WIDTH, HEIGHT, PLAYER_COLORS, BACKGROUND_COLOR
from ..core.state_machine import GameState


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 18)

    def owner_buffer_to_surface(self, owner_buffer: "np.ndarray") -> pygame.Surface:
        """Convert owner buffer to a pygame surface using color mapping.

        owner_buffer is expected shape (height, width) with small integers.
        """
        # Map owners to colors
        height, width = owner_buffer.shape
        img = np.zeros((height, width, 3), dtype=np.uint8)

        for owner_id, color in PLAYER_COLORS.items():
            if owner_id == 0:
                continue
            mask = owner_buffer == int(owner_id)
            if mask.any():
                img[mask] = np.array(color, dtype=np.uint8)

        # Unclaimed pixels keep background color
        unclaimed = owner_buffer == 0
        if unclaimed.any():
            img[unclaimed] = np.array(BACKGROUND_COLOR, dtype=np.uint8)

        # pygame expects (width, height, 3) ordering for make_surface; transpose
        surf = pygame.surfarray.make_surface(np.transpose(img, (1, 0, 2)))
        return surf

    # --- separate draw methods for UI separation ---
    def draw_game(self, owner_buffer: "np.ndarray", seeds: List[Seed], scores: Dict[int, int], turns: Dict[int, int]) -> None:
        # Draw pixel surface
        surface = self.owner_buffer_to_surface(owner_buffer)
        self.screen.blit(surface, (0, 0))

        # Draw seeds as small circles and labels
        for s in seeds:
            pygame.draw.circle(self.screen, s.color, (s.x, s.y), 4)

        # Overlay UI: scores and turn info
        y = 8
        for pid, score in scores.items():
            text = f"Player {pid}: {score} px"
            surf = self.font.render(text, True, PLAYER_COLORS.get(pid, (200, 200, 200)))
            self.screen.blit(surf, (8, y))
            y += 22

        # Turn counters
        turn_text = f"Turns - You: {turns.get(1,0)}  AI: {turns.get(2,0)}"
        surf = self.font.render(turn_text, True, (230, 230, 230))
        self.screen.blit(surf, (8, HEIGHT - 28))

        pygame.display.flip()

    def draw_main_menu(self) -> None:
        """Draw shared background/title elements for main menu; menu buttons drawn by MenuScreens."""
        self.screen.fill(BACKGROUND_COLOR)
        title_font = pygame.font.SysFont("Arial", 48, bold=True)
        title_surf = title_font.render("The Voronoi Virus", True, (240,240,80))
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 3))
        self.screen.blit(title_surf, title_rect)
        # Do not flip here; caller (main loop) will flip after all UI draws so
        # ordering between renderer and menu widgets is deterministic.

    def draw_how_to_play(self) -> None:
        """Draw shared background for how-to-play screen; MenuScreens draws text and buttons."""
        self.screen.fill(BACKGROUND_COLOR)
        # Caller will flip after menu draws

    def draw_game_over(self, player_pct: float, ai_pct: float, high_score: float) -> None:
        """Draw shared background and summary; MenuScreens will add buttons."""
        self.screen.fill(BACKGROUND_COLOR)
        # Draw some placeholders; MenuScreens will draw the detailed text
        # Caller will flip after menu draws
