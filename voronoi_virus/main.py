"""Entry point for the Voronoi Virus prototype.

This script wires systems together and runs a manual game loop:
process_input() -> update_state() -> render()
"""
from typing import Tuple
import sys
import pygame

from voronoi_virus.config import WIDTH, HEIGHT

from voronoi_virus.core.game_manager import GameManager
from voronoi_virus.core.state_machine import GameState
from voronoi_virus.rendering.renderer import Renderer
from voronoi_virus.ui.menu_screens import MenuScreens
from voronoi_virus.systems.voronoi import VoronoiSystem
from voronoi_virus.systems.ai_controller import AIController
from voronoi_virus.systems.scoring import ScoringSystem


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("The Voronoi Virus - Prototype")

    # Systems
    voronoi = VoronoiSystem(WIDTH, HEIGHT)
    ai = AIController(WIDTH, HEIGHT)
    scoring = ScoringSystem()

    # Manager & renderer
    manager = GameManager(voronoi=voronoi, ai=ai, scoring=scoring)
    renderer = Renderer(screen)

    # Menu screens with callbacks. Callbacks must not block; they should
    # only request state transitions via the GameManager.
    def on_play():
        manager.start_new_game()

    def on_how():
        manager.go_to_how_to_play()

    def on_exit():
        # Post a quit event to be handled by main loop to shut down cleanly
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def on_back():
        manager.go_to_main_menu()

    def on_play_again():
        manager.start_new_game()

    def on_main_menu():
        manager.go_to_main_menu()

    callbacks = {
        "on_play": on_play,
        "on_how": on_how,
        "on_exit": on_exit,
        "on_back": on_back,
        "on_play_again": on_play_again,
        "on_main_menu": on_main_menu,
    }

    menu = MenuScreens(renderer.font, callbacks)

    clock = pygame.time.Clock()
    running = True

    # Initial precompute and UI state
    voronoi.recompute([])
    scoring.update_from_owner_buffer(voronoi.owner_buffer)
    manager.go_to_main_menu()

    while running:
        # Process input
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            else:
                # Route events to menus when not playing
                if manager.state in (GameState.MAIN_MENU, GameState.HOW_TO_PLAY, GameState.GAME_OVER):
                    menu.handle_event(manager.state, ev)
                elif manager.state == GameState.PLAYING:
                    # In-game clicks place seeds; other events ignored here
                    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        mx, my = ev.pos
                        if manager.can_place():
                            manager.player_place_seed(mx, my)

        # Rendering: dispatch by state to keep UI separate from game pixels
        if manager.state == GameState.MAIN_MENU:
            renderer.draw_main_menu()
            menu.draw_main_menu(screen)
            pygame.display.flip()
        elif manager.state == GameState.HOW_TO_PLAY:
            renderer.draw_how_to_play()
            menu.draw_how_to_play(screen)
            pygame.display.flip()
        elif manager.state == GameState.PLAYING:
            renderer.draw_game(voronoi.owner_buffer, manager.seeds, scoring.get_scores(), manager.turns)
        elif manager.state == GameState.GAME_OVER:
            # Ensure scores up-to-date
            scoring.update_from_owner_buffer(voronoi.owner_buffer)
            player_pct, ai_pct = manager.get_percentages()
            renderer.draw_game_over(player_pct, ai_pct, manager.high_score)
            menu.draw_game_over(screen, player_pct, ai_pct, manager.high_score)
            pygame.display.flip()

        clock.tick(60)

    # On exit print winner
    winner_id, winner_score = manager.get_winner()
    if winner_id != 0:
        print(f"Winner: Player {winner_id} with {winner_score} px")
    else:
        print("No winner or tie.")

    pygame.quit()


if __name__ == "__main__":
    main()
