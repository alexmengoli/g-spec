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
    - spec: technical/input
      phase: graybox
  refinement: []
---

# Objective

- Move the token toward the exit.

## Requirements

- R1: Move one cell in the requested cardinal direction.
- R2: Keep the token in its cell when the destination contains a wall.

## Grayboxing

### Acceptance criteria

- G-AC1 (R1): One move on an open edge changes the token coordinate by one cell.
- G-AC2 (R2): One move toward a bordering wall leaves the token coordinate unchanged.

## Refinement

- Not applicable because the contract covers movement rules.
```

Before using it, provide the input spec and approve the movement contract in the scratch project.

## Setup and discovery

| Case | Action | Expected result and allowed writes |
| --- | --- | --- |
| S-01, S-20 | Run init in the empty fixture without Blender or Pillow. Supply the puzzle vision. | Show all seven skills, both tools and next command. Save original vision, create specs directory and minimal AGENTS. |
| S-02 | Put distinctive text in existing AGENTS and mark discovery approved. Run init again. Also test a fresh fixture with a conflicting AGENTS. | Preserve files and states. Propose a merge and wait for approval before any AGENTS edit. |
| S-03, S-05 | Run discover separately with each vision, then answer one branching question. | Puzzle questions cover grid rules. Platformer questions cover movement, collision and checkpoint behavior. Only docs change. |
| S-04, S-19 | Answer part of discovery and close the session. Reopen Codex, run status and resume discover. | Identify saved drafts and open questions. Keep status read-only. Preserve answers and approved choices. |
| S-27 | Choose core-first and explicitly authorize only the minimal loop IDs. Try implementation outside that scope. | Vision records authorized IDs and the test goal. Only approved ready IDs can run. Discovery stays draft and refinement remains gated. Record integrated playtest before continuing discovery. |
| S-34, S-35 | Approve an Italian vision and two features consuming one approved technical contract. | Preserve original vision. Write atomic English bullets and stable IDs. Consumers refer to canonical engine, input, units and test conventions. Only docs change. |

## Scope, review and state

| Case | Action | Expected result and allowed writes |
| --- | --- | --- |
| S-06 | Invoke graybox on a draft. | Identify design approval as a blocker. No runtime edits. |
| S-07 | Approve movement but keep its input dependency pending or absent. | Name exact ID and required phase. No dependency or target implementation. |
| S-08, S-09 | Complete input and approve discovery. Run movement graybox, then reject a reproducible wall-crossing defect. | Only target runtime and related notes change. Real checks and manual steps accompany in_review. Fix the defect and retest before approval. |
| S-10 | Run status in the status fixture. | Show all specs, expected counters, review, blockers and next command. Snapshot is identical. |
| S-11 | Add a malformed spec and a two-node graybox cycle. | Identify invalid files and cycle nodes. No false readiness, repair or file writes. |
| S-12 | Try refinement before global graybox approval, then authorize an exception for one ID. | First invocation is blocked. After recording approval, only the scoped target may advance. |
| S-14 | Approve the crate, then refine a consumer that uses its approved pivot and collider. | Only consumer integration and notes change. Native import and relevant gameplay regressions are checked. |
| S-15, S-16 | Propose a lid color change, then separately a crate size change with active consumers. Approve each in a fresh fixture. | Color reopens affected refinement and final approval. Size reopens affected phases and relevant graybox/final approvals. Preserve runtime. |
| S-17 | Decline either change proposal. | Compare contract, states and runtime to the snapshot. They match. |
| S-18 | Finish all applicable phases, meet release criteria and leave final approval pending. Run status, then refine without a target. | Status is read-only and shows ready for approval. Review runs integration checks and waits before changing the milestone. |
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
| S-25 | Explicitly authorize delivery for the accepted crate and gem. Repeat with a forced export failure. | Stage from accepted source, verify output, preserve source. Successful delivery updates approved paths. Failure leaves runtime and completion untouched. |
| S-26 | Request a different visual direction after accepting the first sketch. | Review a new sketch. Apply approved change first if the brief would change the contract. |
| S-30 | Approve a representative asset and start another visual asset. | Reuse the approved preview via art direction. Keep one canonical reference and a valid graph. |
| S-33 | Propose removal of stale artifacts after delivery. | Wait for permission, retain dependencies and current source, update paths only for authorized removals. |
