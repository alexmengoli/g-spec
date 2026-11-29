---
name: g-spec-init
description: Onboard a new g-spec game project, save the original game vision, and create its minimal documentation.
---

# Initialize a g-spec project

- Locate the project root and check applicable repository instructions. Check that the seven manifests exist under `.agents/skills/` and GUIDE, templates and tool folders exist under `.g-spec/framework/`. Report missing installation files with their paths before using them.
- Read the installed GUIDE's command list. Present all seven skills and both optional tools in bullets, with syntax, purpose, typical order, the core prototype option, and its minimal example. Summarize in the user's language. Mention status throughout, change as needed, natural-language feedback and English spec bullets.
- For direct tool usage, point to the installed tool guides and the game root as the working directory. Save detailed runtime commands for the asset workflow.
- Use the original vision already supplied in this request or project. For a new project without a description, ask for roughly 10–20 lines and wait. Preserve their wording and language.
- Create `specs/` and `.g-spec/vision.md` only where missing. Fill the vision template with the original text and set `project_version` to the exact version in `.g-spec/framework/VERSION`.
- If root `AGENTS.md` is absent, copy its template. If present, identify the minimal missing rules and propose an additive patch. Apply it only after explicit agreement. Preserve existing text and settle conflicts with the user.
- On repeat invocation still show the onboarding. Preserve vision, specs and milestones. Report what exists and any pending merge discussion.
- For an existing vision, check the GUIDE's migration rule before editing project files.
- Scope writes to the initialization files. Skip game folders, runtime, dependency setup, Git initialization and commits. Blender and Pillow are optional.
- Verify the resulting paths, actual vision text and existing-file preservation. Suggest `$g-spec-discover` or `$g-spec-status` when resuming.
