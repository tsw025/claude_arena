"""Unit tests for Battle model."""
import pytest
from datetime import datetime
from src.models.ai_colleague import AIColleague, AIColleagueState
from src.models.battle import Battle, BattleStatus, BattleRound, create_battle
from src.models.battle_event import BattleEvent


class TestBattle:
    """Test Battle Pydantic model."""

    @pytest.fixture
    def colleague_1(self):
        """Create first test colleague."""
        return AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

    @pytest.fixture
    def colleague_2(self):
        """Create second test colleague."""
        return AIColleague(
            id="dulaj",
            name="dulaj",
            base_hp=95,
            base_attack=22,
            base_defense=8,
            current_hp=95,
            current_stamina=50
        )

    @pytest.fixture
    def battle(self, colleague_1, colleague_2):
        """Create test battle."""
        return Battle(
            id="battle_q0",
            round=BattleRound.QUARTERFINALS,
            position=0,
            colleague_1=colleague_1,
            colleague_2=colleague_2,
            status=BattleStatus.PENDING
        )

    def test_valid_battle_creation(self, colleague_1, colleague_2):
        """Test creating a valid battle."""
        battle = Battle(
            id="battle_q0",
            round=BattleRound.QUARTERFINALS,
            position=0,
            colleague_1=colleague_1,
            colleague_2=colleague_2
        )

        assert battle.id == "battle_q0"
        assert battle.round == BattleRound.QUARTERFINALS
        assert battle.position == 0
        assert battle.status == BattleStatus.PENDING
        assert battle.winner is None
        assert len(battle.battle_log) == 0

    def test_colleagues_must_be_different(self, colleague_1):
        """Test that battle participants must be different."""
        with pytest.raises(ValueError, match="Colleagues must be different"):
            Battle(
                id="battle_q0",
                round=BattleRound.QUARTERFINALS,
                position=0,
                colleague_1=colleague_1,
                colleague_2=colleague_1  # Same colleague
            )

    def test_winner_must_be_participant(self, colleague_1, colleague_2):
        """Test that winner must be one of the participants."""
        other_colleague = AIColleague(
            id="gayan",
            name="gayan",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        battle = Battle(
            id="battle_q0",
            round=BattleRound.QUARTERFINALS,
            position=0,
            colleague_1=colleague_1,
            colleague_2=colleague_2
        )

        with pytest.raises(ValueError, match="Winner must be one of the participants"):
            battle.winner = other_colleague

    def test_can_start_battle(self, battle):
        """Test battle start conditions."""
        assert battle.can_start()

        battle.status = BattleStatus.IN_PROGRESS
        assert not battle.can_start()

        battle.status = BattleStatus.COMPLETED
        assert not battle.can_start()

    def test_start_battle(self, battle):
        """Test starting a battle."""
        battle.start_battle()

        assert battle.status == BattleStatus.IN_PROGRESS
        assert battle.colleague_1.current_hp == battle.colleague_1.base_hp
        assert battle.colleague_2.current_hp == battle.colleague_2.base_hp
        assert battle.colleague_1.state == AIColleagueState.NORMAL
        assert battle.colleague_2.state == AIColleagueState.NORMAL
        assert len(battle.battle_log) == 0

    def test_cannot_start_non_pending_battle(self, battle):
        """Test that non-pending battles cannot be started."""
        battle.status = BattleStatus.IN_PROGRESS

        with pytest.raises(ValueError, match="Cannot start battle with status"):
            battle.start_battle()

    def test_complete_battle(self, battle, colleague_1):
        """Test completing a battle."""
        battle.status = BattleStatus.IN_PROGRESS

        battle.complete_battle(colleague_1)

        assert battle.status == BattleStatus.COMPLETED
        assert battle.winner == colleague_1
        assert battle.completed_at is not None
        assert colleague_1.state == AIColleagueState.VICTORIOUS
        assert battle.colleague_2.state == AIColleagueState.DEFEATED

    def test_cannot_complete_non_progress_battle(self, battle, colleague_1):
        """Test that non-in-progress battles cannot be completed."""
        with pytest.raises(ValueError, match="Cannot complete battle with status"):
            battle.complete_battle(colleague_1)

    def test_complete_battle_invalid_winner(self, battle):
        """Test completing battle with invalid winner."""
        battle.status = BattleStatus.IN_PROGRESS

        other_colleague = AIColleague(
            id="gayan",
            name="gayan",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        with pytest.raises(ValueError, match="Winner must be a participant"):
            battle.complete_battle(other_colleague)

    def test_add_event(self, battle):
        """Test adding events to battle log."""
        event = BattleEvent(
            id="event_001",
            battle_id="battle_q0",
            sequence=1,
            actor="akalanka",
            action_type="attack",
            target="dulaj",
            value=20,
            result_hp=80,
            result_stamina=40
        )

        battle.add_event(event)

        assert len(battle.battle_log) == 1
        assert battle.battle_log[0] == event

    def test_add_event_wrong_battle_id(self, battle):
        """Test adding event with wrong battle ID."""
        event = BattleEvent(
            id="event_001",
            battle_id="wrong_battle_id",
            sequence=1,
            actor="akalanka",
            action_type="attack",
            target="dulaj",
            value=20,
            result_hp=80,
            result_stamina=40
        )

        with pytest.raises(ValueError, match="Event battle_id must match this battle"):
            battle.add_event(event)

    def test_get_opponent(self, battle):
        """Test getting opponent colleague."""
        opponent = battle.get_opponent("akalanka")
        assert opponent.id == "dulaj"

        opponent = battle.get_opponent("dulaj")
        assert opponent.id == "akalanka"

        with pytest.raises(ValueError, match="is not a participant"):
            battle.get_opponent("invalid_id")

    def test_get_progress(self, battle):
        """Test getting battle progress."""
        progress = battle.get_progress()

        assert "current_event" in progress
        assert "total_events" in progress
        assert "colleague_1_hp" in progress
        assert "colleague_2_hp" in progress

        assert progress["current_event"] == 0
        assert progress["total_events"] is None
        assert progress["colleague_1_hp"] == 100
        assert progress["colleague_2_hp"] == 95

    def test_get_progress_completed_battle(self, battle, colleague_1):
        """Test progress for completed battle."""
        battle.status = BattleStatus.IN_PROGRESS

        # Add some events
        event1 = BattleEvent(
            id="event_001",
            battle_id="battle_q0",
            sequence=1,
            actor="akalanka",
            action_type="attack",
            target="dulaj",
            value=20,
            result_hp=100,
            result_stamina=40
        )
        battle.add_event(event1)

        battle.complete_battle(colleague_1)
        progress = battle.get_progress()

        assert progress["current_event"] == 1
        assert progress["total_events"] == 1


class TestCreateBattle:
    """Test battle creation function."""

    def test_create_battle(self):
        """Test creating a battle using factory function."""
        colleague_1 = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )
        colleague_2 = AIColleague(
            id="dulaj",
            name="dulaj",
            base_hp=95,
            base_attack=22,
            base_defense=8,
            current_hp=95,
            current_stamina=50
        )

        battle = create_battle(
            "battle_q0",
            BattleRound.QUARTERFINALS,
            0,
            colleague_1,
            colleague_2
        )

        assert battle.id == "battle_q0"
        assert battle.round == BattleRound.QUARTERFINALS
        assert battle.position == 0
        assert battle.status == BattleStatus.PENDING