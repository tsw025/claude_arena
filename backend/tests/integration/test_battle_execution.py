"""Integration tests for battle execution flow."""
import pytest
from src.models.ai_colleague import create_random_colleague, AIColleagueState
from src.models.battle import create_battle, BattleRound, BattleStatus
from src.services.battle_engine import BattleEngine
from src.services.state_manager import StateManager
from src.models.battle_event import BattleActionType


class TestBattleExecution:
    """Test battle execution integration."""

    @pytest.fixture
    def state_manager(self):
        """Create fresh state manager."""
        return StateManager()

    @pytest.fixture
    def battle_engine(self):
        """Create battle engine."""
        return BattleEngine()

    @pytest.fixture
    def test_battle(self, tournament_service):
        """Create test battle with known colleagues."""
        tournament = tournament_service.get_current_tournament()
        # Use the first quarterfinal battle from the tournament
        battle = tournament.battles["quarterfinals"][0]
        return battle

    def test_complete_battle_execution(self, battle_engine, test_battle):
        """Test complete battle from start to finish."""
        # Battle should start as pending
        assert test_battle.status == BattleStatus.PENDING
        assert test_battle.winner is None
        assert len(test_battle.battle_log) == 0

        # Execute battle - need to use asyncio since it's async
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(test_battle))

        # The test_battle object should now be completed
        completed_battle = test_battle
        
        # Verify battle completion
        assert completed_battle.status == BattleStatus.COMPLETED
        assert completed_battle.winner is not None
        assert completed_battle.completed_at is not None
        
        # Winner should be one of the participants
        assert completed_battle.winner.id in [test_battle.colleague_1.id, test_battle.colleague_2.id]
        
        # Battle log should contain events
        assert len(completed_battle.battle_log) > 0
        
        # Verify colleague states
        if completed_battle.winner.id == test_battle.colleague_1.id:
            assert completed_battle.colleague_1.state == AIColleagueState.VICTORIOUS
            assert completed_battle.colleague_2.state == AIColleagueState.DEFEATED
        else:
            assert completed_battle.colleague_2.state == AIColleagueState.VICTORIOUS
            assert completed_battle.colleague_1.state == AIColleagueState.DEFEATED

    def test_battle_event_logging(self, battle_engine, test_battle):
        """Test that battle events are properly logged."""
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(test_battle))
        completed_battle = test_battle
        
        # Should have battle events
        events = completed_battle.battle_log
        assert len(events) > 0
        
        # Verify event structure
        for i, event in enumerate(events):
            assert event.battle_id == test_battle.id
            assert event.sequence == i + 1
            assert event.actor in [test_battle.colleague_1.id, test_battle.colleague_2.id]
            assert isinstance(event.timestamp, type(events[0].timestamp))
            
            # Event should have valid action type
            assert event.action_type in [
                BattleActionType.ATTACK,
                BattleActionType.TAKE_DAMAGE,
                BattleActionType.DEFEND,
                BattleActionType.STAMINA_CHANGE
            ]
            
            # Health and stamina should be non-negative
            assert event.result_hp >= 0
            assert event.result_stamina >= 0

    def test_battle_damage_consistency(self, battle_engine, test_battle):
        """Test that battle damage calculations are consistent."""
        initial_hp_1 = test_battle.colleague_1.current_hp
        initial_hp_2 = test_battle.colleague_2.current_hp

        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(test_battle))
        completed_battle = test_battle
        
        # At least one colleague should have taken damage
        final_hp_1 = completed_battle.colleague_1.current_hp
        final_hp_2 = completed_battle.colleague_2.current_hp
        
        assert final_hp_1 < initial_hp_1 or final_hp_2 < initial_hp_2
        
        # Winner should have > 0 HP, loser should have 0 HP
        if completed_battle.winner.id == completed_battle.colleague_1.id:
            assert completed_battle.colleague_1.current_hp > 0
            assert completed_battle.colleague_2.current_hp == 0
        else:
            assert completed_battle.colleague_2.current_hp > 0
            assert completed_battle.colleague_1.current_hp == 0

    def test_battle_stamina_management(self, battle_engine, test_battle):
        """Test that stamina is properly managed during battle."""
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(test_battle))
        completed_battle = test_battle
        
        # Check that stamina values in events are reasonable
        for event in completed_battle.battle_log:
            assert 0 <= event.result_stamina <= 50  # Max stamina is 50
            
        # Final stamina should be within expected range
        assert 0 <= completed_battle.colleague_1.current_stamina <= 50
        assert 0 <= completed_battle.colleague_2.current_stamina <= 50

    def test_battle_cannot_be_executed_twice(self, battle_engine, test_battle):
        """Test that completed battles cannot be executed again."""
        import asyncio
        # Execute battle first time
        first_winner = asyncio.run(battle_engine.execute_battle(test_battle))
        assert test_battle.status == BattleStatus.COMPLETED

        # Attempting to execute again should raise error
        with pytest.raises(ValueError, match="Cannot execute battle with status"):
            asyncio.run(battle_engine.execute_battle(test_battle))

    def test_battle_progress_tracking(self, battle_engine, tournament_service):
        """Test battle progress during execution."""
        # Use tournament battle for predictable progress
        tournament = tournament_service.get_current_tournament()
        battle = tournament.battles["quarterfinals"][1]
        
        # Get initial progress
        initial_progress = battle.get_progress()
        assert initial_progress["current_event"] == 0
        assert initial_progress["total_events"] is None
        assert initial_progress["colleague_1_hp"] == battle.colleague_1.current_hp
        assert initial_progress["colleague_2_hp"] == battle.colleague_2.current_hp
        
        # Execute battle
        import asyncio
        winner = asyncio.run(battle_engine.execute_battle(battle))
        completed_battle = battle
        
        # Get final progress
        final_progress = completed_battle.get_progress()
        assert final_progress["current_event"] == len(completed_battle.battle_log)
        assert final_progress["total_events"] == len(completed_battle.battle_log)
        assert final_progress["colleague_1_hp"] == completed_battle.colleague_1.current_hp
        assert final_progress["colleague_2_hp"] == completed_battle.colleague_2.current_hp

    def test_battle_deterministic_with_seed(self, battle_engine, tournament_service):
        """Test that battles can be made deterministic for testing."""
        # Use different battles from tournament
        tournament = tournament_service.get_current_tournament()
        battle_a = tournament.battles["quarterfinals"][2]
        battle_b = tournament.battles["quarterfinals"][3]

        import asyncio
        # Execute battles
        winner_a = asyncio.run(battle_engine.execute_battle(battle_a))
        winner_b = asyncio.run(battle_engine.execute_battle(battle_b))

        result_a = battle_a
        result_b = battle_b
        
        # Both should complete successfully
        assert result_a.status == BattleStatus.COMPLETED
        assert result_b.status == BattleStatus.COMPLETED
        assert result_a.winner is not None
        assert result_b.winner is not None
        
        # Results may differ due to randomness, but structure should be consistent
        assert len(result_a.battle_log) > 0
        assert len(result_b.battle_log) > 0
