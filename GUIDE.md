# g-spec user guide

Describe the game, decide how it should work, then implement and review one spec at a time. The game’s documents carry decisions between sessions.

## Skills in chat

- `$g-spec-init` starts a project, presents this guide and saves your original game description.
- `$g-spec-discover` interviews you, writes linked specs and asks you to approve them. Return to it for deferred decisions.
- `$g-spec-graybox <spec>` builds and verifies one functional spec using simple placeholders. Omit the target for the integrated graybox review.
- `$g-spec-asset <spec>` takes one asset through sketch, technical checks, visual review and delivery. Use it after global graybox approval or an approved exception.
- `$g-spec-refine <spec>` completes one spec’s final requirements and checks gameplay regressions. Omit the target for the integrated final review.
- `$g-spec-status` reports all specs, gates, review requests, blockers and next actions. Use it at any point without arguments.
- `$g-spec-change <spec>` proposes a contract change for approval and reopens the phases affected by it.
- `asset-3d` renders, inspects and exports models authored directly in Blender. See [the 3D tool guide](tools/asset-3d/README.md).
- `asset-2d` previews, inspects and exports artwork authored with Pillow, SVG or another source. See [the 2D tool guide](tools/asset-2d/README.md).

Use your agent’s skill invocation syntax in chat. You can also ask it to read and follow the requested skill’s `SKILL.md` file under `.agents/skills/` and include any arguments in your prompt. Run optional tools from the game root, using scripts under `.g-spec/framework/tools/asset-3d/` or `.g-spec/framework/tools/asset-2d/`. The tool guides give CLI commands.

Start with init, then discover. Graybox the chosen specs and approve the integrated prototype. Deliver assets and integrate them into eligible consumer specs as you go, then approve the integrated final game.

Start with core discovery when the goal is an early playtest. Authorize a small playable loop, graybox and playtest that scope, then resume discovery before approving the full prototype.

`$g-spec-graybox gameplay/movement` targets one approved spec. `$g-spec-status` shows what remains. Give feedback in natural language. Game specs use short English bullets. Start by describing the game in roughly 10–20 lines.

## Files and scope

- Use the repository root, or the opened project root when Git is unavailable. Follow applicable repository instructions. Installed materials live under `.g-spec/framework/`. Load the relevant sections of this guide and only the files needed for the task.
- Resolve `<spec>` as a literal ID or exact path under `specs/`. When missing or ambiguous, list candidates and ask. Keep paths within the project and preserve unrelated changes.
- Use [the spec template](templates/spec.md) for canonical metadata. Keep the user's original vision and global approvals in `.g-spec/vision.md`. Read the vision and document evidence when resuming. Status derives its report from the files.
- Before editing runtime, state the intended outcome, relevant files, exclusions and checks. Make only necessary shared-file integration changes. Ask about choices affecting observable behavior, scope, dependencies, architecture, cost or future work. Keep choices already made.
- Record Required decisions that block the current phase, Deferred decisions with a due phase and reason, and explicit Delegation with its limits. Put resolved choices in the owning contract.
- End with the result, state, checks, any manual review and the next suggested chat command. The user chooses when to invoke it. Commits, pushes and publication require a request.

## Spec size and ownership

- Aim for 20–30 lines total, including front matter. Use only the sections you need.
- Use one sentence per bullet. Aim for 80 characters and keep prose within 100.
- Keep literal UI text, translations, quotes and Markdown link destinations intact.
- Write the rules and the checks. Include a decision only while it affects the work.
- Keep one current review summary per phase, up to three bullets. Link to the evidence.
- Before saving, cut repeated rules, commentary and long bullets. Keep the outcome together.
- For a core prototype, draft only the specs needed for that playtest. Keep later work as short notes until it enters scope. Create separate specs for outcomes that need independent review or contracts shared across features. A single playable room can live in the same spec as its core loop when they are reviewed together.
- The level owns playable geometry such as routes, clearances, staging areas, and colliders. Give a shared layout with its own playtest a level spec such as `levels/yard-layout`. The campaign owns shift order, difficulty, per-shift placements and route validation. When a campaign uses a shared layout, declare the dependency on the layout phase it consumes.
- Gameplay owns behavior and physical interfaces. Put the simple shapes needed to test them in that gameplay spec’s implementation. Similarly, use primitives for playable level geometry. Create an asset spec when a final deliverable needs its own production or acceptance, such as an editable forklift model and its game export. Refer to the approved gameplay or level constraints from the asset spec.

