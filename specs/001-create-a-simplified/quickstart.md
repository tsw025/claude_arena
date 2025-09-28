# Quickstart: Tournament Bracket Viewer

This guide walks through the complete user journey from tournament setup to champion determination.

## Prerequisites
- Backend server running on `http://localhost:8000`
- Frontend application accessible in web browser
- AI colleague images in `frontend/public/assets/` for these names:
  - **Available colleagues**: akalanka, deleema, deshan, dulaj, gayan, hasindu, heshan, ishan, krishan, moiz, ravindu, shashika
  - **Image naming pattern**: `{name}_normal.png`, `{name}_win.png`, `{name}_loss.png`
  - **Example**: `akalanka_normal.png`, `akalanka_win.png`, `akalanka_loss.png`

## User Journey Test Scenarios

### Scenario 1: Tournament Overview
**Goal**: View the initial tournament bracket with 8 AI colleagues

**Steps**:
1. Open tournament application in browser
2. Verify tournament bracket displays 8 participants
3. Confirm quarterfinals show 4 pending battles
4. Check that semifinals and finals sections are empty/grayed out
5. Verify all AI colleagues show normal state images

**Expected Results**:
- Tournament status shows "in_progress"
- Current round indicates "quarterfinals"
- 4 battle matchups are visible with "Start Battle" buttons
- No battles are marked as complete
- All colleague avatars display `{name}_normal.png` images (e.g., `akalanka_normal.png`)
- Tournament shows 8 randomly selected colleagues from the pool of 12 available names

**HATEOAS Validation**:
- API response includes `_links.available_battles` with 4 startable battles
- Each battle link includes `start` action in `_links`
- Tournament response includes `_links.reset` action

### Scenario 2: Start and Watch Battle
**Goal**: Initiate a quarterfinal battle and observe automated combat

**Steps**:
1. Click "Start Battle" on first quarterfinals matchup
2. Navigate to battle view
3. Observe automated combat progression
4. Wait for battle completion (variable duration until HP reaches 0)
5. Observe character state transformations (1.5-2 second transitions)
6. Return to bracket view

**Expected Results**:
- Battle status changes from "pending" to "in_progress" to "completed"
- Real-time HP updates during combat
- Winner shows victorious state image (`{name}_win.png`)
- Loser shows defeated state image (`{name}_loss.png`)
- Visual transitions take 1.5-2 seconds
- Bracket updates to show battle result

**HATEOAS Validation**:
- Battle response includes `_links.status` for real-time updates
- During battle: `_links.start` is not present (cannot restart)
- After battle: `_links.tournament` provides navigation back
- Tournament response excludes completed battle from `available_battles`

### Scenario 3: Tournament Progression
**Goal**: Complete all quarterfinals and advance to semifinals

**Steps**:
1. Start and complete remaining 3 quarterfinal battles
2. Verify semifinals bracket populates with 4 winners
3. Confirm quarterfinal losers maintain defeated state
4. Start first semifinal battle
5. Complete both semifinal battles
6. Verify finals bracket shows 2 semifinal winners

**Expected Results**:
- Tournament `current_round` advances from "quarterfinals" to "semifinals" to "finals"
- Only quarterfinal winners advance to next round
- Previous round losers remain in defeated state
- New battle matchups appear with "Start Battle" actions
- Battle positioning maintains bracket structure

**HATEOAS Validation**:
- Tournament `_links.available_battles` updates with current round battles only
- Completed battles no longer include `start` action
- Round progression reflected in API responses

### Scenario 4: Tournament Completion
**Goal**: Complete the finals battle and determine tournament champion

**Steps**:
1. Start the finals battle
2. Watch final automated combat
3. Observe champion determination
4. Verify tournament completion state
5. Test tournament reset functionality

**Expected Results**:
- Finals winner becomes tournament champion
- Tournament status changes to "completed"
- Champion maintains victorious state
- Finals loser shows defeated state
- Tournament completion indicator appears
- Reset option becomes available

**HATEOAS Validation**:
- Tournament response includes `winner` field with champion
- Tournament status shows "completed"
- `_links.available_battles` is empty (no startable battles)
- `_links.reset` action available for new tournament

## Performance Validation

### Visual Transitions
**Test**: Character state change timing
**Method**: Use browser dev tools to measure CSS transition duration
**Expected**: 1.5-2 second transitions for normal ↔ victorious/defeated

### Battle Duration
**Test**: Combat completion timing
**Method**: Measure time from battle start to completion
**Expected**: Variable duration until one colleague reaches 0 HP (typically 10-60 seconds)

### Progressive Enhancement
**Test**: Functionality without JavaScript
**Method**: Disable JavaScript in browser, repeat Scenario 1-2
**Expected**: Basic navigation and battle initiation still functional via HTML forms

## Error Handling Validation

### Invalid Battle Actions
**Test**: Attempt to start already completed battle
**Method**: Direct API call to `/battles/{completed_battle_id}/start`
**Expected**: 400 error, battle status unchanged

### Navigation During Battle
**Test**: Navigate away and return during active battle
**Method**: Start battle, return to bracket, navigate back to battle
**Expected**: Battle continues execution, status updates correctly

### State Synchronization
**Test**: Multiple browser tabs viewing same tournament
**Method**: Open tournament in two tabs, start battle in one
**Expected**: Both tabs reflect updated state (via polling/refresh)

## Integration Test Commands

```bash
# Run backend tests
cd backend
uv run pytest tests/contract/ -v

# Run frontend component tests
cd frontend
npm run test:components

# Run end-to-end tests
npm run test:e2e

# Validate API contract compliance
cd backend
uv run pytest tests/contract/test_openapi_compliance.py

# Test visual transition timing
cd frontend
npm run test:visual-transitions
```

## Manual Testing Checklist

- [ ] Tournament loads with 8 colleagues in normal state
- [ ] Quarterfinals show 4 startable battles
- [ ] Battle initiation triggers automated combat
- [ ] HP decreases during combat until 0
- [ ] Winner/loser states trigger within 1.5-2 seconds
- [ ] Battle completion advances tournament round
- [ ] Bracket navigation works during and after battles
- [ ] Tournament completes when finals battle ends
- [ ] Reset functionality creates fresh 8-player tournament
- [ ] HATEOAS links change based on tournament state
- [ ] Progressive enhancement works without JavaScript
- [ ] Visual feedback clear during all state transitions

## Constitutional Compliance Verification

- [ ] **Minimal Architecture**: No unnecessary frameworks or abstractions
- [ ] **In-Memory State**: No persistent storage dependencies
- [ ] **Clean Separation**: Game logic isolated from presentation
- [ ] **HATEOAS Discovery**: UI actions driven by API responses
- [ ] **Progressive Enhancement**: Base functionality works without JS
- [ ] **Visual Feedback**: All state changes provide clear indicators
- [ ] **Demonstration Clarity**: Code structure supports live coding demos