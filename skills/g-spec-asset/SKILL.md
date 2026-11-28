---
name: g-spec-asset
description: Produce one approved g-spec asset through brief, visual sketch, isolated candidates, technical checks, checkpoint review and final delivery.
---

# Produce an asset

- Find the project root and applicable instructions. Read the target, required contracts, vision, relevant GUIDE sections and applicable approved visual samples. Resolve the literal ID or path. Require `refinement_executor: asset` and refinement readiness, including the global gate or a scoped exception recorded in vision.
- Resolve open decisions with a brief in the spec. Cover purpose/view, silhouette, palette, references, format and approved destination. For 3D include dimensions/units, orientation, scale, origin/pivot, hierarchy, motion/attachments, material, collision roles, geometry budget and review angles. For 2D include pixel dimensions, safe area, proportions, alpha, compression, variants and atlas layout if used. Record explicit delegation and imported source, author, license and terms. Route approved requirement changes through change.
- Select a real pipeline. Read only its installed factory README when using Blender or Pillow/SVG. Inspect direct authoring code before running it. When the tool or format is unavailable, report the concrete limitation and offer a real source/manual workflow. External tools and downloads need authorization.

## Sketch and candidate

- Start `in_progress` and create a quick visible sketch for new visual work before building. Show key dimensions, shape and choices. Label it a sketch. Record its path and set `in_review` while awaiting explicit go-ahead. On rejection revise the sketch. For nonvisual work or a technical conversion record the reason this step is N/A.
- Use approved sketch and brief, or the current approved checkpoint for revisions. Request a new sketch approval when visual direction changes. Create a new working directory for each candidate under an agreed persistent project path such as `.g-spec/assets-work/<spec-id>/`. Keep approved and pending outputs distinct.
- Set `in_progress`. Author in direct Blender Python, Pillow, SVG or a documented source pipeline. Preserve editable source, execution instructions, input provenance and dependencies.
- Measure the actual candidate against the criteria. Produce real previews and reports. Compare with the sketch or accepted checkpoint in matching views, noting limits. For coherent sets, show a labeled contact sheet and per-item checks. Correct technical violations before requesting visual acceptance. When images cannot be displayed, give a path for manual review and leave it open.
- Set `in_review` and ask for a checkpoint decision. Accepting it establishes the next iteration's base. A rejected candidate never replaces that base. If no checkpoint exists, restart from approved brief/sketch. Clarify which pending changes to keep when feedback is ambiguous.

## Resume and delivery

- Record sketch approval, accepted checkpoint, pending candidate, related scripts, inputs, previews and reports, feedback and decision currently pending under Implementation and review. Reopen these exact artifacts on resume and check existence and evidence. Ask which version to recover if the base is uncertain.
- On another iteration return to `in_progress` and start from the accepted source, such as the approved `.blend`. Preserve rejected and accepted files until any authorized cleanup. Follow the GUIDE for bugs, changes, tuning and evidence invalidation.
- Require explicit final delivery authorization for the accepted candidate. The same response may accept and authorize delivery if both decisions are explicit. Eligible collective approvals identify each already presented candidate and decision individually.
- Reopen the accepted source and stage export from that state. Independently check the exported artifact, all required metrics and any required engine import. If a relevant attribute changed or a check fails, withhold promotion and completion, fix the issue and review the corrected file.
- Promote only verified artifacts to approved destinations. Preserve previous runtime versions during review and retain reproducible source. Record origin, runtime version, actual technical evidence and approval, and mark `completed` only at successful delivery.
- Update approved sample references in the existing art-direction spec when applicable. Asset scope ends at delivery or explicitly scoped import. Suggest ready consumer specs for integration.
- Keep accepted sketch, source, required inputs/scripts, necessary reports and current/pending checkpoints. Propose optional cleanup and obtain authorization for identified outputs or a clear policy. Confirm the retained source is still reproducible before cleanup. Update notes for removed files. Change ignore rules only with authorization.