## Confirm phase scope at design review

- For every new spec, record and present three short phase scope bullets keyed to the spec ID. Reuse its requirements and checks for details.
- **Draft / Design** states the decisions or contract the user is approving now.
- **Graybox / Test** states what will be built with placeholders and what the user will test or observe.
- **Refinement** states what will be finished and how the final result will be verified. Detailed deferred choices can stay open with their due phase.
- Use all three phases when they apply. If graybox or refinement is N/A, give a short reason in the proposed scope and use `not_applicable` in the metadata for the agreed scope. Use `refinement_executor: none` if refinement is N/A.
- Invite the user to confirm or revise each phase of each spec. One explicit approval can cover the full presented scope of one or more named specs. Keep a spec in draft while any scope confirmation or required design approval is open. Record outstanding confirmations for the next session and show any revised scope before asking for approval again.
- Scope approval agrees what each phase will cover. Graybox and refinement completion still require verification and explicit approval of their respective results.

## Visual draft variants

- Before creating or revising a visual draft, ask in one prompt how many variants the user wants and whether they have references, guidelines or details to account for. Carry forward applicable answers and ask only about what is still open.
- Offer four variants by default for each visual draft, including UI wireframes, HUD and menu mockups, and concept sketches for 2D and 3D assets. Use the default when the user wants to proceed without choosing a count.
- For a 3D asset, compare directions using inexpensive concept sketches. After the user approves a direction, build only the model for that direction.
- Show the variants together with clear labels and ask which direction to carry forward as part of the relevant review. Use the approved direction for implementation or asset production.
- Apply this rule to visual drafts. Text-only specs, runtime captures, and review of an existing candidate follow their usual workflow.

## Readiness and graph checks

- Before writing project data in an initialized project, compare the vision's `project_version` with `.g-spec/framework/VERSION`. If they differ or the project version is missing, follow [the migration steps](migrations/README.md).
- Match each spec ID to its kebab-case path under `specs/` and keep local IDs stable.
- Supply both dependency lists. Each edge has `spec` and `phase` keys.
- Use the `refine` or `asset` executor for refinement and `none` when refinement is N/A.
- Asset-only specs can skip graybox. A design-only spec still needs an observable check.
- When using `tunable_parameters`, store `initial`, `min`, `max`, `current` and `unit` per entry.
- Use `design`, `graybox` and `refinement` nodes per spec. A phase depends on its own design. Refinement also depends on its own graybox when applicable. Include declared phase edges when checking cycles. A declared edge to the same ID, missing node or N/A implementation phase is invalid. Reject malformed metadata, duplicate IDs and conflicting states. A design-only dependency is valid when the approved contract suffices.
- A phase can start or resume when the target is valid, design is approved, the phase applies, required decisions are resolved, all prerequisites are met, and there is no conflict with the repository or required runtime. A dependency must have approved design or completed implementation as specified.
- Graybox additionally needs discovery approval or an explicitly authorized experiment or core prototype that names the target. Stay within that scope and verify its dependencies. Refinement needs the appropriate executor, the target’s completed or N/A graybox, and global graybox approval or an explicit exception documented in the vision. These exceptions do not grant a milestone.

## Incremental asset integration

