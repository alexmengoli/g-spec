# g-spec

g-spec is a project-local Codex workflow for developing games from approved specifications. It includes seven Agent Skills, Markdown templates and optional local tools for asset review. It works with the game engine and project layout you choose during discovery.

## Install in a game project

Get a local copy of this repository. Run one of the following blocks from the game project root, with `g-spec` beside the game project. Adjust the source path if needed. The copy stops if a g-spec destination already exists. Existing third-party skills can stay in `.agents/skills/`.

### Windows PowerShell

```powershell
$frameworkSource = Resolve-Path -LiteralPath '../g-spec'
$skillFolders = Get-ChildItem -LiteralPath (Join-Path $frameworkSource 'skills') -Directory
$installPaths = @('.g-spec/framework') + @($skillFolders | ForEach-Object { ".agents/skills/$($_.Name)" })
foreach ($installPath in $installPaths) {
    if (Test-Path -LiteralPath $installPath) { throw "Installation path already exists: $installPath" }
}
New-Item -ItemType Directory -Force '.agents/skills', '.g-spec/framework' | Out-Null
foreach ($skillFolder in $skillFolders) {
    Copy-Item -LiteralPath $skillFolder.FullName -Destination '.agents/skills' -Recurse -ErrorAction Stop
}
foreach ($frameworkItem in 'GUIDE.md', 'templates', 'tools') {
    Copy-Item -LiteralPath (Join-Path $frameworkSource $frameworkItem) -Destination '.g-spec/framework' -Recurse -ErrorAction Stop
}
```

### macOS and Linux

```sh
(
  set -eu
  framework_source=../g-spec
  test -f "$framework_source/GUIDE.md"
  for skill_dir in "$framework_source"/skills/g-spec-*; do
    test -f "$skill_dir/SKILL.md"
    target=".agents/skills/${skill_dir##*/}"
    if [ -e "$target" ] || [ -L "$target" ]; then
      printf 'Installation path already exists: %s\n' "$target" >&2
      exit 1
    fi
  done
  if [ -e .g-spec/framework ] || [ -L .g-spec/framework ]; then
    printf 'Installation path already exists: .g-spec/framework\n' >&2
    exit 1
  fi
  mkdir -p .agents/skills .g-spec/framework
  cp -R "$framework_source"/skills/g-spec-* .agents/skills/
  cp -R "$framework_source/GUIDE.md" "$framework_source/templates" "$framework_source/tools" .g-spec/framework/
)
```

Open the game root in Codex. Look for `g-spec-init` in the skill picker (type `$` or use `/skills` in Codex CLI). Reopen the session if the new skills do not appear. Enter **`$g-spec-init` in Codex chat** and describe the game. The skill will save the vision and guide you to `$g-spec-discover`. [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

The source layout in this repository is `skills/` for authoring. Codex discovers the copied manifests and references from `.agents/skills/` in the game project. Their shared materials are under `.g-spec/framework/`. Read [GUIDE.md](GUIDE.md) for the full workflow.

## Update or remove

For an update, compare your installed skill folders and framework files with the incoming version. Review local edits and confirm any replacement before copying. Replace only the seven g-spec folders and `.g-spec/framework/`, and refresh the Codex session. Leave game data under `specs/`, `.g-spec/vision.md` and any asset working directory in place.

To uninstall, remove only the seven installed g-spec skill folders and `.g-spec/framework/` after preserving any local edits you need. Keep game files, vision and specs. Review the root `AGENTS.md` separately and remove its g-spec rules only if you choose.

## Tools and development

- [asset-3d](tools/asset-3d/README.md) uses Blender in background mode. It renders views, inspects scene geometry and exports and reimports GLB or glTF.
- [asset-2d](tools/asset-2d/README.md) uses Python 3.11+ and Pillow. It reviews raster files, inspects static SVG and exports PNG/SVG. Examples include direct Pillow authoring and a small sprite atlas.
- The [skill acceptance scenarios](tests/skill-scenarios.md) cover onboarding, approvals, phase dependencies, review and resuming across sessions.

Neither optional tool is needed to initialize, design or report status. Install a runtime only for the pipeline you intend to use. Tool READMEs include setup, examples and test commands.
