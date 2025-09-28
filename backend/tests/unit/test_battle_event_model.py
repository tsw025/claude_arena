"""Unit tests for BattleEvent model."""
import pytest
from datetime import datetime
from src.models.battle_event import (
    BattleEvent,
    BattleActionType,
    create_attack_event,
    create_damage_event,
    create_defend_event,
    create_stamina_event
)


class TestBattleEvent:
    """Test BattleEvent Pydantic model."""

    def test_valid_battle_event_creation(self):
        """Test creating a valid battle event."""
        event = BattleEvent(
            id="event_001",
            battle_id="battle_q0",
            sequence=1,
            actor="akalanka",
            action_type=BattleActionType.ATTACK,
            target="dulaj",
            value=20,
            result_hp=80,
            result_stamina=40
        )

        assert event.id == "event_001"
        assert event.battle_id == "battle_q0"
        assert event.sequence == 1
        assert event.actor == "akalanka"
        assert event.action_type == BattleActionType.ATTACK
        assert event.target == "dulaj"
        assert event.value == 20
        assert event.result_hp == 80
        assert event.result_stamina == 40
        assert isinstance(event.timestamp, datetime)

    def test_sequence_validation(self):
        """Test sequence number validation."""
        with pytest.raises(ValueError):
            BattleEvent(
                id="event_001",
                battle_id="battle_q0",
                sequence=-1,  # Invalid: negative
                actor="akalanka",
                action_type=BattleActionType.ATTACK,
                target="dulaj",
                value=20,
                result_hp=80,
                result_stamina=40
            )

    def test_value_validation(self):
        """Test value validation (must be non-negative)."""
        with pytest.raises(ValueError):
            BattleEvent(
                id="event_001",
                battle_id="battle_q0",
                sequence=1,
                actor="akalanka",
                action_type=BattleActionType.ATTACK,
                target="dulaj",
                value=-5,  # Invalid: negative
                result_hp=80,
                result_stamina=40
            )

    def test_hp_validation(self):
        """Test HP validation (must be non-negative)."""
        with pytest.raises(ValueError):
            BattleEvent(
                id="event_001",
                battle_id="battle_q0",
                sequence=1,
                actor="akalanka",
                action_type=BattleActionType.ATTACK,
                target="dulaj",
                value=20,
                result_hp=-10,  # Invalid: negative
                result_stamina=40
            )

    def test_stamina_validation(self):
        """Test stamina validation (must be non-negative)."""
        with pytest.raises(ValueError):
            BattleEvent(
                id="event_001",
                battle_id="battle_q0",
                sequence=1,
                actor="akalanka",
                action_type=BattleActionType.ATTACK,
                target="dulaj",
                value=20,
                result_hp=80,
                result_stamina=-5  # Invalid: negative
            )


class TestBattleEventCreators:
    """Test battle event creator functions."""

    def test_create_attack_event(self):
        """Test creating attack event."""
        event = create_attack_event(
            "battle_q0", 1, "akalanka", "dulaj", 20, 100, 40
        )

        assert event.id == "battle_q0_event_1"
        assert event.battle_id == "battle_q0"
        assert event.sequence == 1
        assert event.actor == "akalanka"
        assert event.action_type == BattleActionType.ATTACK
        assert event.target == "dulaj"
        assert event.value == 20
        assert event.result_hp == 100
        assert event.result_stamina == 40

    def test_create_damage_event(self):
        """Test creating damage event."""
        event = create_damage_event(
            "battle_q0", 2, "dulaj", "akalanka", 15, 75, 50
        )

        assert event.id == "battle_q0_event_2"
        assert event.battle_id == "battle_q0"
        assert event.sequence == 2
        assert event.actor == "dulaj"
        assert event.action_type == BattleActionType.TAKE_DAMAGE
        assert event.target == "dulaj"  # Target is self for damage events
        assert event.value == 15
        assert event.result_hp == 75
        assert event.result_stamina == 50

    def test_create_defend_event(self):
        """Test creating defend event."""
        event = create_defend_event(
            "battle_q0", 3, "akalanka", 90, 45
        )

        assert event.id == "battle_q0_event_3"
        assert event.battle_id == "battle_q0"
        assert event.sequence == 3
        assert event.actor == "akalanka"
        assert event.action_type == BattleActionType.DEFEND
        assert event.target == "akalanka"
        assert event.value == 0  # Defense has no numeric value
        assert event.result_hp == 90
        assert event.result_stamina == 45

    def test_create_stamina_event(self):
        """Test creating stamina change event."""
        event = create_stamina_event(
            "battle_q0", 4, "dulaj", 5, 85, 35
        )

        assert event.id == "battle_q0_event_4"
        assert event.battle_id == "battle_q0"
        assert event.sequence == 4
        assert event.actor == "dulaj"
        assert event.action_type == BattleActionType.STAMINA_CHANGE
        assert event.target == "dulaj"
        assert event.value == 5  # Absolute value of stamina change
        assert event.result_hp == 85
        assert event.result_stamina == 35