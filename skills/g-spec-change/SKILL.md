---
name: g-spec-change
description: Propose edits, moves or removals to approved g-spec contracts and apply scoped phase and milestone invalidation after user approval.
---

# Change an approved contract

- Read repository instructions, the installed GUIDE on readiness and changes, and the vision. Resolve `$g-spec-change <spec>` literally and read the target contract. Ask for the intended delta if unclear.
- A violation of an existing requirement belongs to its executing skill. Approved-range tuning belongs to the executor. A new design choice, constraint or range belongs here.
- Read metadata of consumers and only the body sections needed to assess direct and transitive impacts. Account for each phase and implicit own design/graybox edges. Compare consumed portions of the contract before invalidating a dependent.
- If the proposal calls for a visual draft, follow the installed GUIDE's Visual draft variants section before drawing it.
- Propose the old and new requirements, criteria, dependencies and applicability. List affected phases, milestone consequences, invalidation reasons, required rechecks and scope preserved. For scope additions, coordinate discovery. For removal or rename, account for every reference, including in vision and review notes.
- Check proposed metadata and phase graph before writing. Wait for explicit approval of the delta. A declined proposal leaves the active contract, states and runtime intact. When needed, persist a clearly labeled pending proposal without editing approved requirements.
- On approval, update canonical contracts, recorded phase scopes and affected references. Keep pending work pending. Mark only affected started phases stale with short reasons and retain review evidence. Apply the GUIDE milestone rules. Design stays approved for the confirmed replacement, or returns to draft on explicit withdrawal.
- Keep edited bullets within the GUIDE's spec size rules. Link to supporting evidence.
- Verify document consistency, including no orphaned IDs after a rename or removal. Keep writes to specs and relevant vision entries. Preserve runtime and asset files.
- Report the applied changes and next action, usually the executor for a ready stale phase. Leave actual implementation to that invocation.
