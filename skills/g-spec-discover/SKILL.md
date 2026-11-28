---
name: g-spec-discover
description: Interview the user about a game vision, write modular g-spec contracts and dependencies, and obtain design and discovery approvals.
---

# Discover the game

- Work from the project root and applicable instructions. Read `.g-spec/vision.md`, relevant existing specs and the installed GUIDE sections on readiness and approvals. If the vision is missing, suggest `$g-spec-init` and stop.
- Outline relevant areas and risks. Begin with platform, engine, basic rules, controls and loop where applicable. Offer complete discovery or an early core gameplay prototype. For the latter, identify the smallest playable loop and all prerequisite specs.
- Ask in coherent groups of roughly 3–7, or one question for a branching choice. Use prior answers and documented exclusions. Offer real trade-offs and an optional recommendation, and accept free-form answers. Read [the interview reference](references/interview.md) for relevant prompts.
- Record Required, Deferred and Delegated decisions in their owning drafts as you go. Ask for approved values, ranges or bounded delegation before settling meaningful numbers. Save pending questions and reviewed areas so a new session can resume.
- Use the installed spec template. Write English atomic bullets and stable requirement IDs. Group by independently verifiable outcomes. Preserve literal user strings. Define phase-appropriate observable criteria and note how to verify them.
- Derive real phase dependencies. Prefer a design edge when only a contract is needed. Inspect metadata for missing references, invalid phases and cycles, including implicit edges in the GUIDE. Resolve cycles by revisiting boundaries or asking a design question.
- Present each draft or homogeneous group with its ID, requirements, criteria, dependencies and deferred choices. Resolve Required design and graybox decisions before design approval. Save `design: approved` for the exact drafts explicitly approved. Track partial approvals individually.
- For an early prototype, record the approved objective, exact allowed IDs and explicit authorization in vision. Keep discovery draft, show the first ready graybox target, and pause for playtest. Record integrated feedback in the vision and owning specs on return. Resume untouched areas and preserve approved results.
- For global discovery, verify that each in-scope behavior has an owner, applicability and dependency contracts agree, and graybox decisions are settled. Present scope, exclusions, coverage, produced specs, dependencies, deferred choices and initial ready targets. Record `discovery: approved` with explicit approval evidence.
- On a deferred-decision request, address only that gap. If its answer changes an approved contract, route through `$g-spec-change <spec>`. Modify only documentation needed for the interview. Report saved drafts, pending decisions and the next command.
