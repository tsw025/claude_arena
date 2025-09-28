"""In-memory state management for tournament data."""
import threading
import uuid
from typing import Optional, Dict
from datetime import datetime

from ..models.tournament import Tournament, create_tournament


class StateManager:
    """
    Thread-safe in-memory state manager for tournament data.

    Manages the single tournament instance and provides thread-safe
    operations for concurrent access during battle execution.
    """

    def __init__(self):
        self._tournament: Optional[Tournament] = None
        self._lock = threading.RLock()  # Reentrant lock for nested operations

    def get_tournament(self) -> Tournament:
        """Get the current tournament, creating one if none exists."""
        with self._lock:
            if self._tournament is None:
                self._tournament = self._create_new_tournament()
            return self._tournament

    def reset_tournament(self) -> Tournament:
        """Reset the current tournament with new participants."""
        with self._lock:
            self._tournament = self._create_new_tournament()
            return self._tournament

    def update_tournament(self, tournament: Tournament) -> None:
        """Update the tournament state (thread-safe)."""
        with self._lock:
            self._tournament = tournament

    def _create_new_tournament(self) -> Tournament:
        """Create a new tournament with unique ID."""
        tournament_id = f"tournament_{uuid.uuid4().hex[:8]}"
        return create_tournament(tournament_id, "AI Colleague Championship")


class TournamentService:
    """
    High-level service for tournament operations.

    Provides business logic operations while delegating state management
    to the StateManager for thread safety.
    """

    def __init__(self, state_manager: StateManager):
        self.state_manager = state_manager

    def get_current_tournament(self) -> Tournament:
        """Get the current tournament."""
        return self.state_manager.get_tournament()

    def reset_tournament(self) -> Tournament:
        """Reset tournament with new random participants."""
        return self.state_manager.reset_tournament()

    def get_battle(self, battle_id: str) -> Optional[Tournament]:
        """Find a battle by ID in the current tournament."""
        tournament = self.get_current_tournament()
        battle = tournament.find_battle(battle_id)
        if battle:
            return battle
        return None

    def start_battle(self, battle_id: str) -> Tournament:
        """Start a battle and return updated tournament."""
        tournament = self.get_current_tournament()

        # Start the battle
        battle = tournament.start_battle(battle_id)

        # Update tournament state
        self.state_manager.update_tournament(tournament)

        return battle

    def complete_battle(self, battle_id: str, winner_id: str) -> Tournament:
        """Complete a battle with the specified winner."""
        tournament = self.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            raise ValueError(f"Battle {battle_id} not found")

        # Find the winner colleague
        winner = None
        if battle.colleague_1.id == winner_id:
            winner = battle.colleague_1
        elif battle.colleague_2.id == winner_id:
            winner = battle.colleague_2
        else:
            raise ValueError(f"Winner {winner_id} is not a participant in battle {battle_id}")

        # Complete the battle
        tournament.complete_battle(battle_id, winner)

        # Update tournament state
        self.state_manager.update_tournament(tournament)

        return tournament

    def get_available_battles(self) -> list:
        """Get battles that can be started."""
        tournament = self.get_current_tournament()
        return tournament.get_available_battles()

    def get_battle_status(self, battle_id: str) -> dict:
        """Get battle progress status."""
        tournament = self.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            raise ValueError(f"Battle {battle_id} not found")

        return {
            "battle_id": battle_id,
            "status": battle.status.value,
            "progress": battle.get_progress()
        }

    def is_tournament_complete(self) -> bool:
        """Check if current tournament is complete."""
        tournament = self.get_current_tournament()
        return tournament.status.value == "completed"

    def get_tournament_winner(self) -> Optional[str]:
        """Get tournament winner ID if tournament is complete."""
        tournament = self.get_current_tournament()
        if tournament.winner:
            return tournament.winner.id
        return None


# Global state manager and service instances
state_manager = StateManager()
tournament_service = TournamentService(state_manager)