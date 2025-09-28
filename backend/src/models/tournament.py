"""Tournament Pydantic model for managing 8-player single elimination bracket."""
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, validator
import random

from .ai_colleague import AIColleague, create_random_colleague, COLLEAGUE_NAMES
from .battle import Battle, BattleRound, BattleStatus, create_battle


class TournamentStatus(str, Enum):
    """Tournament status."""
    SETUP = "setup"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class Tournament(BaseModel):
    """
    8-player single elimination tournament bracket.

    Manages the full tournament lifecycle from setup through completion,
    including battle progression and winner determination.
    """
    id: str = Field(..., description="Unique tournament identifier")
    name: str = Field(..., description="Tournament display name")
    status: TournamentStatus = Field(
        default=TournamentStatus.SETUP,
        description="Current tournament status"
    )
    current_round: BattleRound = Field(
        default=BattleRound.QUARTERFINALS,
        description="Currently active round"
    )

    colleagues: List[AIColleague] = Field(..., description="8 tournament participants")
    battles: Dict[str, List[Battle]] = Field(
        default_factory=dict,
        description="Battles organized by round"
    )

    winner: Optional[AIColleague] = Field(
        default=None,
        description="Tournament champion (when completed)"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Tournament creation timestamp"
    )
    completed_at: Optional[datetime] = Field(
        default=None,
        description="Tournament completion timestamp"
    )

    @validator('colleagues')
    def must_have_eight_colleagues(cls, v):
        """Tournament must have exactly 8 colleagues."""
        # Allow empty list during initialization (will be set by reset())
        if len(v) == 0:
            return v

        if len(v) != 8:
            raise ValueError('Tournament must have exactly 8 colleagues')

        # Ensure all names are unique
        names = [c.name for c in v]
        if len(set(names)) != 8:
            raise ValueError('All colleague names must be unique')

        return v

    @validator('battles')
    def validate_battles_structure(cls, v, values):
        """Validate battles dictionary structure."""
        if not v:
            return v

        required_rounds = ["quarterfinals", "semifinals", "finals"]
        for round_name in required_rounds:
            if round_name in v:
                battles_list = v[round_name]
                expected_count = {"quarterfinals": 4, "semifinals": 2, "finals": 1}[round_name]
                if len(battles_list) != expected_count:
                    raise ValueError(f"{round_name} must have {expected_count} battles")

        return v

    def get_available_battles(self) -> List[Battle]:
        """Get battles that can be started."""
        if self.status != TournamentStatus.IN_PROGRESS:
            return []

        current_battles = self.battles.get(self.current_round.value, [])
        return [battle for battle in current_battles if battle.can_start()]

    def start_battle(self, battle_id: str) -> Battle:
        """Start a specific battle."""
        battle = self.find_battle(battle_id)
        if not battle:
            raise ValueError(f"Battle {battle_id} not found")

        if not battle.can_start():
            raise ValueError(f"Battle {battle_id} cannot be started")

        battle.start_battle()

        # Set tournament to in_progress if not already
        if self.status == TournamentStatus.SETUP:
            self.status = TournamentStatus.IN_PROGRESS

        return battle

    def complete_battle(self, battle_id: str, winner: AIColleague) -> None:
        """Complete a battle and check for round progression."""
        battle = self.find_battle(battle_id)
        if not battle:
            raise ValueError(f"Battle {battle_id} not found")

        battle.complete_battle(winner)

        # Check if round is complete
        current_battles = self.battles[self.current_round.value]
        all_complete = all(b.status == BattleStatus.COMPLETED for b in current_battles)

        if all_complete:
            self._advance_to_next_round()

    def find_battle(self, battle_id: str) -> Optional[Battle]:
        """Find a battle by ID across all rounds."""
        for battles_list in self.battles.values():
            for battle in battles_list:
                if battle.id == battle_id:
                    return battle
        return None

    def _advance_to_next_round(self) -> None:
        """Advance tournament to the next round."""
        if self.current_round == BattleRound.QUARTERFINALS:
            self._create_semifinals()
            self.current_round = BattleRound.SEMIFINALS
        elif self.current_round == BattleRound.SEMIFINALS:
            self._create_finals()
            self.current_round = BattleRound.FINALS
        elif self.current_round == BattleRound.FINALS:
            # Tournament complete
            finals_battle = self.battles["finals"][0]
            if finals_battle.winner:
                self.winner = finals_battle.winner
                self.status = TournamentStatus.COMPLETED
                self.completed_at = datetime.utcnow()

    def _create_semifinals(self) -> None:
        """Create semifinal battles from quarterfinal winners."""
        quarterfinals = self.battles["quarterfinals"]
        winners = [battle.winner for battle in quarterfinals if battle.winner]

        if len(winners) != 4:
            raise ValueError("All quarterfinals must be completed before semifinals")

        semifinals = [
            create_battle(
                f"battle_s{i}",
                BattleRound.SEMIFINALS,
                i,
                winners[i * 2],
                winners[i * 2 + 1]
            )
            for i in range(2)
        ]

        self.battles["semifinals"] = semifinals

    def _create_finals(self) -> None:
        """Create finals battle from semifinal winners."""
        semifinals = self.battles["semifinals"]
        winners = [battle.winner for battle in semifinals if battle.winner]

        if len(winners) != 2:
            raise ValueError("All semifinals must be completed before finals")

        finals_battle = create_battle(
            "battle_f0",
            BattleRound.FINALS,
            0,
            winners[0],
            winners[1]
        )

        self.battles["finals"] = [finals_battle]

    def reset(self) -> None:
        """Reset tournament with new random colleague selection."""
        # Select 8 random colleagues
        selected_names = random.sample(COLLEAGUE_NAMES, 8)
        self.colleagues = [create_random_colleague(name) for name in selected_names]

        # Reset all colleagues to normal state
        for colleague in self.colleagues:
            colleague.reset_for_battle()

        # Create quarterfinals
        quarterfinals = []
        for i in range(4):
            battle = create_battle(
                f"battle_q{i}",
                BattleRound.QUARTERFINALS,
                i,
                self.colleagues[i * 2],
                self.colleagues[i * 2 + 1]
            )
            quarterfinals.append(battle)

        # Initialize battles structure with empty semifinals/finals
        self.battles = {
            "quarterfinals": quarterfinals,
            "semifinals": [],
            "finals": []
        }

        # Reset tournament state
        self.status = TournamentStatus.IN_PROGRESS
        self.current_round = BattleRound.QUARTERFINALS
        self.winner = None
        self.completed_at = None

    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


def create_tournament(tournament_id: str, name: str) -> Tournament:
    """Create a new tournament with random colleague selection."""
    tournament = Tournament(
        id=tournament_id,
        name=name,
        colleagues=[],  # Will be set by reset()
        battles={}
    )

    # Initialize with random colleagues and bracket
    tournament.reset()

    return tournament