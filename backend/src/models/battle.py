"""Battle Pydantic model for individual tournament matchups."""
from datetime import datetime
from enum import Enum
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, validator

from .ai_colleague import AIColleague
from .battle_event import BattleEvent


class BattleStatus(str, Enum):
    """Status of a battle."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class BattleRound(str, Enum):
    """Tournament rounds."""
    QUARTERFINALS = "quarterfinals"
    SEMIFINALS = "semifinals"
    FINALS = "finals"


class Battle(BaseModel):
    """
    Individual 1v1 matchup between two AI colleagues.

    Battles progress from pending to in_progress to completed,
    with detailed event logging for replay capabilities.
    """
    id: str = Field(..., description="Unique battle identifier")
    round: BattleRound = Field(..., description="Tournament round")
    position: int = Field(..., ge=0, description="Position within round")

    colleague_1: AIColleague = Field(..., description="First participant")
    colleague_2: AIColleague = Field(..., description="Second participant")

    status: BattleStatus = Field(
        default=BattleStatus.PENDING,
        description="Current battle status"
    )
    winner: Optional[AIColleague] = Field(
        default=None,
        description="Winner (set when completed)"
    )

    battle_log: List[BattleEvent] = Field(
        default_factory=list,
        description="Sequence of battle events for replay"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Battle creation timestamp"
    )
    completed_at: Optional[datetime] = Field(
        default=None,
        description="Battle completion timestamp"
    )

    @validator('colleague_1', 'colleague_2')
    def colleagues_must_exist(cls, v):
        """Validate that colleagues are proper instances."""
        if not isinstance(v, AIColleague):
            raise ValueError('Must be AIColleague instance')
        return v

    @validator('colleague_2')
    def colleagues_must_be_different(cls, v, values):
        """Ensure both colleagues are different."""
        if 'colleague_1' in values and v.id == values['colleague_1'].id:
            raise ValueError('Colleagues must be different')
        return v

    @validator('winner')
    def winner_must_be_participant(cls, v, values):
        """Winner must be one of the battle participants."""
        if v is not None:
            if 'colleague_1' in values and 'colleague_2' in values:
                valid_ids = {values['colleague_1'].id, values['colleague_2'].id}
                if v.id not in valid_ids:
                    raise ValueError('Winner must be one of the participants')
        return v

    def can_start(self) -> bool:
        """Check if battle can be started."""
        return self.status == BattleStatus.PENDING

    def start_battle(self) -> None:
        """Start the battle."""
        if not self.can_start():
            raise ValueError(f"Cannot start battle with status: {self.status}")

        self.status = BattleStatus.IN_PROGRESS

        # Reset both colleagues for battle
        self.colleague_1.reset_for_battle()
        self.colleague_2.reset_for_battle()

        # Clear any previous battle log
        self.battle_log = []

    def complete_battle(self, winner: AIColleague) -> None:
        """Complete the battle with a winner."""
        if self.status != BattleStatus.IN_PROGRESS:
            raise ValueError(f"Cannot complete battle with status: {self.status}")

        if winner.id not in {self.colleague_1.id, self.colleague_2.id}:
            raise ValueError("Winner must be a participant")

        self.status = BattleStatus.COMPLETED
        self.winner = winner
        self.completed_at = datetime.utcnow()

        # Set winner/loser states
        if winner.id == self.colleague_1.id:
            self.colleague_1.set_victorious()
            self.colleague_2.state = self.colleague_2.state.DEFEATED
        else:
            self.colleague_2.set_victorious()
            self.colleague_1.state = self.colleague_1.state.DEFEATED

    def add_event(self, event: BattleEvent) -> None:
        """Add an event to the battle log."""
        if event.battle_id != self.id:
            raise ValueError("Event battle_id must match this battle")

        self.battle_log.append(event)

    def get_opponent(self, colleague_id: str) -> AIColleague:
        """Get the opponent of the given colleague."""
        if colleague_id == self.colleague_1.id:
            return self.colleague_2
        elif colleague_id == self.colleague_2.id:
            return self.colleague_1
        else:
            raise ValueError(f"Colleague {colleague_id} is not a participant")

    def get_progress(self) -> dict:
        """Get battle progress information."""
        return {
            "current_event": len(self.battle_log),
            "total_events": len(self.battle_log) if self.status == BattleStatus.COMPLETED else None,
            "colleague_1_hp": self.colleague_1.current_hp,
            "colleague_2_hp": self.colleague_2.current_hp
        }

    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


def create_battle(
    battle_id: str,
    round_type: BattleRound,
    position: int,
    colleague_1: AIColleague,
    colleague_2: AIColleague
) -> Battle:
    """Create a new battle between two colleagues."""
    return Battle(
        id=battle_id,
        round=round_type,
        position=position,
        colleague_1=colleague_1,
        colleague_2=colleague_2,
        status=BattleStatus.PENDING
    )