# Tasks: Tournament Bracket Viewer

**Input**: Design documents from `/specs/001-create-a-simplified/`
**Prerequisites**: plan.md (required), research.md, data-model.md, contracts/

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

## Path Conventions
- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`, `frontend/public/`
- Backend and frontend tasks can run in parallel when in different files

## Phase 3.1: Setup
- [X] T001 Create backend project structure with uv dependency management in backend/pyproject.toml
- [X] T002 Create frontend project structure with Next.js and package.json in frontend/
- [X] T003 [P] Configure backend linting (ruff) and formatting (black) in backend/pyproject.toml
- [X] T004 [P] Configure frontend linting (ESLint) and formatting (Prettier) in frontend/.eslintrc.js
- [X] T005 [P] Add AI colleague images to frontend/public/assets/ (36 images: 12 names × 3 states)

## Phase 3.2: Tests First (TDD) ⚠️ MUST COMPLETE BEFORE 3.3
**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**

### Contract Tests (API Endpoints)
- [X] T006 [P] Contract test GET / (tournament overview) in backend/tests/contract/test_tournament_api.py
- [X] T007 [P] Contract test GET /battles/{battle_id} in backend/tests/contract/test_battle_api.py
- [X] T008 [P] Contract test POST /battles/{battle_id}/start in backend/tests/contract/test_battle_start_api.py
- [X] T009 [P] Contract test GET /battles/{battle_id}/status in backend/tests/contract/test_battle_status_api.py
- [X] T010 [P] Contract test POST /tournament/reset in backend/tests/contract/test_tournament_reset_api.py

### Data Model Tests
- [X] T011 [P] Unit tests for AIColleague model in backend/tests/unit/test_ai_colleague_model.py
- [X] T012 [P] Unit tests for Battle model in backend/tests/unit/test_battle_model.py
- [X] T013 [P] Unit tests for Tournament model in backend/tests/unit/test_tournament_model.py
- [X] T014 [P] Unit tests for BattleEvent model in backend/tests/unit/test_battle_event_model.py

### Integration Tests
- [X] T015 [P] Tournament lifecycle integration test in backend/tests/integration/test_tournament_flow.py
- [X] T016 [P] Battle execution integration test in backend/tests/integration/test_battle_execution.py
- [X] T017 [P] HATEOAS response validation test in backend/tests/integration/test_hateoas_responses.py
- [X] T018 [P] Frontend component tests for Tournament in frontend/tests/components/test_tournament.test.js
- [X] T019 [P] Frontend component tests for Battle in frontend/tests/components/test_battle.test.js
- [X] T020 [P] Frontend component tests for AIColleague in frontend/tests/components/test_ai_colleague.test.js

## Phase 3.3: Core Implementation (ONLY after tests are failing)

### Backend Models (Pydantic)
- [X] T021 [P] AIColleague Pydantic model in backend/src/models/ai_colleague.py
- [X] T022 [P] Battle Pydantic model in backend/src/models/battle.py
- [X] T023 [P] Tournament Pydantic model in backend/src/models/tournament.py
- [X] T024 [P] BattleEvent Pydantic model in backend/src/models/battle_event.py

### Backend Services (Game Logic)
- [X] T025 [P] Battle engine service in backend/src/services/battle_engine.py
- [X] T026 [P] Tournament management service in backend/src/services/tournament_service.py
- [X] T027 [P] Colleague selection service in backend/src/services/colleague_service.py
- [X] T028 In-memory state manager in backend/src/services/state_manager.py

### Backend API (FastAPI Endpoints)
- [X] T029 Tournament overview API endpoint in backend/src/api/tournament.py
- [X] T030 Battle detail API endpoint in backend/src/api/battles.py
- [X] T031 Battle start API endpoint in backend/src/api/battles.py (same file as T030)
- [X] T032 Battle status API endpoint in backend/src/api/battles.py (same file as T030-T031)
- [X] T033 Tournament reset API endpoint in backend/src/api/tournament.py (same file as T029)
- [X] T034 HATEOAS links builder in backend/src/api/hateoas.py
- [X] T035 FastAPI main application setup in backend/src/main.py

### Frontend Components (React)
- [X] T036 [P] Tournament bracket component in frontend/src/components/Tournament.jsx
- [X] T037 [P] Battle viewer component in frontend/src/components/Battle.jsx
- [X] T038 [P] AI colleague avatar component in frontend/src/components/AIColleague.jsx
- [X] T039 [P] Battle progress component in frontend/src/components/BattleProgress.jsx

### Frontend Pages (Next.js)
- [X] T040 Tournament overview page in frontend/src/pages/index.js
- [X] T041 Battle detail page in frontend/src/pages/battles/[battleId].js
- [X] T042 API client service in frontend/src/services/api.js
- [X] T043 State management hooks in frontend/src/hooks/useTournament.js

### Frontend Styles (CSS Transitions)
- [X] T044 [P] Tournament bracket styles in frontend/src/styles/Tournament.module.css
- [X] T045 [P] Battle viewer styles in frontend/src/styles/Battle.module.css
- [X] T046 [P] AI colleague transition styles (1.5-2s) in frontend/src/styles/AIColleague.module.css

## Phase 3.4: Integration
- [ ] T047 Validate backend layer separation (services independent of API)
- [ ] T048 Verify HATEOAS completeness (all tournament states have actions)
- [ ] T049 Test progressive enhancement (frontend works without JS)
- [ ] T050 Validate visual feedback coverage (all state transitions have indicators)
- [ ] T051 End-to-end tournament flow test using quickstart scenarios

## Phase 3.5: Polish
- [ ] T052 [P] Performance tests for battle execution (<2s per battle) in backend/tests/performance/
- [ ] T053 [P] Visual transition timing tests (1.5-2s) in frontend/tests/visual/
- [ ] T054 [P] Code documentation and comments for demo clarity
- [ ] T055 Manual testing execution following quickstart.md scenarios
- [ ] T056 Constitutional compliance validation against all principles

## Dependencies

### Setup Dependencies
- T001, T002 must complete before any other tasks
- T003-T005 can run in parallel after T001-T002

### Test Dependencies (TDD - Critical)
- T006-T020 (all tests) MUST complete and FAIL before T021-T046 (implementation)
- Within test phase: All [P] tasks can run in parallel

### Implementation Dependencies
- Models (T021-T024) before Services (T025-T028)
- Services (T025-T028) before API endpoints (T029-T035)
- Backend API (T029-T035) before Frontend components (T036-T043)
- Components (T036-T043) before Styles (T044-T046)
- Backend tasks (T021-T035) can run in parallel with Frontend tasks (T036-T046)

### Integration Dependencies
- T047-T051 require all core implementation (T021-T046) to be complete
- T052-T056 require all integration validation (T047-T051) to pass

## Parallel Execution Examples

### Phase 3.2: Contract Tests (All Parallel)
```bash
# All contract tests can run simultaneously (different files)
Task: "Contract test GET / in backend/tests/contract/test_tournament_api.py"
Task: "Contract test GET /battles/{id} in backend/tests/contract/test_battle_api.py"
Task: "Contract test POST /battles/{id}/start in backend/tests/contract/test_battle_start_api.py"
Task: "Contract test GET /battles/{id}/status in backend/tests/contract/test_battle_status_api.py"
Task: "Contract test POST /tournament/reset in backend/tests/contract/test_tournament_reset_api.py"
```

### Phase 3.3: Models (All Parallel)
```bash
# All Pydantic models can be created simultaneously
Task: "AIColleague model in backend/src/models/ai_colleague.py"
Task: "Battle model in backend/src/models/battle.py"
Task: "Tournament model in backend/src/models/tournament.py"
Task: "BattleEvent model in backend/src/models/battle_event.py"
```

### Phase 3.3: Frontend Components (All Parallel)
```bash
# All React components can be developed simultaneously
Task: "Tournament bracket component in frontend/src/components/Tournament.jsx"
Task: "Battle viewer component in frontend/src/components/Battle.jsx"
Task: "AI colleague avatar component in frontend/src/components/AIColleague.jsx"
Task: "Battle progress component in frontend/src/components/BattleProgress.jsx"
```

## Validation Checklist
*GATE: All items must pass before considering tasks complete*

- [ ] Game logic separated from presentation layer (backend services vs frontend components)
- [ ] No external dependencies (in-memory state only, no databases)
- [ ] HATEOAS responses include all available actions for current tournament state
- [ ] Base functionality works without JavaScript (Next.js SSR)
- [ ] All state transitions provide visual feedback (1.5-2s CSS transitions)
- [ ] Code structure optimized for demonstration clarity (self-documenting names)
- [ ] All tests written and failing before implementation
- [ ] Parallel tasks are truly independent (different files, no shared state)
- [ ] 12 colleague names implemented with 3 states each (36 total image assets)
- [ ] 8-player tournament structure with quarterfinals/semifinals/finals progression