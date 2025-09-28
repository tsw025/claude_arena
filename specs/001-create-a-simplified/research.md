# Research: Tournament Bracket Viewer

## Technology Stack Research

### Backend Framework: FastAPI
**Decision**: FastAPI with Pydantic models
**Rationale**:
- Automatic OpenAPI/Swagger documentation supports HATEOAS discovery
- Pydantic provides type validation for in-memory models
- Built-in async support for real-time battle updates
- Minimal setup aligned with constitutional principles

**Alternatives considered**:
- Django: Too heavyweight, requires database by default
- Flask: Less built-in validation, more manual HATEOAS implementation

### Frontend Framework: Next.js with React
**Decision**: Next.js 14+ with App Router
**Rationale**:
- Server-side rendering supports progressive enhancement
- Built-in CSS-in-JS for smooth visual transitions
- React hooks simplify state management for battle progression
- Static asset handling for AI colleague images

**Alternatives considered**:
- Vanilla HTML/CSS: Would require complex manual state management
- Vue.js: Less ecosystem support for SSR + progressive enhancement

### In-Memory State Management
**Decision**: Python class instances with thread-safe operations
**Rationale**:
- Aligns with constitutional requirement for no persistence
- Simple data structures (lists, dicts) for tournament brackets
- Thread safety for concurrent battle execution
- Easy to demonstrate and debug during live coding

**Alternatives considered**:
- Redis: Adds external dependency, violates constitution
- SQLite in-memory: Still database complexity

### Real-Time Battle Updates
**Decision**: HTTP polling with HATEOAS state transitions
**Rationale**:
- Progressive enhancement - works without JavaScript
- Server responses include next available actions
- Simple to implement and demonstrate
- No WebSocket complexity

**Alternatives considered**:
- WebSockets: Requires JavaScript, more complex error handling
- Server-Sent Events: Less browser support, JS-dependent

### Visual Transitions
**Decision**: CSS transitions with React state changes
**Rationale**:
- 1.5-2 second duration matches spec requirement
- Hardware accelerated transforms for smooth animation
- Fallback to instant updates if CSS disabled
- Clear visual storytelling for battle outcomes

**Alternatives considered**:
- JavaScript animations: Less performant, more complex
- CSS-only: Would require complex HTML structure changes

### Dependency Management
**Decision**: uv for Python backend, npm for frontend
**Rationale**:
- uv provides faster dependency resolution than pip
- Aligns with user specification
- Standard npm ecosystem for Next.js

**Alternatives considered**:
- Poetry: Slower resolution, more configuration
- Yarn: Additional complexity over npm for this project

## Architecture Patterns

### HATEOAS Implementation
**Decision**: Include `_links` object in all API responses
**Rationale**:
- Discoverable actions based on tournament state
- Frontend can render buttons/forms from server responses
- Constitutional requirement for UI discovery

### Battle Engine Design
**Decision**: Simple randomized combat with HP/attack/defense
**Rationale**:
- Base stats + small random variations per clarifications
- Attack costs stamina, defend free per user requirements
- Battle continues until HP reaches 0
- Demonstrable random decision logic

### Image Asset Strategy
**Decision**: Static files with naming convention {name}_{state}.png for predefined colleague pool
**Rationale**:
- Supports normal/win/loss states per requirements
- 12 available colleagues: akalanka, deleema, deshan, dulaj, gayan, hasindu, heshan, ishan, krishan, moiz, ravindu, shashika
- Each tournament randomly selects 8 colleagues from the pool of 12
- Simple asset loading in Next.js public folder
- Clear naming for live demonstration purposes

**Tournament Selection Strategy**:
- Random selection ensures variety across tournaments
- All 12 colleagues have complete image sets (normal/win/loss)
- Unused colleagues remain available for future tournaments

## Performance Considerations

### Battle Processing
**Decision**: Synchronous battle resolution with progress updates
**Rationale**:
- Simpler than async processing for demonstration
- Adequate for 8-player tournament scope
- Clear progress indicators meet constitutional visual feedback requirement

### State Management Optimization
**Decision**: Minimal state duplication between frontend/backend
**Rationale**:
- Backend as single source of truth
- Frontend requests current state via HATEOAS
- Reduces synchronization complexity

## Testing Strategy

### Contract Testing
**Decision**: OpenAPI schema validation tests
**Rationale**:
- Ensures HATEOAS responses include required actions
- Validates Pydantic model serialization
- Supports constitutional requirement for testable contracts

### Integration Testing
**Decision**: End-to-end tournament progression tests
**Rationale**:
- Validates user scenarios from specification
- Tests visual transition timing
- Covers battle-to-bracket navigation flow

## Constitutional Compliance

All technology choices align with constitutional principles:
- **Minimal Architecture**: No ORMs, complex state management, or unnecessary abstractions
- **In-Memory State**: Python objects only, no external persistence
- **Clean Separation**: Backend handles game logic, frontend handles presentation
- **HATEOAS**: API responses drive UI state and available actions
- **Progressive Enhancement**: SSR + optional JavaScript enhancements
- **Visual Feedback**: CSS transitions with clear timing specifications
- **Demonstration Clarity**: Self-documenting code structure and naming conventions