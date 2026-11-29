---
name: g-spec-refine
description: Refine one grayboxed spec using approved assets, verify regressions, or run the final integrated g-spec review without a target.
---

# Refine a spec or review the final game

- Resolve the root and applicable instructions. Read vision and applicable readiness, review and change rules from the installed GUIDE.
- Without a target, check final readiness. If blocked, list missing approvals, open phases, unresolved decisions, unauthorized placeholders and release checks. Otherwise run the integrated test and agreed build/export. Present results and a manual checklist. Record `final_approval: approved` and evidence only after successful checks and explicit approval. Keep store publication outside this workflow.
- For a target, resolve the literal ID or exact path. Require `refinement_executor: refine`, readiness and applicable global gate or explicit exception. Direct asset specs or missing approved assets to `$g-spec-asset <spec>`; leave their work to that invocation.
- Read only relevant graybox contracts, final requirements, asset dependencies and art-direction samples. Ask about due deferred choices and record them before implementation. Route changes to approved mechanics/contracts through change. Check drift, bug and approved tuning cases through the GUIDE.
- Describe what presentation or approved final requirements will change and the behavior and interfaces to preserve. Set `refinement: in_progress` for implementation. Integrate only approved dependencies and in-scope presentation, feedback, animation, audio, layout or performance work.
- Verify final criteria and rerun relevant graybox checks. Where applicable check native import, pivots, collision, scale, camera, resolution and performance. Capture real screenshots and compare with approved samples where possible. Give manual review instructions for missing evidence.
- Summarize check results and open checks within the GUIDE's review length. Link to evidence.
- Move to `in_review` when ready. On resume, check existing evidence before rerunning.
- Mark `completed` only after criteria pass and the user approves the reviewed result.
- Apply eligible collective approvals to already reviewed refine results.
- Keep edits to target refinement, minimal integration and relevant notes or milestones. Suggest an appropriate next command without executing it.
