# g-spec

**Turn a game idea into a playable prototype and refine it with Codex, one approved spec at a time.**

g-spec is a spec-driven game development framework for developers who want to use Codex while keeping control of gameplay, scope, and art direction. Codex interviews you about the game, turns your decisions into Markdown specs with acceptance criteria, and implements the specs you choose. You choose the engine and platform during discovery.

- **Test gameplay early.** Build a *graybox*, a playable prototype with simple shapes and placeholder art, so you can test the core loop before investing in final assets.
- **Pick up across sessions.** Decisions, dependencies, approvals, and test results live in the project. Ask Codex what’s ready, what’s blocked, and what needs your review.
- **Change direction with less rework.** When you revise an approved spec, Codex shows which results need to be revisited and reopens only the affected work after you approve the change.

[Quick start](#quick-start) · [Workflow](#workflow) · [User guide](GUIDE.md)

## Quick start

### 1. Install in your game folder

You need Codex and a local game folder. An empty folder is enough to start. The installer uses PowerShell on Windows and `sh` on macOS or Linux.

Download `g-spec-vX.Y.Z.zip` from the **Assets** section of the latest GitHub release and extract it. If a release is unavailable, you can [build the ZIP from a checkout](#build-and-test-the-release-zip). [GitHub Releases](https://github.com/alexmengoli/g-spec/releases)

Run the command for your platform from the game folder, replacing the installer path with the one you extracted.

**Windows (PowerShell)**

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\g-spec-vX.Y.Z\install.ps1"
```

**macOS and Linux**

```sh
sh "/path/to/g-spec-vX.Y.Z/install.sh"
```

To run from another folder, append `-Destination "C:\path\to\game"` on Windows or `"/path/to/game"` on macOS and Linux.

### 2. Describe the game in Codex

Open the game folder in a fresh Codex session. In chat, enter `$g-spec-init` followed by a short description of your game.

```text
$g-spec-init
I want to make a top-down puzzle game about guiding a robot through a warehouse.
The player pushes crates onto switches to unlock the exit.
I want to playtest a single room and decide whether the game needs an undo button.
```

Then enter `$g-spec-discover` in chat. Codex asks about the rules, controls, and technical choices, then drafts specs for you to review. Choose the core prototype option if you want to playtest a small loop before finishing discovery. Once you approve that scope, Codex suggests a ready spec to implement, such as `$g-spec-graybox gameplay/crate-pushing`. Use `$g-spec-status` whenever you want to see the next available step.

## Workflow

Run these commands in Codex chat. Replace `<spec>` with a spec ID such as `gameplay/crate-pushing`.

| Command | What it does |
| --- | --- |
| `$g-spec-init` | Save the original game vision and set up the project’s documentation. |
| `$g-spec-discover` | Turn design decisions into specs with dependencies and acceptance criteria for your approval. |
| `$g-spec-graybox <spec>` | Build and test one approved feature with placeholders. Run without a spec to review the integrated prototype before moving to final production. |
| `$g-spec-asset <spec>` | Produce one approved asset through sketch, technical checks, visual review, and delivery. |
| `$g-spec-refine <spec>` | Finish one spec’s requirements and check for gameplay regressions. Run without a spec for the final integrated review. |
| `$g-spec-status` | See progress, pending reviews, blockers, and ready work. |
| `$g-spec-change <spec>` | Propose a change to an approved spec and review its impact before applying it. |

In the standard workflow, you approve the integrated graybox before producing final assets and refining the game. The user guide covers approvals, exceptions, and how to resume work. [User guide](GUIDE.md)

The installer puts the skills in `.agents/skills/` and shared resources in `.g-spec/framework/`, with the installed version recorded in `.g-spec/framework/VERSION`. Initialization saves the original vision in `.g-spec/vision.md` and prepares `specs/`, where discovery and implementation record requirements, decisions, and review evidence.

## Optional asset tools

- **2D tools** preview raster images, inspect SVG, and export PNG or SVG with Python 3.11+ and Pillow. [2D tool guide](tools/asset-2d/README.md)
- **3D tools** render and inspect Blender models, then export and verify GLB or glTF. [3D tool guide](tools/asset-3d/README.md)

## Update or uninstall

To update, extract the new release and run its installer against the same game folder. Save any local edits to shipped files before confirming with `y`. The installer replaces matching release files and preserves game code, assets, specs, the vision, and unrelated skills. Open a fresh Codex session to load the updated skills.

To uninstall, save any local additions you want to keep. Remove `.g-spec/framework/` and the seven skill folders named in the workflow table from `.agents/skills/` (folder names omit `$`). Keep `specs/`, `.g-spec/vision.md`, assets, and game code. Review the root `AGENTS.md` for g-spec rules you may want to remove.

## Framework development

### Build and test the release ZIP

From a Git checkout of g-spec, run these commands with Python 3.11 or later. The build creates `g-spec-v1.0.0.zip` in the current folder. Extract it and follow the [installation steps](#1-install-in-your-game-folder) to try the framework locally.

```sh
python .github/package_release.py v1.0.0
python tests/test_distribution.py g-spec-v1.0.0.zip
```

For changes to the skills, exercise the [manual acceptance scenarios](https://github.com/alexmengoli/g-spec/blob/main/tests/skill-scenarios.md). For asset-tool test commands, see the [2D guide](tools/asset-2d/README.md) and [3D guide](tools/asset-3d/README.md).

### Publish a framework release

Push a stable `vMAJOR.MINOR.PATCH` tag on the commit you want to release. For example, use the commands below for `v1.0.0` after pushing the commit.

```sh
git tag -a v1.0.0 -m "g-spec v1.0.0"
git push origin refs/tags/v1.0.0
```

GitHub Actions runs the installer tests on Windows, macOS, and Linux and the asset-tool tests on Linux. Once checks pass, it publishes the release with generated notes and attaches the versioned ZIP.

## License

[MIT](LICENSE)
