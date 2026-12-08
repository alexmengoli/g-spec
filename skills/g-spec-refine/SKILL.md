---
name: g-spec-refine
description: Refine one grayboxed spec using approved assets, verify regressions, or run the final integrated g-spec review without a target.
---

# Refine a spec or review the final game

- Resolve the root and applicable instructions. Read vision and applicable readiness, review and change rules from the installed GUIDE.
- Without a target, check final readiness. If blocked, list missing approvals, open phases, unresolved decisions, unverified integrations, unauthorized placeholders and release checks. Otherwise test the integrated game and build/export when agreed. Smoke-test the actual packaged build when in scope. Present results for the identified revision or build and keep required manual checks open until confirmed. Record `final_approval: approved` only after all required checks pass and explicit approval of that result. Keep store publication outside this workflow.
- For a target, resolve the literal ID or exact path. Require `refinement_executor: refine`, readiness and applicable global gate or explicit exception. Direct asset specs or missing approved assets to `$g-spec-asset <spec>`; leave their work to that invocation.
- Read only relevant graybox contracts, final requirements, asset dependencies and art-direction samples. Ask about due deferred choices and record them before implementation. Route changes to approved mechanics/contracts through change. Check drift, bug and approved tuning cases through the GUIDE.
- If refinement calls for a visual draft, such as a HUD or menu mockup, follow the installed GUIDE's Visual draft variants section before drawing it.
- Describe what presentation or approved final requirements will change and the behavior and interfaces to preserve. Set `refinement: in_progress` for implementation. Keep verified asset integrations that already match the delivered version. Integrate any remaining approved dependencies now and verify them in game, without waiting for unrelated specs or the final review.
- Verify final criteria and rerun relevant graybox checks. Where applicable check native import, pivots, collision, scale, camera, resolution and performance. Capture real screenshots and compare with approved samples where possible. Give manual review instructions for missing evidence.
- Summarize check results and open checks within the GUIDE's review length. Link to evidence.
- Move to `in_review` when ready. On resume, check existing evidence before rerunning.
- Mark `completed` only after criteria pass and the user approves the reviewed result.
- Apply eligible collective approvals to already reviewed refine results.
- Keep edits to target refinement, minimal integration and relevant notes or milestones. Suggest an appropriate next command without executing it.
