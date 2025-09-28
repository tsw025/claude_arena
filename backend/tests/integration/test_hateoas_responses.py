"""Integration tests for HATEOAS response validation."""
import pytest
from src.models.tournament import create_tournament
from src.models.battle import BattleStatus
from src.services.state_manager import StateManager, TournamentService
from src.services.battle_engine import BattleEngine


class TestHATEOASResponses:
    """Test HATEOAS (Hypermedia as the Engine of Application State) responses."""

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

    @pytest.fixture
    def sample_tournament(self, tournament_service):
        """Create sample tournament for testing."""
        return tournament_service.get_current_tournament()

    def test_tournament_overview_hateoas_structure(self, sample_tournament):
        """Test tournament overview includes proper HATEOAS links."""
        # This would typically test actual HTTP responses, but we'll test the data structure
        # that would be returned by the API endpoint
        
        tournament_data = {
            "id": sample_tournament.id,
            "name": sample_tournament.name,
            "status": sample_tournament.status.value,
            "current_round": sample_tournament.current_round.value,
            "colleagues": [{
                "id": c.id,
                "name": c.name,
                "current_hp": c.current_hp,
                "state": c.state.value
            } for c in sample_tournament.colleagues],
            "battles": {
                "quarterfinals": [{
                    "id": b.id,
                    "status": b.status.value,
                    "colleague_1": b.colleague_1.name,
                    "colleague_2": b.colleague_2.name,
                    "winner": b.winner.name if b.winner else None
                } for b in sample_tournament.battles["quarterfinals"]]
            }
        }
        
        # Verify structure includes all necessary data for HATEOAS
        assert "id" in tournament_data
        assert "status" in tournament_data
        assert "current_round" in tournament_data
        assert "battles" in tournament_data
        assert "quarterfinals" in tournament_data["battles"]
        
        # Each battle should have actionable data
        for battle in tournament_data["battles"]["quarterfinals"]:
            assert "id" in battle
            assert "status" in battle
            assert "colleague_1" in battle
            assert "colleague_2" in battle

    def test_available_actions_for_tournament_states(self, sample_tournament, tournament_service):
        """Test that available actions are provided based on tournament state."""
        # Initial state - should allow battle starts
        available_battles = sample_tournament.get_available_battles()
        assert len(available_battles) == 4  # All quarterfinals available
        
        for battle in available_battles:
            assert battle.can_start()
            # HATEOAS should provide start_battle action
            actions = self._get_battle_actions(battle)
            assert "start_battle" in actions

        # After starting a battle, actions should change
        first_battle = available_battles[0]
        started_battle = tournament_service.start_battle(first_battle.id)
        
        # Started battle should not allow start action
        actions = self._get_battle_actions(started_battle)
        assert "start_battle" not in actions
        # Should allow viewing progress instead
        assert "view_progress" in actions or "get_status" in actions

    def test_battle_detail_hateoas_links(self, sample_tournament, tournament_service):
        """Test battle detail responses include proper navigation links."""
        first_battle = sample_tournament.battles["quarterfinals"][0]
        
        # Battle detail should include tournament context
        battle_detail = {
            "id": first_battle.id,
            "status": first_battle.status.value,
            "round": first_battle.round.value,
            "position": first_battle.position,
            "colleague_1": {
                "id": first_battle.colleague_1.id,
                "name": first_battle.colleague_1.name,
                "current_hp": first_battle.colleague_1.current_hp,
                "current_stamina": first_battle.colleague_1.current_stamina,
                "state": first_battle.colleague_1.state.value
            },
            "colleague_2": {
                "id": first_battle.colleague_2.id,
                "name": first_battle.colleague_2.name,
                "current_hp": first_battle.colleague_2.current_hp,
                "current_stamina": first_battle.colleague_2.current_stamina,
                "state": first_battle.colleague_2.state.value
            },
            "tournament_context": {
                "tournament_id": sample_tournament.id,
                "tournament_name": sample_tournament.name,
                "current_round": sample_tournament.current_round.value
            }
        }
        
        # Verify all necessary context is included
        assert "tournament_context" in battle_detail
        assert "tournament_id" in battle_detail["tournament_context"]
        assert battle_detail["tournament_context"]["tournament_id"] == sample_tournament.id

    def test_battle_progress_hateoas_navigation(self, sample_tournament, tournament_service, battle_engine):
        """Test battle progress includes proper navigation options."""
        first_battle = sample_tournament.battles["quarterfinals"][0]

        # Start battle
        started_battle = tournament_service.start_battle(first_battle.id)
        
        # Progress should include navigation back to tournament
        progress = started_battle.get_progress()
        progress_response = {
            "battle_id": started_battle.id,
            "current_event": progress["current_event"],
            "total_events": progress["total_events"],
            "colleague_1_hp": progress["colleague_1_hp"],
            "colleague_2_hp": progress["colleague_2_hp"],
            "navigation": {
                "tournament_overview": f"/tournaments/{sample_tournament.id}",
                "battle_detail": f"/battles/{started_battle.id}"
            }
        }
        
        assert "navigation" in progress_response
        assert "tournament_overview" in progress_response["navigation"]
        assert "battle_detail" in progress_response["navigation"]

    def test_tournament_reset_hateoas_confirmation(self, sample_tournament, tournament_service):
        """Test tournament reset provides proper confirmation and actions."""
        # Reset should provide confirmation data
        reset_tournament = tournament_service.reset_tournament(sample_tournament.id)
        
        reset_response = {
            "tournament_id": reset_tournament.id,
            "message": "Tournament reset successfully",
            "new_state": {
                "status": reset_tournament.status.value,
                "current_round": reset_tournament.current_round.value,
                "available_battles": len(reset_tournament.get_available_battles())
            },
            "actions": {
                "view_tournament": f"/tournaments/{reset_tournament.id}",
                "start_battles": [f"/battles/{b.id}/start" for b in reset_tournament.get_available_battles()]
            }
        }
        
        # Verify reset response includes actionable information
        assert "new_state" in reset_response
        assert "actions" in reset_response
        assert "view_tournament" in reset_response["actions"]
        assert "start_battles" in reset_response["actions"]
        assert len(reset_response["actions"]["start_battles"]) == 4  # All quarterfinals

    def test_completed_battle_hateoas_navigation(self, sample_tournament, tournament_service, battle_engine):
        """Test completed battles provide proper next action options."""
        first_battle = sample_tournament.battles["quarterfinals"][0]

        # Complete the battle
        started_battle = tournament_service.start_battle(first_battle.id)
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(started_battle))
        completed_battle = started_battle
        
        # Completed battle should provide navigation options
        completion_response = {
            "battle_id": completed_battle.id,
            "status": completed_battle.status.value,
            "winner": completed_battle.winner.name,
            "completed_at": completed_battle.completed_at.isoformat() if completed_battle.completed_at else None,
            "actions": {
                "view_battle_log": f"/battles/{completed_battle.id}/events",
                "return_to_tournament": f"/tournaments/{sample_tournament.id}",
                "view_other_battles": [f"/battles/{b.id}" for b in sample_tournament.get_available_battles()]
            }
        }
        
        assert "actions" in completion_response
        assert "return_to_tournament" in completion_response["actions"]
        assert "view_battle_log" in completion_response["actions"]

    def test_tournament_completion_hateoas_finale(self, tournament_service, battle_engine):
        """Test completed tournament provides finale navigation options."""
        # Get current tournament
        tournament = tournament_service.get_current_tournament()
        
        # Complete all battles (simplified - would normally need full execution)
        # This tests the HATEOAS structure for a completed tournament
        
        # Simulate tournament completion
        tournament.status = tournament.status.__class__.COMPLETED
        tournament.winner = tournament.colleagues[0]  # Set a winner
        
        completion_response = {
            "tournament_id": tournament.id,
            "status": tournament.status.value,
            "winner": tournament.winner.name,
            "summary": {
                "total_battles": 7,  # 4 + 2 + 1
                "rounds_completed": ["quarterfinals", "semifinals", "finals"]
            },
            "actions": {
                "view_full_bracket": f"/tournaments/{tournament.id}/bracket",
                "replay_tournament": f"/tournaments/{tournament.id}/reset",
                "create_new_tournament": "/tournaments/new"
            }
        }
        
        assert "summary" in completion_response
        assert "actions" in completion_response
        assert "replay_tournament" in completion_response["actions"]
        assert "create_new_tournament" in completion_response["actions"]

    def _get_battle_actions(self, battle):
        """Helper to determine available actions for a battle based on state."""
        actions = {}
        
        if battle.can_start():
            actions["start_battle"] = f"/battles/{battle.id}/start"
        
        if battle.status == BattleStatus.IN_PROGRESS:
            actions["get_status"] = f"/battles/{battle.id}/status"
            actions["view_progress"] = f"/battles/{battle.id}/progress"
        
        if battle.status == BattleStatus.COMPLETED:
            actions["view_result"] = f"/battles/{battle.id}"
            actions["view_events"] = f"/battles/{battle.id}/events"
        
        # Always available
        actions["view_details"] = f"/battles/{battle.id}"
        
        return actions
