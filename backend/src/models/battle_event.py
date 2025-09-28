"""BattleEvent Pydantic model for battle action logging."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class BattleActionType(str, Enum):
    """Types of actions that can occur during battle."""
    ATTACK = "attack"
    DEFEND = "defend"
    TAKE_DAMAGE = "take_damage"
    STAMINA_CHANGE = "stamina_change"


class BattleEvent(BaseModel):
    """
    Individual action/event during a battle for replay and visualization.

    Events are logged in sequence to allow battle replay and provide
    detailed information for visual effects.
    """
    id: str = Field(..., description="Unique event identifier")
    battle_id: str = Field(..., description="Reference to parent battle")
    sequence: int = Field(..., ge=0, description="Event order within battle")

    actor: str = Field(..., description="ID of colleague performing action")
    action_type: BattleActionType = Field(..., description="Type of action performed")
    target: str = Field(..., description="ID of colleague affected by action")

    value: int = Field(..., ge=0, description="Numeric value (damage, stamina cost, etc.)")
    result_hp: int = Field(..., ge=0, description="Actor's HP after action")
    result_stamina: int = Field(..., ge=0, description="Actor's stamina after action")

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When this event occurred"
    )

    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


def create_attack_event(
    battle_id: str,
    sequence: int,
    attacker_id: str,
    target_id: str,
    damage: int,
    attacker_hp: int,
    attacker_stamina: int
) -> BattleEvent:
    """Create an attack event."""
    return BattleEvent(
        id=f"{battle_id}_event_{sequence}",
        battle_id=battle_id,
        sequence=sequence,
        actor=attacker_id,
        action_type=BattleActionType.ATTACK,
        target=target_id,
        value=damage,
        result_hp=attacker_hp,
        result_stamina=attacker_stamina
    )


def create_damage_event(
    battle_id: str,
    sequence: int,
    victim_id: str,
    attacker_id: str,
    damage: int,
    victim_hp: int,
    victim_stamina: int
) -> BattleEvent:
    """Create a damage received event."""
    return BattleEvent(
        id=f"{battle_id}_event_{sequence}",
        battle_id=battle_id,
        sequence=sequence,
        actor=victim_id,
        action_type=BattleActionType.TAKE_DAMAGE,
        target=victim_id,
        value=damage,
        result_hp=victim_hp,
        result_stamina=victim_stamina
    )


def create_defend_event(
    battle_id: str,
    sequence: int,
    defender_id: str,
    defender_hp: int,
    defender_stamina: int
) -> BattleEvent:
    """Create a defend event."""
    return BattleEvent(
        id=f"{battle_id}_event_{sequence}",
        battle_id=battle_id,
        sequence=sequence,
        actor=defender_id,
        action_type=BattleActionType.DEFEND,
        target=defender_id,
        value=0,  # Defense doesn't have numeric value
        result_hp=defender_hp,
        result_stamina=defender_stamina
    )


def create_stamina_event(
    battle_id: str,
    sequence: int,
    colleague_id: str,
    stamina_change: int,
    colleague_hp: int,
    colleague_stamina: int
) -> BattleEvent:
    """Create a stamina change event."""
    return BattleEvent(
        id=f"{battle_id}_event_{sequence}",
        battle_id=battle_id,
        sequence=sequence,
        actor=colleague_id,
        action_type=BattleActionType.STAMINA_CHANGE,
        target=colleague_id,
        value=abs(stamina_change),
        result_hp=colleague_hp,
        result_stamina=colleague_stamina
    )