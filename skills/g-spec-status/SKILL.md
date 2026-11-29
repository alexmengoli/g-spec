---
name: g-spec-status
description: Report a g-spec project's current milestone, progress, every spec, review queue, blockers and ready next actions.
---

# Report project status

`$g-spec-status` has no arguments. Keep this workflow strictly read-only, including on invalid input.

- Find the project root, follow applicable instructions and read the vision approvals. If missing, report uninitialized and suggest `$g-spec-init`.
- Compare the vision's `project_version` with `.g-spec/framework/VERSION`. If migration is pending, report both versions and point to the next prompt under `.g-spec/framework/migrations/` before suggesting write workflows.
- Enumerate all Markdown specs under `specs/`. Read their YAML front matter. Use the relevant GUIDE readiness and global review sections. Read body fragments only to understand required decisions, review evidence, applicability or a specific blocker.
- Verify required metadata, exact canonical IDs, duplicate IDs, allowed states, and executor/applicability consistency. Detect malformed entries, missing references, dependencies on N/A phases, self-dependencies and cycles at phase granularity. Include implicit design and own graybox edges. Identify erroneous files/nodes and suppress false readiness for affected results.
- For valid records, report design approved / valid specs, graybox completed / applicable graybox, and refinement completed / applicable refinement (including assets). Give each numerator, denominator and percentage, or N/A for zero denominator. Show invalid files separately and never claim completeness if records or dependencies cannot be verified.
- Display project name, current milestone and global approvals. Group all specs by area with ID and three states, plus main blocker or action. Include every ID even when a condensed table is needed. With no specs, report zero and suggest discovery.
- List pending reviews, decisions awaiting user input, and exact blocker IDs and phases. Show authorized prototype IDs and restrict early graybox recommendations to them. Include explicit gate exceptions only within their recorded scope.
- Report ready work and a concrete next command. Prefer game loop and founding contracts, with equivalent choices if relevant. For a start blocker suggest the command that resolves it without executing it.
- Use the global review requirements to distinguish incomplete from ready for approval and Game complete. Review readiness must be supported by available evidence. An absent approval remains absent even when all phase counters are complete.
- Report known/suspected drift using cheap existing evidence only. Without a baseline report current conformity unverified where relevant. Suggest the executor to investigate. Skip broad runtime inspection, asset scans, persistent reports, state repair and tool installation.
