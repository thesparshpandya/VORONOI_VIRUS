from typing import List, Dict, Tuple
import random
import os

from ..entities.seed import Seed
from ..config import MAX_TURNS_PER_PLAYER, PLAYER_COLORS
from ..core.state_machine import GameState
from ..systems.voronoi import VoronoiSystem
from ..systems.ai_controller import AIController
from ..systems.scoring import ScoringSystem
from ..utils.save_manager import load_high_score, save_high_score


class GameManager:
    """Orchestrates turn logic, seed list and win condition.

    This class keeps logic separate from rendering and AI internals.
    It is intentionally small and testable.
    """

    def __init__(
        self,
        voronoi: VoronoiSystem,
        ai: AIController,
        scoring: ScoringSystem,
    ) -> None:
        self.voronoi = voronoi
        self.ai = ai
        self.scoring = scoring

        self.seeds: List[Seed] = []
        # turn counts per player id
        self.turns: Dict[int, int] = {1: 0, 2: 0}
        # Start at main menu by default; main program can change this
        self.state: GameState = GameState.MAIN_MENU
        # Keep track of last high score loaded at startup
        self.high_score: float = load_high_score()

    def can_place(self) -> bool:
        """Return True if human player can still place seeds."""
        return (
            self.state == GameState.PLAYING
            and self.turns[1] < MAX_TURNS_PER_PLAYER
            and self.state != GameState.GAME_OVER
        )

    def player_place_seed(self, x: int, y: int) -> bool:
        """Handle human placement; returns True if placement took place.

        After placing the human seed we trigger a recompute and then run
        the AI immediate counter-placement (as per GDD).
        """
        if not self.can_place():
            return False

        seed = Seed(x=int(x), y=int(y), owner_id=1, color=PLAYER_COLORS[1])
        self.seeds.append(seed)
        self.turns[1] += 1

        # Recompute voronoi with new seed
        self.voronoi.recompute(self.seeds)

        # AI places immediately
        ai_seed = self.ai.choose_and_place(self.seeds, self.voronoi)
        if ai_seed is not None:
            self.seeds.append(ai_seed)
            self.turns[2] += 1
            # Recompute again after AI placement
            self.voronoi.recompute(self.seeds)

        # Update scores
        self.scoring.update_from_owner_buffer(self.voronoi.owner_buffer)

        # Check end condition and transition via end_game
        if self.turns[1] >= MAX_TURNS_PER_PLAYER and self.turns[2] >= MAX_TURNS_PER_PLAYER:
            self.end_game()

        return True

    # --- State transition helpers ---
    def reset_game_state(self) -> None:
        """Reset seeds, turns, buffers and scores for a fresh game."""
        self.seeds = []
        self.turns = {1: 0, 2: 0}
        # reset voronoi buffers
        self.voronoi.owner_buffer.fill(0)
        self.voronoi.distance_buffer.fill(self.voronoi.distance_buffer.max())
        # reset scoring
        self.scoring.scores = {}

    def start_new_game(self) -> None:
        """Start a fresh game (used by Play and Play Again)."""
        self.reset_game_state()
        # recompute blank voronoi and reset score
        self.voronoi.recompute(self.seeds)
        self.scoring.update_from_owner_buffer(self.voronoi.owner_buffer)
        self.state = GameState.PLAYING

    def go_to_main_menu(self) -> None:
        """Transition to main menu state."""
        self.state = GameState.MAIN_MENU

    def go_to_how_to_play(self) -> None:
        """Transition to how-to-play screen."""
        self.state = GameState.HOW_TO_PLAY

    def end_game(self) -> None:
        """Finalize end of game: compute percentages, update high score and set state."""
        # Ensure current score is up-to-date
        self.scoring.update_from_owner_buffer(self.voronoi.owner_buffer)

        total_pixels = int(self.voronoi.width) * int(self.voronoi.height)
        player_pixels = int(self.scoring.get_scores().get(1, 0))
        ai_pixels = int(self.scoring.get_scores().get(2, 0))

        player_pct = (player_pixels / total_pixels) * 100.0 if total_pixels > 0 else 0.0
        ai_pct = (ai_pixels / total_pixels) * 100.0 if total_pixels > 0 else 0.0

        # Update persistent high score if player beats it
        if player_pct > float(self.high_score):
            self.high_score = float(player_pct)
            try:
                save_high_score(self.high_score)
            except Exception:
                # Fail silently to avoid breaking end-game flow
                pass

        self.state = GameState.GAME_OVER

    def get_percentages(self) -> Tuple[float, float]:
        """Return (player_pct, ai_pct) based on current owner buffer."""
        total_pixels = int(self.voronoi.width) * int(self.voronoi.height)
        player_pixels = int(self.scoring.get_scores().get(1, 0))
        ai_pixels = int(self.scoring.get_scores().get(2, 0))
        player_pct = (player_pixels / total_pixels) * 100.0 if total_pixels > 0 else 0.0
        ai_pct = (ai_pixels / total_pixels) * 100.0 if total_pixels > 0 else 0.0
        return player_pct, ai_pct

    def get_winner(self) -> Tuple[int, int]:
        """Return (winner_id, score) or (0, 0) for tie/none.

        Winner chosen by highest pixel area.
        """
        counts = self.scoring.get_scores()
        if not counts:
            return (0, 0)
        # find max
        winner_id = max(counts.keys(), key=lambda k: counts[k])
        return winner_id, counts[winner_id]
