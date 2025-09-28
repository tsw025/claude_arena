"""Battle engine service for executing automated AI colleague combat."""
import random
import asyncio
from typing import List, Tuple

from ..models.ai_colleague import AIColleague
from ..models.battle import Battle
from ..models.battle_event import (
    BattleEvent,
    create_attack_event,
    create_damage_event,
    create_defend_event,
    create_stamina_event
)


class BattleEngine:
    """
    Automated battle execution engine.

    Handles combat logic, event generation, and battle progression
    until one colleague reaches 0 HP.
    """

    def __init__(self):
        self.random = random.Random()

    async def execute_battle(self, battle: Battle) -> AIColleague:
        """
        Execute a complete battle between two colleagues.

        Returns the winner after battle completion.
        """
        if battle.status.value == "pending":
            battle.start_battle()
        elif battle.status.value != "in_progress":
            raise ValueError(f"Cannot execute battle with status: {battle.status}")

        colleague_1 = battle.colleague_1
        colleague_2 = battle.colleague_2
        event_sequence = 0

        # Battle continues until one colleague is defeated
        while not colleague_1.is_defeated() and not colleague_2.is_defeated():
            # Determine who acts first (random initiative)
            if self.random.choice([True, False]):
                attacker, defender = colleague_1, colleague_2
            else:
                attacker, defender = colleague_2, colleague_1

            # Execute combat round
            events = self._execute_combat_round(
                battle.id,
                event_sequence,
                attacker,
                defender
            )

            # Add events to battle log
            for event in events:
                battle.add_event(event)
            event_sequence += len(events)

            # Small delay for realistic combat pacing
            await asyncio.sleep(0.1)

            # Prevent infinite battles
            if event_sequence > 200:  # Failsafe
                break

        # Determine winner
        if colleague_1.is_defeated():
            winner = colleague_2
        elif colleague_2.is_defeated():
            winner = colleague_1
        else:
            # Failsafe: choose winner by remaining HP
            winner = colleague_1 if colleague_1.current_hp > colleague_2.current_hp else colleague_2

        # Complete the battle
        battle.complete_battle(winner)
        return winner

    def _execute_combat_round(
        self,
        battle_id: str,
        start_sequence: int,
        attacker: AIColleague,
        defender: AIColleague
    ) -> List[BattleEvent]:
        """
        Execute one round of combat between attacker and defender.

        Returns list of events generated during this round.
        """
        events = []
        sequence = start_sequence

        # Attacker action
        if attacker.can_attack() and self.random.random() > 0.3:  # 70% chance to attack
            # Attack action
            damage = attacker.perform_attack()
            events.append(create_attack_event(
                battle_id, sequence, attacker.id, defender.id,
                damage, attacker.current_hp, attacker.current_stamina
            ))
            sequence += 1

            # Defender takes damage
            actual_damage = defender.take_damage(damage)
            events.append(create_damage_event(
                battle_id, sequence, defender.id, attacker.id,
                actual_damage, defender.current_hp, defender.current_stamina
            ))
            sequence += 1

        else:
            # Defend or rest action
            if attacker.current_stamina < 20:  # Low stamina, rest
                attacker.restore_stamina()
                events.append(create_stamina_event(
                    battle_id, sequence, attacker.id, 5,
                    attacker.current_hp, attacker.current_stamina
                ))
                sequence += 1
            else:
                # Defend
                attacker.defend()
                events.append(create_defend_event(
                    battle_id, sequence, attacker.id,
                    attacker.current_hp, attacker.current_stamina
                ))
                sequence += 1

        return events

    def simulate_battle_outcome(self, colleague_1: AIColleague, colleague_2: AIColleague) -> str:
        """
        Simulate battle outcome without full execution (for testing/preview).

        Returns the predicted winner's ID.
        """
        # Simple prediction based on stats
        c1_power = colleague_1.base_hp + colleague_1.base_attack + colleague_1.base_defense
        c2_power = colleague_2.base_hp + colleague_2.base_attack + colleague_2.base_defense

        # Add some randomness
        c1_power += self.random.randint(-10, 10)
        c2_power += self.random.randint(-10, 10)

        return colleague_1.id if c1_power > c2_power else colleague_2.id

    async def execute_battle_with_progress(self, battle: Battle, progress_callback=None) -> AIColleague:
        """
        Execute battle with optional progress callback for real-time updates.

        The progress_callback function will be called after each event
        with the current battle state.
        """
        if not battle.can_start():
            raise ValueError(f"Cannot execute battle with status: {battle.status}")

        battle.start_battle()

        colleague_1 = battle.colleague_1
        colleague_2 = battle.colleague_2
        event_sequence = 0

        while not colleague_1.is_defeated() and not colleague_2.is_defeated():
            # Determine attacker
            if self.random.choice([True, False]):
                attacker, defender = colleague_1, colleague_2
            else:
                attacker, defender = colleague_2, colleague_1

            # Execute combat round
            events = self._execute_combat_round(
                battle.id,
                event_sequence,
                attacker,
                defender
            )

            # Add events to battle log
            for event in events:
                battle.add_event(event)
            event_sequence += len(events)

            # Call progress callback if provided
            if progress_callback:
                await progress_callback(battle)

            # Combat pacing
            await asyncio.sleep(0.2)

            # Failsafe
            if event_sequence > 200:
                break

        # Determine winner
        if colleague_1.is_defeated():
            winner = colleague_2
        elif colleague_2.is_defeated():
            winner = colleague_1
        else:
            winner = colleague_1 if colleague_1.current_hp > colleague_2.current_hp else colleague_2

        # Complete the battle
        battle.complete_battle(winner)

        # Final progress callback
        if progress_callback:
            await progress_callback(battle)

        return winner


# Global battle engine instance
battle_engine = BattleEngine()