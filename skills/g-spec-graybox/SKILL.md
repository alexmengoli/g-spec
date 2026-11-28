---
name: g-spec-graybox
description: Implement, test and review one approved functional graybox spec, or conduct the whole-game graybox milestone review without a target.
---

# Graybox a spec

- Find the root, read applicable instructions, vision and relevant sections of the installed GUIDE. Resolve `$g-spec-graybox <spec>` using the literal ID or exact path.
- Without a target, check the global graybox review conditions. List blockers without modifying runtime or selecting a spec. When ready, launch and test the integrated game loop, menu/transition paths and applicable success/failure. Present evidence and manual checks. Record `graybox_approval: approved` with evidence only after full verification and explicit approval.
- With a target, check readiness, including discovery approval or explicit scope authorization. Report the exact missing dependency, phase, decision, conflict or gate and next command. Avoid edits while blocked.
- Read the shared and graybox requirements, consumed contracts and touched runtime files. Check review baseline, drift, bug or parameter tuning using the GUIDE. When already in review, reconstruct evidence and handle feedback or approval without rebuilding unnecessarily.
- Describe the outcome, scope, files and checks. Clarify missing significant choices before implementing. Set `graybox: in_progress`, then implement the selected functional requirements with maintainable code and native tools.
- Use simple primitives, materials and UI. Preserve approved units, dimensions, pivots, anchors, colliders and interfaces. Name and record placeholders recognizably. Provide a native test scene, targeted check or repeatable manual path where useful.
- Run actual checks against the criteria and a smoke test when the engine is available. Use real runtime screenshots for relevant visual requirements when available. Report precise manual checks for missing visual or runtime evidence.
- Fix in-scope failures and rerun. Report external blockers. Record files, criterion-level results, test commands, evidence and remaining review actions in the target spec. Set `in_review` when a reviewable result exists.
- Seek approval for that result. Mark `completed` only when verified and explicitly approved, including eligible collective review of previously presented graybox results. On rejection, fix bugs within scope, apply approved tuning, or route design changes through change.
- Write only the required implementation/integration files and relevant spec or milestone notes. Suggest the next command without invoking it.
