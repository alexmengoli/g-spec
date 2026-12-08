---
name: g-spec-asset
description: Produce one approved g-spec asset through brief, visual sketch, isolated candidates, technical checks, checkpoint review and final delivery.
---

# Produce an asset

- Find the project root and applicable instructions. Read the target, required contracts, vision, relevant GUIDE sections and applicable approved visual samples. Resolve the literal ID or path. Require `refinement_executor: asset` and refinement readiness, including the global gate or a scoped exception recorded in vision.
- Use the GUIDE's spec size rules. Record only choices that affect this asset's acceptance.
- Capture relevant visual, technical and delivery constraints. Link to shared conventions.
- Record delegated choices and source licenses when applicable. Route approved edits through change.
- Select a real pipeline. Read only its installed factory README when using Blender or Pillow/SVG. Inspect direct authoring code before running it. When the tool or format is unavailable, report the concrete limitation and offer a real source/manual workflow. External tools and downloads need authorization.

## Sketch and candidate

- Before drawing the initial or revised sketch, follow the installed GUIDE's Visual draft variants section. For nonvisual work or a technical conversion record why sketching is N/A.
- Start `in_progress` and create the agreed visible sketches before building. Show key dimensions, shape and choices. Label the sketches, record their paths and set `in_review` while awaiting explicit approval of the selected direction. Revise the sketches on rejection.
- Use the approved sketch and brief, or the current approved checkpoint for candidate revisions. Return to sketch review when visual direction changes. Create a new working directory for each candidate under an agreed persistent project path such as `.g-spec/assets-work/<spec-id>/`. Keep approved and pending outputs distinct.
- Set `in_progress`. Author in direct Blender Python, Pillow, SVG or a documented source pipeline. Preserve editable source, execution instructions, input provenance and dependencies.
- Measure the actual candidate against the criteria. Produce real previews and reports. Compare with the sketch or accepted checkpoint in matching views, noting limits. For coherent sets, show a labeled contact sheet and per-item checks. Correct technical violations before requesting visual acceptance. When images cannot be displayed, give a path for manual review and leave it open.
- Set `in_review` and ask for a checkpoint decision. Accepting it establishes the next iteration's base. A rejected candidate never replaces that base. If no checkpoint exists, restart from approved brief/sketch. Clarify which pending changes to keep when feedback is ambiguous.

## Resume and delivery

- Keep a short review summary with the accepted base, pending candidate and open decision.
- Link to approvals, source and evidence. Reopen those artifacts on resume.
- Ask which version to recover if the base is uncertain.
- On another iteration return to `in_progress` and start from the accepted source, such as the approved `.blend`. Preserve rejected and accepted files until any authorized cleanup. Follow the GUIDE for bugs, changes, tuning and evidence invalidation.
- Before delivery approval, identify declared runtime consumers and show the proposed minimal in-game swaps and checks. Include eligible swaps in the approval scope unless the user requests delivery only. Do not edit runtime outside that scope.
- Require explicit final delivery authorization for the accepted candidate. The same response may accept and authorize delivery if both decisions are explicit. Eligible collective approvals identify each already presented candidate and decision individually.
- Reopen the accepted source and stage export from that state. Independently check the exported artifact, all required metrics and any required engine import. If a relevant attribute changed or a check fails, withhold promotion and completion, fix the issue and review the corrected file.
- Promote only verified artifacts to approved destinations. Reopen the actual delivered files from their project paths, including required sidecars and retained source. For files intended for Git, run `git hash-object --no-filters -- <path>` in the same workspace without staging. If access fails, report the exact path and error and withhold completion. Do not widen permissions or request elevation as a workaround.
- Preserve previous runtime versions during review and retain reproducible source. Record origin, runtime version, actual technical evidence and approval, and mark `completed` only at successful delivery. Update approved samples in the existing art-direction spec when applicable.
- In the same invocation, integrate the delivered version into each authorized eligible consumer using the GUIDE's incremental integration rules. Verify native import, actual use in game and affected gameplay checks. Preserve the previous working runtime if a swap cannot be verified. Record each result or exact blocker and suggest the next action. Do not complete consumer refinement here.
- Keep accepted sketch, source, required inputs/scripts, necessary reports and current/pending checkpoints. Propose optional cleanup and obtain authorization for identified outputs or a clear policy. Confirm the retained source is still reproducible before cleanup. Update notes for removed files. Change ignore rules only with authorization.