- An asset is delivered when approved files pass their checks at the project destinations. It is integrated when the owning consumer actually uses that version in the game and relevant checks pass. Record the version and integration evidence or blocker with the consumer.
- On authorized delivery, swap approved assets into declared consumers with approved design, completed or N/A graybox, a valid refinement gate for that consumer, and every prerequisite needed for the swap. Leave unrelated pending work alone. Report any consumer blocked by scope, a missing dependency or an open decision.
- A swap only changes the necessary import or runtime references and must preserve approved behavior, scale, collision and interfaces as applicable. It can happen before the consumer is ready for full refinement. Do not complete that phase by integrating an asset. Reopen affected approvals if the reviewed result changed.

## State and review

- Use `draft → approved` for design on explicit approval. Keep an approved contract active while changes are proposed. If the user withdraws a contract, return it to draft and invalidate the affected results.
- Use `not_applicable` for phases that do not apply. Explain the reason when it is unclear.
- An applicable phase proceeds `pending → in_progress → in_review → completed`. Start an implementation by recording `in_progress`. Return to it for a failed review or after an intermediate checkpoint. A material change can take started results to `stale`, then back to `in_progress` for revalidation or implementation. A blocked status is derived.
- Record criterion results and remaining manual checks in the spec. Link to evidence, commands and relevant files where already documented. Identify the reviewed candidate by Git revision or relevant file hashes when available.
- Use the native game launch and capture procedure for real screenshots. If the environment cannot capture or display them, give a manual review path and keep dependent checks open. Label sketches as such.
- Mark completed only after all required checks pass and the user explicitly approves the identified phase and result. On resume, verify the candidate still matches that evidence. Rerun checks and review material changes.
- The user can approve several presented designs or reviewed results together. List each ID, phase, candidate and verification. Save only explicitly approved, sufficiently verified items, and only for the invoking executor. This is a review of existing results. Each implementation still has one target.
- Treat feedback as a defect, missing decision or design change. Continue within the same session when possible. Fix a defect with the executing skill, resolve missing decisions with the user, and route approved-contract edits through change.

## Global reviews

- Discovery approval covers agreed scope, known specs and decisions needed for graybox. For the optional core prototype, save the objective, authorized IDs and approval in the vision. Record integrated playtest feedback, then resume the remaining discovery without discarding approved work.
- Global graybox readiness requires discovery approval, approved relevant designs, all applicable grayboxes completed, resolved prototype blockers and a verifiable whole game loop. Review the real launch, game loop, menu, transitions and win/loss where applicable. Record evidence and approval in the vision.
- Final readiness requires valid approved designs, completed applicable phases, verified in-game use of required assets, no required decisions or unauthorized placeholders remaining, and the agreed release checks. The final review verifies the integrated result; it is not the first integration pass.
- Run the integrated trial and, when in scope, build or export and launch the actual package on the agreed target. Record the tested revision or artifact identity, the results and any required manual checks. Do not approve with required checks open. Reverify affected checks and obtain fresh approval if the reviewed result changes. Only then report **Game complete**.
- A no-target review can check and report blockers. Global approvals never approve unfinished specs. A pending or stale global approval on otherwise ready work means **ready for approval**.

## Changes, bugs and tuning

- Invalidate only results whose requirements, criteria or consumed contracts are affected. Follow the relevant dependency edges transitively and record a short reason. Started phases become stale, pending work stays pending, and applicability only changes with an approved design decision.
- An affected approved graybox invalidates approved graybox and final milestones. A refinement-only change can invalidate final approval while preserving graybox approval. Leave pending milestones pending. For scope changes, seek renewed discovery approval where needed. Preserve prior evidence and runtime files.
- For confirmed bugs or material implementation drift, reopen the affected phase with its executor and apply the same invalidation rules. Compare evidence on resume or during global review. A changed file prompts examination. Without a baseline, report that current conformity is unverified.
- For a parameter with approved bounds and playtest conditions, the executor can tune it on request or within explicit delegation. Match runtime and the canonical current value, recheck impacted criteria, reopen affected approvals where the earlier value was approved and obtain explicit acceptance of the final value and playtest. Changes to approved bounds, semantics or constraints go through change.
