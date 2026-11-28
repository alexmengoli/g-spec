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

For a game with runtime, define a canonical technical spec covering engine, version, language, platforms, layout, component boundaries, input and messaging conventions, separation of gameplay and presentation, units, axes, import, launch, test and screenshot procedures. Include performance and build targets when relevant. Consumers reference it. Use design-only applicability if implementation is unnecessary.

## Art direction

For a visual game, use the art-direction spec as the visual bible. Capture approved styles/references, palette, proportions, silhouette, material, geometry density, lighting, readability and visual scale where relevant.

Select representative assets before bulk production, usually two or three, or one for a minimal game. Approve each through the asset skill after the graybox gate or an exception. Record approved preview paths in the art-direction spec. Later assets reference these examples. Samples depend only on art-direction design where sufficient. Later assets can depend on sample refinement when ordering matters. Keep aesthetic details deferred where they do not block graybox.
