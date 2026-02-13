"""Menu screens and button wiring.

This module creates and draws menus and exposes an event handler that should
be called from the main event loop. Callbacks are provided by the caller
(typically `main.py`) and must perform state transitions via GameManager.
"""
from typing import Callable, List, Optional, Tuple
import pygame

from ..ui.button import Button
from ..config import WIDTH, HEIGHT, BACKGROUND_COLOR
from ..core.state_machine import GameState


class MenuScreens:
    def __init__(self, font: pygame.font.Font, callbacks: dict) -> None:
        """Create buttons for each menu.

        callbacks should contain keys: on_play, on_how, on_exit, on_back,
        on_play_again, on_main_menu
        """
        self.font = font
        self.callbacks = callbacks

        # Buttons will be created lazily to use centered positions
        self.main_buttons: List[Button] = []
        self.how_buttons: List[Button] = []
        self.gameover_buttons: List[Button] = []

        self._create_main_menu_buttons()
        self._create_how_to_play_buttons()
        self._create_gameover_buttons()

    def _centered_rect(self, w: int, h: int, y_offset: int) -> pygame.Rect:
        return pygame.Rect((WIDTH // 2 - w // 2, y_offset, w, h))

    def _create_main_menu_buttons(self) -> None:
        bw, bh = 220, 48
        spacing = 14
        start_y = HEIGHT // 2 - (bh * 3 + spacing * 2) // 2

        play_rect = self._centered_rect(bw, bh, start_y)
        how_rect = self._centered_rect(bw, bh, start_y + (bh + spacing))
        exit_rect = self._centered_rect(bw, bh, start_y + 2 * (bh + spacing))

        self.main_buttons = [
            Button(play_rect, "Play", self.callbacks.get("on_play", lambda: None), self.font),
            Button(how_rect, "How to Play", self.callbacks.get("on_how", lambda: None), self.font),
            Button(exit_rect, "Exit", self.callbacks.get("on_exit", lambda: None), self.font),
        ]

    def _create_how_to_play_buttons(self) -> None:
        bw, bh = 160, 40
        y = HEIGHT - bh - 20
        back_rect = self._centered_rect(bw, bh, y)
        self.how_buttons = [
            Button(back_rect, "Back", self.callbacks.get("on_back", lambda: None), self.font, base_color=(120,120,120), hover_color=(160,160,160)),
        ]

    def _create_gameover_buttons(self) -> None:
        bw, bh = 180, 44
        spacing = 12
        start_y = HEIGHT // 2 + 40
        play_again_rect = self._centered_rect(bw, bh, start_y)
        menu_rect = self._centered_rect(bw, bh, start_y + (bh + spacing))
        exit_rect = self._centered_rect(bw, bh, start_y + 2 * (bh + spacing))

        self.gameover_buttons = [
            Button(play_again_rect, "Play Again", self.callbacks.get("on_play_again", lambda: None), self.font),
            Button(menu_rect, "Main Menu", self.callbacks.get("on_main_menu", lambda: None), self.font, base_color=(120,120,120), hover_color=(160,160,160)),
            Button(exit_rect, "Exit", self.callbacks.get("on_exit", lambda: None), self.font, base_color=(200,80,80), hover_color=(230,110,110)),
        ]

    # Drawing helpers (buttons + textual content)
    def draw_main_menu(self, surface: pygame.Surface) -> None:
        # Background
        surface.fill(BACKGROUND_COLOR)

        # Title
        title_font = pygame.font.SysFont("Arial", 48, bold=True)
        title_surf = title_font.render("The Voronoi Virus", True, (240,240,80))
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 3))
        surface.blit(title_surf, title_rect)

        # Buttons
        for b in self.main_buttons:
            b.draw(surface)

    def draw_how_to_play(self, surface: pygame.Surface) -> None:
        surface.fill(BACKGROUND_COLOR)
        title_font = pygame.font.SysFont("Arial", 36, bold=True)
        title = title_font.render("How to Play", True, (220,220,220))
        surface.blit(title, (40, 40))

        lines = [
            "Click anywhere to place your Seed.",
            "The AI immediately responds with its own Seed.",
            "The board fractures into territories.",
            "After 20 turns each, the largest territory wins.",
            "",
            "Tips:",
            "- Place seeds near borders for maximum gain.",
            "- Control central zones early.",
            "- React to AI expansion patterns.",
            "- Think about area denial, not just expansion.",
        ]

        text_y = 100
        small = pygame.font.SysFont("Arial", 20)
        for ln in lines:
            surf = small.render(ln, True, (220,220,220))
            surface.blit(surf, (48, text_y))
            text_y += 26

        for b in self.how_buttons:
            b.draw(surface)

    def draw_game_over(self, surface: pygame.Surface, player_pct: float, ai_pct: float, high_score: float) -> None:
        surface.fill(BACKGROUND_COLOR)
        title_font = pygame.font.SysFont("Arial", 36, bold=True)
        t = title_font.render("Game Over", True, (230,230,60))
        surface.blit(t, (40, 40))

        big = pygame.font.SysFont("Arial", 28)
        p = big.render(f"Your score: {player_pct:.2f}%", True, (180,220,255))
        a = big.render(f"AI score: {ai_pct:.2f}%", True, (255,180,180))
        hs = big.render(f"High score: {high_score:.2f}%", True, (200,200,120))
        surface.blit(p, (40, 100))
        surface.blit(a, (40, 140))
        surface.blit(hs, (40, 180))

        # Winner text
        if player_pct > ai_pct:
            winner_text = "You Win!"
        elif ai_pct > player_pct:
            winner_text = "AI Wins"
        else:
            winner_text = "Tie"

        winner = title_font.render(winner_text, True, (255,255,255))
        surface.blit(winner, (WIDTH // 2 - 80, HEIGHT // 2 - 20))

        for b in self.gameover_buttons:
            b.draw(surface)

    def handle_event(self, state: GameState, event: pygame.event.Event) -> None:
        """Forward events to the active screen's buttons."""
        if state == GameState.MAIN_MENU:
            for b in self.main_buttons:
                b.handle_event(event)
        elif state == GameState.HOW_TO_PLAY:
            for b in self.how_buttons:
                b.handle_event(event)
        elif state == GameState.GAME_OVER:
            for b in self.gameover_buttons:
                b.handle_event(event)
