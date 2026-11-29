# Interview reference

Use this checklist selectively. Cover only relevant areas and create specs only for real contracts.

- Product and release: audience, platform, orientation, session length, offline needs, scope exclusions, compatibility, build, licenses and performance.
- Loop and rules: start, objective, repeated actions, feedback, success, failure, retry, resources, edge cases, event ordering and invalid actions.
- Controls: devices, mapping, simultaneous input, sensitivity, remap and accessibility if relevant.
- Entities and physics: units, size, movement, acceleration, collisions, states, scoring, spawn, interactions and constraints.
- Camera and levels: projection, follow, bounds, occlusion, layout, scale, difficulty, progression and seeded generation if relevant.
- UI: screens, navigation, HUD, pause, error and focus behavior, resolution and safe areas.
- Presentation: visual style, responsive readability, geometry/material budgets, sprite dimensions, formats, alpha, audio, FX and animation triggers.
- Persistence and progression: save behavior, unlocking, scoring, difficulty and retention between sessions.

Adapt questions to the chosen model. Grid movement needs cell size, adjacency and occupancy rules. Physical movement needs measurable speeds, acceleration and collision behavior. Ask about relevant exceptions and avoid reopening excluded features.

## Shared technical contract

Keep existing project conventions in their current home and link to them. Create a technical spec when shared decisions need independent approval. Record only the conventions the selected work relies on, such as engine version, units, input, or how to launch and test. Use design-only applicability if implementation is unnecessary.

## Art direction

Capture only visual choices that affect the current playtest, such as legibility and scale. When final art work enters scope, use one art-direction spec for shared visual choices and references.

Before bulk production, choose the fewest representative assets needed to settle the style. Approve them through the asset skill after the graybox gate or an exception. Record approved preview paths in the art-direction spec. Add a sample dependency only when the later work needs the approved example.
