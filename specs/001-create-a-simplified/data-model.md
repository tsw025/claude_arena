# Data Model: Tournament Bracket Viewer

## Core Entities

### AIColleague
Represents a competing character in the tournament.

**Attributes**:
- `id`: Unique identifier (string)
- `name`: Display name (string)
- `base_hp`: Base health points (integer, default: 100)
- `base_attack`: Base attack power (integer, default: 20)
- `base_defense`: Base defense value (integer, default: 10)
- `current_hp`: Current health during battle (integer)
- `current_stamina`: Current stamina during battle (integer, default: 50)
- `state`: Visual state enum ("normal", "victorious", "defeated")

**Validation Rules**:
- `name` must be unique within tournament and selected from COLLEAGUE_NAMES pool
- `id` should match `name` for simplicity
- `base_hp` must be positive integer
- `base_attack` and `base_defense` must be non-negative
- `current_hp` cannot exceed `base_hp`
- `state` must be valid enum value

**State Transitions**:
- `normal` → `victorious` (wins battle)
- `normal` → `defeated` (loses battle)
- `victorious`/`defeated` → `normal` (tournament reset)

### Battle
Represents an individual 1v1 matchup between two AI colleagues.

**Attributes**:
- `id`: Unique identifier (string)
- `round`: Tournament round ("quarterfinals", "semifinals", "finals")
- `position`: Position within round (integer 0-3 for quarterfinals, etc.)
- `colleague_1`: First AIColleague participant
- `colleague_2`: Second AIColleague participant
- `status`: Battle status enum ("pending", "in_progress", "completed")
- `winner`: Reference to winning AIColleague (null until completed)
- `battle_log`: List of battle events for replay
- `created_at`: Timestamp when battle was created
- `completed_at`: Timestamp when battle completed (null if not finished)

**Validation Rules**:
- `colleague_1` and `colleague_2` must be different
- `round` must be valid tournament round
- `position` must be valid for the round
- `winner` must be either `colleague_1` or `colleague_2` when status is "completed"
- `status` transitions: "pending" → "in_progress" → "completed"

**Relationships**:
- Belongs to exactly one Tournament
- References two AIColleague entities

### Tournament
Represents the overall 8-player single elimination bracket.

**Attributes**:
- `id`: Unique identifier (string)
- `name`: Tournament name (string)
- `status`: Tournament status enum ("setup", "in_progress", "completed")
- `current_round`: Current active round ("quarterfinals", "semifinals", "finals")
- `colleagues`: List of 8 AIColleague participants
- `battles`: Dictionary mapping round names to battle lists
- `bracket_state`: Current tournament progression state
- `winner`: Reference to tournament champion (null until completed)
- `created_at`: Timestamp when tournament was created
- `completed_at`: Timestamp when tournament completed (null if not finished)

**Validation Rules**:
- Must have exactly 8 colleagues
- All colleague names must be unique
- `battles` must contain correct number per round (4 quarterfinals, 2 semifinals, 1 final)
- `current_round` must be valid and consistent with battle progression
- `winner` must be set only when status is "completed"

**State Transitions**:
- `setup` → `in_progress` (when first battle starts)
- `in_progress` → `completed` (when finals battle completes)

### BattleEvent
Represents individual actions during battle for replay/visualization.

**Attributes**:
- `id`: Unique identifier (string)
- `battle_id`: Reference to parent Battle
- `sequence`: Event order within battle (integer)
- `actor`: AIColleague who performed the action
- `action_type`: Action enum ("attack", "defend", "take_damage", "stamina_change")
- `target`: AIColleague affected by action (can be self)
- `value`: Numeric value of action (damage dealt, stamina cost, etc.)
- `result_hp`: Actor's HP after this action
- `result_stamina`: Actor's stamina after this action
- `timestamp`: When this event occurred

**Validation Rules**:
- `sequence` must be unique within battle and sequential
- `actor` must be participant in the battle
- `target` must be participant in the battle
- `value` must be non-negative
- `result_hp` and `result_stamina` must be non-negative

## Data Relationships

```
Tournament (1) ──────── (8) AIColleague
    │
    └── (7) Battle ──────── (2) AIColleague
              │
              └── (*) BattleEvent
```

## State Management Strategy

### In-Memory Storage
- Single Tournament instance holds all state
- Thread-safe operations for concurrent battle execution
- No persistence - tournament state resets on server restart

### State Synchronization
- Backend maintains authoritative state
- Frontend requests current state via API calls
- HATEOAS responses include available actions based on current state

### Battle Processing
- Battles execute synchronously with event logging
- Real-time updates via polling during battle execution
- Battle events stored for replay and visualization

## Validation Examples

### Colleague Names
The tournament uses a predefined pool of AI colleague names:
```python
COLLEAGUE_NAMES = [
    "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
    "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
]
```
Each tournament randomly selects 8 colleagues from this pool.

### Valid AIColleague Creation
```python
colleague = AIColleague(
    id="akalanka",
    name="akalanka",
    base_hp=95,  # Base + small random variation
    base_attack=22,  # Base + small random variation
    base_defense=8,  # Base + small random variation
    current_hp=95,
    current_stamina=50,
    state="normal"
)
```

### Valid Battle Progression
```python
# Battle starts
battle.status = "pending"
battle.colleague_1.state = "normal"
battle.colleague_2.state = "normal"

# Battle executes
battle.status = "in_progress"
# ... battle events logged ...

# Battle completes
battle.status = "completed"
battle.winner = colleague_1
battle.colleague_1.state = "victorious"
battle.colleague_2.state = "defeated"
battle.completed_at = datetime.now()
```

### Tournament Initialization
```python
import random

# Tournament setup with random colleague selection
COLLEAGUE_NAMES = [
    "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
    "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
]

# Randomly select 8 colleagues for tournament
selected_colleagues = random.sample(COLLEAGUE_NAMES, 8)
tournament_colleagues = []

for name in selected_colleagues:
    colleague = AIColleague(
        id=name,
        name=name,
        base_hp=random.randint(90, 110),  # Base 100 ± 10
        base_attack=random.randint(18, 25),  # Base 20 ± 5
        base_defense=random.randint(5, 15),  # Base 10 ± 5
        current_hp=None,  # Will be set to base_hp at battle start
        current_stamina=50,
        state="normal"
    )
    tournament_colleagues.append(colleague)
```

### Tournament Bracket Progression
```python
# Quarterfinals complete
tournament.battles["quarterfinals"] = [4 completed battles]
tournament.current_round = "semifinals"

# Generate semifinal battles from quarterfinal winners
semifinal_battles = create_battles_from_winners(
    tournament.battles["quarterfinals"]
)
tournament.battles["semifinals"] = semifinal_battles
```