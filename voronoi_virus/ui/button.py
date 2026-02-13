"""Simple reusable Button widget.

Rendering and input handling are intentionally separated: draw() paints the
button; handle_event() processes pygame events and calls a callback on click.
"""
from typing import Callable, Tuple
import pygame


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        callback: Callable[[], None],
        font: pygame.font.Font,
        base_color: Tuple[int, int, int] = (70, 130, 180),
        hover_color: Tuple[int, int, int] = (100, 160, 210),
        text_color: Tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        self.rect = rect
        self.label = label
        self.callback = callback
        self.font = font
        self.base_color = base_color
        self.hover_color = hover_color
        self.text_color = text_color

        self.hovered = False

    def draw(self, surface: pygame.Surface) -> None:
        color = self.hover_color if self.hovered else self.base_color
        pygame.draw.rect(surface, color, self.rect, border_radius=6)

        # Draw label centered
        text_surf = self.font.render(self.label, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Process pygame events and call the callback on click.

        This method keeps logic self-contained so callers only need to forward
        events during the main loop.
        """
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                # Callbacks should be non-blocking and quick
                try:
                    self.callback()
                except Exception:
                    # Ignore exceptions coming from callbacks to avoid breaking main loop
                    pass
