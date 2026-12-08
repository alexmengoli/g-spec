# Migrate a g-spec project

1. Read the last completed `project_version` in `.g-spec/vision.md`.
2. Open the prompt whose `From` version matches it and give it to the agent at the game root.
3. After the step verifies successfully, read the new `project_version` and repeat if needed.

The original v1.0.0 template has no `project_version`. Use the version you recorded before updating, or confirm the source version from the project's history. If the source is uncertain, resolve it before applying a prompt.

`.g-spec/framework/VERSION` identifies the installed files. `project_version` identifies the last completed project migration. You can install the latest framework first and then run each project migration in order. Only a verified migration advances `project_version`.

## Available prompts

- [v1.0.0 → v1.1.0](v1.0.0-to-v1.1.0.md)
- [v1.1.0 → v1.2.0](v1.1.0-to-v1.2.0.md)
- [v1.2.0 → v1.2.1](v1.2.0-to-v1.2.1.md)
- [v1.2.1 → v1.3.0](v1.2.1-to-v1.3.0.md)
- [v1.3.0 → v1.4.0](v1.3.0-to-v1.4.0.md)

## Add a release

Add one `v<from>-to-v<to>.md` prompt from the preceding release, even when only the project version needs updating. Keep every earlier prompt in the release. Each prompt checks its exact source version and verifies the migration before recording its own target version. Apply and verify each step before starting the next.
