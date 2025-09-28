"""AIColleague Pydantic model for tournament participants."""
from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field, validator


class AIColleagueState(str, Enum):
    """Visual states for AI colleagues."""
    NORMAL = "normal"
    VICTORIOUS = "victorious"
    DEFEATED = "defeated"


class AIColleague(BaseModel):
    """
    AI colleague participating in tournament battles.

    Each colleague has base stats that determine their combat effectiveness
    and current stats that change during battles.
    """
    id: str = Field(..., description="Unique identifier matching the name")
    name: Literal[
        "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
        "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
    ] = Field(..., description="Colleague name from predefined pool")

    # Base stats (permanent)
    base_hp: int = Field(..., ge=1, description="Base health points")
    base_attack: int = Field(..., ge=0, description="Base attack power")
    base_defense: int = Field(..., ge=0, description="Base defense value")

    # Current stats (change during battles)
    current_hp: int = Field(..., ge=0, description="Current health points")
    current_stamina: int = Field(..., ge=0, description="Current stamina")

    # Visual state
    state: AIColleagueState = Field(
        default=AIColleagueState.NORMAL,
        description="Visual state for UI transitions"
    )

    @validator('id')
    def id_must_match_name(cls, v, values):
        """ID should match the colleague name for simplicity."""
        if 'name' in values and v != values['name']:
            raise ValueError('ID must match colleague name')
        return v

    @validator('current_hp')
    def current_hp_cannot_exceed_base(cls, v, values):
        """Current HP cannot exceed base HP."""
        if 'base_hp' in values and v > values['base_hp']:
            raise ValueError('Current HP cannot exceed base HP')
        return v

    def reset_for_battle(self) -> None:
        """Reset colleague stats for a new battle."""
        self.current_hp = self.base_hp
        self.current_stamina = 50  # Default stamina
        self.state = AIColleagueState.NORMAL

    def take_damage(self, damage: int) -> int:
        """
        Apply damage to colleague, considering defense.
        Returns actual damage taken.
        """
        actual_damage = max(1, damage - self.base_defense)  # Minimum 1 damage
        self.current_hp = max(0, self.current_hp - actual_damage)

        if self.current_hp == 0:
            self.state = AIColleagueState.DEFEATED

        return actual_damage

    def set_victorious(self) -> None:
        """Mark colleague as victorious."""
        self.state = AIColleagueState.VICTORIOUS

    def is_defeated(self) -> bool:
        """Check if colleague is defeated."""
        return self.current_hp <= 0

    def can_attack(self) -> bool:
        """Check if colleague can perform attack (has stamina)."""
        return self.current_stamina >= 10  # Attack costs 10 stamina

    def perform_attack(self) -> int:
        """
        Perform attack, consuming stamina.
        Returns attack damage value.
        """
        if not self.can_attack():
            return 0

        self.current_stamina -= 10
        return self.base_attack

    def defend(self) -> None:
        """Perform defense action (free action, no stamina cost)."""
        # Defense is passive via base_defense in take_damage()
        pass

    def restore_stamina(self, amount: int = 5) -> None:
        """Restore stamina (natural recovery)."""
        self.current_stamina = min(50, self.current_stamina + amount)  # Max 50 stamina


# Predefined pool of colleague names
COLLEAGUE_NAMES = [
    "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
    "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
]


def create_random_colleague(name: str) -> AIColleague:
    """Create a colleague with randomized base stats."""
    import random

    if name not in COLLEAGUE_NAMES:
        raise ValueError(f"Invalid colleague name: {name}")

    return AIColleague(
        id=name,
        name=name,
        base_hp=random.randint(90, 110),      # Base 100 ± 10
        base_attack=random.randint(18, 25),   # Base 20 ± 5
        base_defense=random.randint(5, 15),   # Base 10 ± 5
        current_hp=0,  # Will be set during reset_for_battle()
        current_stamina=50,
        state=AIColleagueState.NORMAL
    )