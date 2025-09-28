"""Unit tests for Tournament model."""
import pytest
from src.models.tournament import Tournament, TournamentStatus, create_tournament
from src.models.ai_colleague import AIColleague, create_random_colleague
from src.models.battle import BattleRound


class TestTournament:
    """Test Tournament Pydantic model."""

    def test_create_tournament(self):
        """Test creating a tournament."""
        tournament = create_tournament("test_tournament", "Test Tournament")

        assert tournament.id == "test_tournament"
        assert tournament.name == "Test Tournament"
        assert len(tournament.colleagues) == 8
        assert tournament.status == TournamentStatus.IN_PROGRESS
        assert tournament.current_round == BattleRound.QUARTERFINALS
        assert len(tournament.battles["quarterfinals"]) == 4
        assert len(tournament.battles["semifinals"]) == 0
        assert len(tournament.battles["finals"]) == 0

    def test_tournament_colleague_validation(self):
        """Test tournament colleague count validation."""
        colleagues = [create_random_colleague("akalanka")]

        with pytest.raises(ValueError, match="Tournament must have exactly 8 colleagues"):
            Tournament(
                id="test",
                name="Test",
                colleagues=colleagues
            )

    def test_get_available_battles(self):
        """Test getting available battles."""
        tournament = create_tournament("test_tournament", "Test Tournament")
        available = tournament.get_available_battles()

        assert len(available) == 4
        for battle in available:
            assert battle.can_start()

    def test_find_battle(self):
        """Test finding battle by ID."""
        tournament = create_tournament("test_tournament", "Test Tournament")
        battle_id = tournament.battles["quarterfinals"][0].id

        found_battle = tournament.find_battle(battle_id)
        assert found_battle is not None
        assert found_battle.id == battle_id

        # Test non-existent battle
        not_found = tournament.find_battle("nonexistent")
        assert not_found is None

    def test_reset_tournament(self):
        """Test resetting tournament."""
        tournament = create_tournament("test_tournament", "Test Tournament")
        original_colleagues = [c.name for c in tournament.colleagues]

        tournament.reset()

        # Should have new colleagues (possibly different selection)
        new_colleagues = [c.name for c in tournament.colleagues]
        assert len(new_colleagues) == 8

        # All colleagues should be in normal state
        for colleague in tournament.colleagues:
            assert colleague.state.value == "normal"
            assert colleague.current_hp == colleague.base_hp

        # Battles should be reset
        assert len(tournament.battles["quarterfinals"]) == 4
        assert len(tournament.battles["semifinals"]) == 0
        assert len(tournament.battles["finals"]) == 0

        # Tournament should be in progress
        assert tournament.status == TournamentStatus.IN_PROGRESS
        assert tournament.current_round == BattleRound.QUARTERFINALS
        assert tournament.winner is None


class TestTournamentProgression:
    """Test tournament progression logic."""

    def test_start_battle(self):
        """Test starting a battle."""
        tournament = create_tournament("test_tournament", "Test Tournament")
        battle_id = tournament.battles["quarterfinals"][0].id

        battle = tournament.start_battle(battle_id)

        assert battle.status.value == "in_progress"

    def test_start_invalid_battle(self):
        """Test starting non-existent battle."""
        tournament = create_tournament("test_tournament", "Test Tournament")

        with pytest.raises(ValueError, match="Battle nonexistent not found"):
            tournament.start_battle("nonexistent")

    def test_battle_cannot_be_started_twice(self):
        """Test that battle cannot be started twice."""
        tournament = create_tournament("test_tournament", "Test Tournament")
        battle_id = tournament.battles["quarterfinals"][0].id

        # Start battle first time
        tournament.start_battle(battle_id)

        # Try to start again
        with pytest.raises(ValueError, match="cannot be started"):
            tournament.start_battle(battle_id)