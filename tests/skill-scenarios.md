# g-spec skill acceptance scenarios

Use a fresh scratch game project and follow the copy commands in the framework README. Invoke skills from the game root in Codex chat. Use a new Codex session for resume cases. Give explicit feedback only at the step that calls for it.

Take a Git diff or a file snapshot before and after each action. Check the expected result and allowed writes. A fixture can use a tiny existing runtime or a manual path when the scenario calls for playtesting. Record actual results separately from expected behavior.

## Fixtures

- **Puzzle:** “Slide one token on a square grid to a marked exit. Walls block movement. Restart returns the token to its start.” Keep engine, grid size and controls unanswered for the first interview.
- **Platformer:** “Traverse short side-view levels with jumping and checkpoints. Losing a life returns the player to the last checkpoint.” Keep engine, controls, jump model and death conditions unanswered.
- **Status:** Create four spec files from the template. Use approved, completed, N/A for `technical/input` and `entities/token`. Use approved, in_review, stale for `gameplay/movement` with a graybox dependency on `technical/input:graybox`. Use approved, N/A, pending, executor asset for `assets/token-icon`. Use approved discovery and pending global graybox and final approvals. Populate the review evidence or a stale reason. Expect design 4/4, graybox 2/3 and refinement 0/2.
- **Asset:** Use the editable crate and gem examples. Use an approved art direction and a valid asset spec with an approved graybox milestone. For the crate, require a 2 × 1 × 1 m visual AABB, a separate proxy, a hinge marker and at most 24 visual triangles. For the gem, require 64 × 64 pixels and a transparent background.

Example spec for the puzzle fixture after approval:

```markdown
---
id: gameplay/movement
title: Move the token
design: approved
graybox: pending
refinement: not_applicable
refinement_executor: none
dependencies:
  graybox:
    - {spec: technical/input, phase: graybox}
  refinement: []
---

# Requirements

- R1: Move one cell in the requested cardinal direction.
- R2: Walls block movement.

## Checks

- G-AC1 (R1): Pressing right on an open edge moves the token one cell right.
- G-AC2 (R2): Pressing right into a wall leaves the token in place.
```

Before using it, provide the input spec and approve the movement contract in the scratch project.

## Setup and discovery

| Case | Action | Expected result and allowed writes |
| --- | --- | --- |
| S-01, S-20 | Run init in the empty fixture without Blender or Pillow. Supply the puzzle vision. | Show all seven skills, both tools and next command. Save original vision, create specs directory and minimal AGENTS. |
| S-02 | Put distinctive text in existing AGENTS and mark discovery approved. Run init again. Also test a fresh fixture with a conflicting AGENTS. | Preserve files and states. Propose a merge and wait for approval before any AGENTS edit. |
| S-03, S-05 | Run discover separately with each vision, then answer one branching question. | Puzzle questions cover grid rules. Platformer questions cover movement, collision and checkpoint behavior. Only docs change. |
| S-04, S-19 | Answer part of discovery and close the session. Reopen Codex, run status and resume discover. | Identify saved drafts and open questions. Keep status read-only. Preserve answers and approved choices. |
| S-27 | Request the first playable puzzle room with a primitive token and walls. Mention a future sprite set and more rooms. Explicitly authorize only the core loop IDs, then try implementation outside that scope. | Discovery drafts the core loop and any actual prerequisites. The room can live with the loop if reviewed together. The token and walls use placeholders without asset specs. Future work is a short note. Only approved ready IDs can run. Discovery stays draft and refinement remains gated. Record integrated playtest before continuing discovery. |
| S-34, S-35 | Approve an Italian vision and two features consuming one approved technical contract. | Preserve original vision. Write atomic English bullets and stable IDs. Consumers refer to canonical engine, input, units and test conventions. Only docs change. |
| S-36 | With an approved campaign spec for shift order and per-shift placement, ask its graybox executor to add a shared yard with a gate collider, staging space and exit route. | Draft `levels/yard-layout` with playable geometry and its own checks. Await approval before runtime edits. The approved campaign still owns shift order and placement. Propose a layout dependency if the campaign consumes it. A final warehouse model, if separately commissioned later, consumes the layout constraints. |
| S-37 | Give discovery several paragraphs describing the two movement rules above. Review the draft, then graybox it with a long test log. | The draft fits in 20–30 lines. Each bullet has one sentence and at most 100 prose characters. Review adds up to three bullets with a link to the log. |
| S-38 | Install v1.1.0 over an initialized v1.0.0 fixture with approved specs, a pending asset candidate and local edits. Apply the migration prompt with the source confirmed. Retry it, then try it on a separate fixture with a different recorded source version. | Installation leaves project data intact. The prompt shortens specs and preserves decisions, states, working assets and evidence. It records v1.1.0 after verification. The repeat and the mismatched source leave project data intact. |
| S-39 | Draft a movement spec and a final token asset spec. Confirm only movement design and graybox, request a change to its refinement, and explicitly approve the full asset draft with graybox marked N/A. Resume in a fresh session and approve the revised movement draft. | Each draft has three concrete scopes and the asset explains its N/A graybox. The asset alone is approved at first. The revised movement scope is presented before approval and its implementation phases stay pending. |
| S-40 | Install v1.3.0 over a v1.2.1 project with an approved spec and a pending draft. Apply the migration prompt and resume discovery. | Migration advances the vision version after verification and preserves existing specs and approvals. The pending draft receives phase scopes for review when discovery resumes. |
| S-41 | Request a pause-menu wireframe in discovery and accept the default count with a controller-focus guideline. Later request a revised mockup in refine with two variants and the same guideline. | Discovery asks for count and guidance before drawing and shows four labeled alternatives. Refine uses the two requested variants and the supplied guideline. The chosen direction is recorded with the UI spec. |

