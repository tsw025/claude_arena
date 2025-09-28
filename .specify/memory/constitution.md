<!--
Sync Impact Report:
- Version change: template → 1.0.0
- Added principles:
  1. Minimal Viable Architecture
  2. In-Memory State Management
  3. Clean Layer Separation
  4. HATEOAS-Driven UI Discovery
  5. Progressive Enhancement
  6. Visual Feedback Requirements
  7. Demonstration-Ready Clarity
- Added sections: Technical Constraints, Development Standards
- Templates requiring updates: ✅ All templates reviewed
- Follow-up TODOs: None
-->

# Claude Arena Constitution

## Core Principles

### I. Minimal Viable Architecture
Architecture MUST start with the simplest working implementation. No abstraction layers, patterns, or frameworks MUST be added until complexity demands them. Every architectural decision MUST be justified by demonstrable need, not anticipated requirements.

Rationale: Prevents over-engineering and ensures rapid iteration for demonstration purposes.

### II. In-Memory State Management
State MUST be managed in-memory with simple data structures. No external databases, caching layers, or persistence mechanisms MUST be introduced unless data loss between sessions becomes a critical constraint.

Rationale: Eliminates infrastructure complexity and setup friction for demonstrations.

### III. Clean Layer Separation
Game logic MUST be completely separated from presentation concerns. Business rules, state transitions, and game mechanics MUST exist independently of HTML, client-side frameworks, or display logic.

Rationale: Enables testability and allows presentation layer changes without affecting core functionality.

### IV. HATEOAS-Driven UI Discovery
User interface elements MUST be discovered through server responses, not predetermined client logic. Each server response MUST include all available actions and state transitions as actionable links or forms.

Rationale: Creates dynamic, state-driven interfaces that adapt to game state changes automatically.

### V. Progressive Enhancement
Base functionality MUST work without JavaScript. Client-side enhancements MUST enhance existing forms and links, never replace core functionality. Users MUST be able to complete all workflows with basic HTML forms and server-side rendering.

Rationale: Ensures accessibility, debuggability, and graceful degradation across environments.

### VI. Visual Feedback Requirements
Every state transition MUST provide immediate visual feedback. Loading states, success confirmations, and error conditions MUST be clearly communicated to users through visual cues.

Rationale: Maintains user confidence and provides clear system status during demonstrations.

### VII. Demonstration-Ready Code Clarity
Code MUST prioritize readability and immediate comprehension over production optimization. Variable names, function signatures, and component structure MUST be self-documenting for live coding demonstrations.

Rationale: Enables confident live demonstrations and rapid comprehension by audiences.

## Technical Constraints

All implementations MUST use web-standard technologies (HTML, CSS, JavaScript). Server-side technology stack MUST be chosen for rapid development and minimal setup requirements. Client-side frameworks are acceptable when they support server-side rendering and progressive enhancement. No complex build tools, transpilation, or deployment processes MUST be required.

Database or persistence solutions MUST NOT be used unless the feature explicitly requires data retention between sessions. When persistence becomes necessary, file-based storage MUST be preferred over database systems.

## Development Standards

Code reviews MUST verify adherence to all constitutional principles. Any deviation MUST be documented with clear justification and a plan for returning to constitutional compliance.

Testing MUST focus on game logic separation and state transition correctness. Integration tests MUST verify that HATEOAS responses include all required actions and state information.

Documentation MUST assume the audience will see the code for the first time during a live demonstration. Comments and variable names MUST be optimized for immediate understanding.

## Governance

This constitution supersedes all other development practices and standards. Changes to these principles require explicit justification and must maintain the demonstration-ready focus.

All feature implementations MUST be validated against these principles before completion. Complexity increases MUST be approved only when simpler alternatives are demonstrably insufficient.

**Version**: 1.0.0 | **Ratified**: 2025-09-29 | **Last Amended**: 2025-09-29