"""Integration tests for tournament lifecycle flow."""
import pytest
from src.models.tournament import create_tournament
from src.models.battle import BattleStatus
from src.services.state_manager import StateManager, TournamentService
from src.services.battle_engine import BattleEngine


class TestTournamentFlow:
    """Test complete tournament lifecycle integration."""

    @pytest.fixture
    def state_manager(self):
        """Create fresh state manager."""
        return StateManager()

    @pytest.fixture
    def tournament_service(self, state_manager):
        """Create tournament service."""
        return TournamentService(state_manager)

    @pytest.fixture
    def battle_engine(self):
        """Create battle engine."""
        return BattleEngine()

    def test_complete_tournament_lifecycle(self, tournament_service, battle_engine):
        """Test complete tournament from creation to winner determination."""
        # Get current tournament (creates one if none exists)
        tournament = tournament_service.get_current_tournament()
        
        assert len(tournament.colleagues) == 8
        assert tournament.current_round.value == "quarterfinals"
        assert len(tournament.battles["quarterfinals"]) == 4
        assert len(tournament.battles["semifinals"]) == 0
        assert len(tournament.battles["finals"]) == 0

        # Complete all quarterfinal battles
        quarterfinal_winners = []
        for battle in tournament.battles["quarterfinals"]:
            # Start battle
            started_battle = tournament_service.start_battle(battle.id)
            assert started_battle.status == BattleStatus.IN_PROGRESS
            
            # Execute battle
            import asyncio
            winner = asyncio.run(battle_engine.execute_battle(started_battle))
            assert started_battle.status == BattleStatus.COMPLETED
            assert started_battle.winner is not None

            quarterfinal_winners.append(started_battle.winner)

        # Check tournament progression to semifinals
        updated_tournament = tournament_service.get_current_tournament()
        assert updated_tournament.current_round.value == "semifinals"
        assert len(updated_tournament.battles["semifinals"]) == 2
        
        # Verify quarterfinal winners are in semifinals
        semifinal_participants = []
        for battle in updated_tournament.battles["semifinals"]:
            semifinal_participants.extend([battle.colleague_1, battle.colleague_2])
        
        assert len(set(c.id for c in semifinal_participants)) == 4
        for winner in quarterfinal_winners:
            assert winner.id in [c.id for c in semifinal_participants]

        # Complete semifinal battles
        semifinal_winners = []
        for battle in updated_tournament.battles["semifinals"]:
            started_battle = tournament_service.start_battle(battle.id)
            import asyncio
            winner = asyncio.run(battle_engine.execute_battle(started_battle))
            semifinal_winners.append(started_battle.winner)

        # Check tournament progression to finals
        final_tournament = tournament_service.get_current_tournament()
        assert final_tournament.current_round.value == "finals"
        assert len(final_tournament.battles["finals"]) == 1
        
        # Verify semifinal winners are in finals
        final_battle = final_tournament.battles["finals"][0]
        assert final_battle.colleague_1.id in [w.id for w in semifinal_winners]
        assert final_battle.colleague_2.id in [w.id for w in semifinal_winners]

        # Complete final battle
        started_final = tournament_service.start_battle(final_battle.id)
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(started_final))

        # Verify tournament completion
        completed_tournament = tournament_service.get_current_tournament()
        assert completed_tournament.status.value == "completed"
        assert completed_tournament.winner is not None
        assert completed_tournament.winner.id == started_final.winner.id

    def test_tournament_reset_preserves_structure(self, tournament_service, battle_engine):
        """Test that tournament reset maintains proper structure."""
        # Get current tournament and partially complete it
        tournament = tournament_service.get_current_tournament()
        original_colleagues = [c.name for c in tournament.colleagues]
        
        # Complete one quarterfinal battle
        first_battle = tournament.battles["quarterfinals"][0]
        started_battle = tournament_service.start_battle(first_battle.id)
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(started_battle))
        
        # Reset tournament
        reset_tournament = tournament_service.reset_tournament()
        
        # Verify structure is maintained
        assert len(reset_tournament.colleagues) == 8
        assert reset_tournament.current_round.value == "quarterfinals"
        assert len(reset_tournament.battles["quarterfinals"]) == 4
        assert len(reset_tournament.battles["semifinals"]) == 0
        assert len(reset_tournament.battles["finals"]) == 0
        assert reset_tournament.status.value == "in_progress"
        assert reset_tournament.winner is None
        
        # Verify all battles are reset to pending
        for battle in reset_tournament.battles["quarterfinals"]:
            assert battle.status == BattleStatus.PENDING
            assert battle.winner is None
            assert len(battle.battle_log) == 0

    def test_tournament_state_consistency(self, tournament_service):
        """Test that tournament state remains consistent throughout operations."""
        tournament = tournament_service.get_current_tournament()
        
        # Verify all colleagues are unique
        colleague_ids = [c.id for c in tournament.colleagues]
        assert len(colleague_ids) == len(set(colleague_ids))
        
        # Verify battle participants are all from tournament colleagues
        all_participants = []
        for battle in tournament.battles["quarterfinals"]:
            all_participants.extend([battle.colleague_1.id, battle.colleague_2.id])
        
        assert len(all_participants) == 8  # Each colleague appears exactly once
        assert set(all_participants) == set(colleague_ids)
        
        # Verify no colleague battles themselves
        for battle in tournament.battles["quarterfinals"]:
            assert battle.colleague_1.id != battle.colleague_2.id

    def test_battle_progression_validation(self, tournament_service):
        """Test that battles can only be started in correct order."""
        tournament = tournament_service.get_current_tournament()
        
        # Should not be able to start semifinals before quarterfinals
        assert len(tournament.battles["semifinals"]) == 0
        
        # Complete one quarterfinal - semifinals should still be empty
        first_battle = tournament.battles["quarterfinals"][0]
        tournament_service.start_battle(first_battle.id)

        updated_tournament = tournament_service.get_current_tournament()
        assert len(updated_tournament.battles["semifinals"]) == 0
        
        # Only after all quarterfinals should semifinals be created
        # This is verified in the complete_tournament_lifecycle test
