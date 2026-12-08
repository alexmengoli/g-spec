---
name: g-spec-discover
description: Interview the user about a game vision, write modular g-spec contracts and dependencies, and obtain design and discovery approvals.
---

# Discover the game

- Work from the project root and applicable instructions. Read `.g-spec/vision.md`, relevant existing specs and the installed GUIDE sections on readiness and approvals. If the vision is missing, suggest `$g-spec-init` and stop.
- Start with the smallest playable loop the user wants to test. Ask only for choices needed to play it. Recommend early core discovery and offer full discovery when the user wants the broader plan.
- Ask in coherent groups of roughly 3–7, or one question for a branching choice. Use prior answers and documented exclusions. Offer real trade-offs and an optional recommendation, and accept free-form answers. Read [the interview reference](references/interview.md) for relevant prompts.
- Record Required, Deferred and Delegated decisions in their owning drafts as you go. Ask for approved values, ranges or bounded delegation before settling meaningful numbers. Save pending questions and reviewed areas so a new session can resume.
- Use the installed template and the GUIDE's spec size and ownership rules.
- Give each outcome one owner. Put deferred work in a short note.
- Before presenting a draft, cut repetition and shorten bullets over 100 prose characters.
- Derive real phase dependencies. Prefer a design edge when only a contract is needed. Inspect metadata for missing references, invalid phases and cycles, including implicit edges in the GUIDE. Resolve cycles by revisiting boundaries or asking a design question.
- When a visual draft helps settle design, such as a HUD wireframe or menu mockup, follow the installed GUIDE's Visual draft variants section before drawing it. Record the chosen direction with the owning spec.
- Present each draft ID and link with its three proposed phase scopes from the GUIDE. Explain what the user is agreeing to for this spec, including open choices and dependencies that affect it.
- Ask the user to confirm each phase scope or say what to change or mark N/A. Accept explicit approval of the whole presented scope together, including across offered drafts. Record outstanding scope confirmations in the draft so review can resume. Revise and re-present changed scope.
- Resolve Required design and graybox decisions before design approval. Save `design: approved` only for drafts whose latest full phase scope and design the user has explicitly approved. Track partial approvals individually.
- For an early prototype, record the approved objective, exact allowed IDs and explicit authorization in vision. Keep discovery draft, show the first ready graybox target, and pause for playtest. Record integrated feedback in the vision and owning specs on return. Resume untouched areas and preserve approved results.
- For global discovery, verify that each in-scope behavior has an owner, applicability and dependency contracts agree, and graybox decisions are settled. Present scope, exclusions, coverage, produced specs, dependencies, deferred choices and initial ready targets. Record `discovery: approved` with explicit approval evidence.
- On a deferred-decision request, address only that gap. If its answer changes an approved contract, route through `$g-spec-change <spec>`. Modify only documentation needed for the interview. Report saved drafts, pending decisions and the next command.
