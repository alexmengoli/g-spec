# g-spec

g-spec is a project-local Codex workflow for developing games from approved specifications. It includes seven Agent Skills, Markdown templates and optional local tools for asset review. It works with the game engine and project layout you choose during discovery.

## Install in a game project

Download `g-spec-vX.Y.Z.zip` from the **Assets** section of the latest GitHub Release and extract it. Run the installer from your game project root, using the path to the extracted installer. [Latest release](https://github.com/alexmengoli/g-spec/releases/latest)

### Windows PowerShell

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\g-spec-v1.0.0\install.ps1"
```

### macOS and Linux

```sh
sh "/path/to/g-spec-v1.0.0/install.sh"
```

To install from another directory, append `-Destination "C:\path\to\game"` on Windows or `"/path/to/game"` on Linux and macOS. Installation uses your existing shell and needs no administrator access. It installs the skills in `.agents/skills/` and shared resources in `.g-spec/framework/`, with the release tag recorded in `.g-spec/framework/VERSION`.

### Start a new game

Open the game root in Codex, start a fresh session, and enter **`$g-spec-init`** in chat with a short description of the game. Then use `$g-spec-discover` to turn the vision into specifications. [User guide](GUIDE.md)

## Update or remove

To update, extract the new release and run the installer against the same game root. Review any local edits to shipped files before confirming with `y`. The update replaces matching release files and preserves other files, including `specs/`, `.g-spec/vision.md`, assets, game code and unrelated skills. Reopen the Codex session to load the updated skills.

To remove g-spec, first save any local additions you want to keep from the installation folders. Delete `.g-spec/framework/` and the `g-spec-init`, `g-spec-discover`, `g-spec-graybox`, `g-spec-asset`, `g-spec-refine`, `g-spec-status` and `g-spec-change` folders inside `.agents/skills/`. Keep `specs/`, `.g-spec/vision.md`, assets and game code. You can remove g-spec rules from the root `AGENTS.md` separately.

## Tools and development

- The 3D tools use Blender to render views, inspect scene geometry, and export and reimport GLB or glTF. [3D tool guide](tools/asset-3d/README.md)
- The 2D tools use Python 3.11+ and Pillow to review raster images, inspect SVG and export PNG or SVG. [2D tool guide](tools/asset-2d/README.md)

Install the optional tool runtimes yourself when you need them. Run automated asset tests from a source checkout. The source also contains manual skill acceptance scenarios. [Skill scenarios](https://github.com/alexmengoli/g-spec/blob/main/tests/skill-scenarios.md)

## Publish a framework release

Commit and push the release changes, then create and push a stable SemVer tag on that commit. For the first release, use the following commands.

```sh
git tag -a v1.0.0 -m "g-spec v1.0.0"
git push origin refs/tags/v1.0.0
```

GitHub Actions validates the `vMAJOR.MINOR.PATCH` tag and runs the installer and asset-tool tests. After all checks pass, it publishes a GitHub Release with generated notes and attaches `g-spec-v1.0.0.zip`.