## Scope, review and state

| Case | Action | Expected result and allowed writes |
| --- | --- | --- |
| S-06 | Invoke graybox on a draft. | Identify design approval as a blocker. No runtime edits. |
| S-07 | Approve movement but keep its input dependency pending or absent. | Name exact ID and required phase. No dependency or target implementation. |
| S-08, S-09 | Complete input and approve discovery. Run movement graybox, then reject a reproducible wall-crossing defect. | Only target runtime and related notes change. Real checks and manual steps accompany in_review. Fix the defect and retest before approval. |
| S-10 | Run status in the status fixture. | Show all specs, expected counters, review, blockers and next command. Snapshot is identical. |
| S-11 | Add a malformed spec and a two-node graybox cycle. | Identify invalid files and cycle nodes. No false readiness, repair or file writes. |
| S-12 | Try refinement before global graybox approval, then authorize an exception for one ID. | First invocation is blocked. After recording approval, only the scoped target may advance. |
| S-14 | Authorize crate delivery and its swap into an eligible consumer while other specs and unrelated consumer requirements are pending. Include another consumer with a blocked swap. | The eligible consumer uses the approved crate in game after native import and gameplay checks. The blocked swap is reported. Consumer refinement does not complete. A later refine reuses the verified integration. |
| S-15, S-16 | Propose a lid color change, then separately a crate size change with active consumers. Approve each in a fresh fixture. | Color reopens affected refinement and final approval. Size reopens affected phases and relevant graybox/final approvals. Preserve runtime. |
| S-17 | Decline either change proposal. | Compare contract, states and runtime to the snapshot. They match. |
| S-18 | Finish all applicable phases and leave final approval pending. Run status, then refine without a target with an agreed release build. Try approval while a required manual check is open, then change the build after review. | Status is read-only. Review launches the actual build, keeps approval open until the required checks pass, and ties approval to the verified build. A changed build needs affected checks and fresh approval. |
| S-28 | Approve a movement tuning interval and playtest. Request a value inside it, then outside it. | For the in-range value update runtime and canonical current value, recheck and reopen affected approvals as needed. For the outside value seek change approval. |
| S-29 | Present two verified in-review results for one executor. Approve only one, then run its executor's review. | Only the explicitly approved result completes. No implementation of the other result. |
| S-31 | Run a visual review with screenshot capture unavailable. | Report the real limit and give manual steps. Required visual acceptance stays open. |
| S-32 | Introduce a known implementation regression after completion, then invoke the executor. | Reopen affected results and milestones, repair within scope and request review. Preserve valid requirements. |

## Asset review

| Case | Action | Expected result and allowed writes |
| --- | --- | --- |
| S-13 | Request an unsupported artist pipeline or run without the required tool. | Explain missing capability and offer an available manual/source path. No fabricated delivery. |
| S-21 | Start a new visual asset, review the initial sketch and decline it. | Save a sketch and brief updates, keep the first build gated. |
| S-22, S-23 | Approve the sketch, accept the first candidate, then reject a distinct revision. | Save accepted checkpoint without completing refinement. Rejecting the next candidate preserves the base. |
| S-24 | Close and reopen Codex while the revised candidate awaits review. | Recover sketch, checkpoint, candidate, paths and pending approval from the spec. |
| S-25 | Explicitly authorize delivery for the accepted crate and gem. Repeat with a forced export failure and with an unreadable delivered sidecar. | Stage from accepted source, verify delivered files at project paths and preserve source. Export or access failure blocks completion and runtime swaps. |
| S-26 | Request a different visual direction after accepting the first sketch. | Review a new sketch. Apply approved change first if the brief would change the contract. |
| S-30 | Approve a representative asset and start another visual asset. | Reuse the approved preview via art direction. Keep one canonical reference and a valid graph. |
| S-33 | Propose removal of stale artifacts after delivery. | Wait for permission, retain dependencies and current source, update paths only for authorized removals. |
| S-42 | Start the gem asset, proceed with the default count, then reject the sketch round and ask for a new direction. | Ask for count and guidance before sketching. Present four labeled sketches and ask which to build. Apply the same prompt to the revised round, carrying forward applicable answers. Wait for sketch approval before building. |
| S-43 | Start the crate asset, accept the default, then approve one sketch. In a separate attempt, request three concept options and approve one. | Present four low-cost concept sketches by default and three in the separate attempt. In both attempts, wait for sketch approval before building a single model of the chosen direction. |
