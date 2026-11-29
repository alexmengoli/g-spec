<p align="center">
  <img src="assets/g-spec.svg" alt="g-spec" width="400">
</p>

# g-spec

**Turn a game idea into a playable prototype and refine it one approved spec at a time.**

g-spec is a spec-driven game development framework for developers who want to work with a coding agent while keeping control of gameplay, scope, and art direction. The agent interviews you about the game, turns your decisions into Markdown specs with acceptance criteria, and implements the specs you choose. You choose the engine and platform during discovery.

- **Test gameplay early.** Build a *graybox*, a playable prototype with simple shapes and placeholder art, so you can test the core loop before investing in final assets.
- **Pick up across sessions.** Decisions, dependencies, approvals, and test results live in the project. Ask your agent what’s ready, what’s blocked, and what needs your review.
- **Change direction with less rework.** When you revise an approved spec, the agent shows which results need to be revisited and reopens only the affected work after you approve the change.

[Quick start](#quick-start) · [Workflow](#workflow) · [User guide](GUIDE.md)

## Quick start

### 1. Install in your game folder

Run the command for your platform from your game folder. An empty folder is enough to start. The command downloads and installs the latest GitHub release. You’ll need a coding agent that can read and edit files and run commands in that folder.

**Windows (PowerShell)**

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/alexmengoli/g-spec/main/install.ps1)))
```

**macOS and Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/alexmengoli/g-spec/main/install.sh | sh
```

On macOS and Linux, the online command needs `curl` and `unzip`. You can review [install.ps1](https://github.com/alexmengoli/g-spec/blob/main/install.ps1) and [install.sh](https://github.com/alexmengoli/g-spec/blob/main/install.sh), or run the same installers [from a downloaded ZIP](#install-from-a-downloaded-zip).

### 2. Describe the game to your agent

Open the game folder in a fresh session with your coding agent. If it discovers skills in `.agents/skills/` and supports `$skill-name` syntax, enter `$g-spec-init` followed by a short description of your game. Otherwise, use your agent’s skill invocation syntax or ask it to read and follow `.agents/skills/g-spec-init/SKILL.md` before giving it the description.

```text
$g-spec-init
I want to make a top-down puzzle game about guiding a robot through a warehouse.
The player pushes crates onto switches to unlock the exit.
I want to playtest a single room and decide whether the game needs an undo button.
```

Then invoke `g-spec-discover`. For an early playtest, start with core discovery. The agent drafts only the specs needed for the playable loop. Once you approve that scope, it suggests a ready spec to implement, such as `$g-spec-graybox gameplay/crate-pushing`. Use `$g-spec-status` whenever you want to see the next available step.

## Workflow

Invoke these skills in chat using your agent’s syntax. You can also ask the agent to follow the corresponding `.agents/skills/g-spec-<name>/SKILL.md` and pass any arguments in your prompt. Replace `<spec>` with a spec ID such as `gameplay/crate-pushing`.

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

Before your first migration, note the installed version in `.g-spec/framework/VERSION`. To update, run the install command again from your game folder in an interactive terminal. Save local edits to shipped files before confirming with `y`.

For an initialized project, open a fresh session and apply each [migration prompt](migrations/README.md) in order. The vision's `project_version` records the last completed step. The installer updates the framework files and ships the prompts under `.g-spec/framework/migrations/`.

To uninstall, save any local additions you want to keep. Remove `.g-spec/framework/` and the seven skill folders named in the workflow table from `.agents/skills/` (folder names omit `$`). Keep `specs/`, `.g-spec/vision.md`, assets, and game code. Review the root `AGENTS.md` for g-spec rules you may want to remove.

## Install from a downloaded ZIP

Download `g-spec-vX.Y.Z.zip` from the **Assets** section of a [GitHub release](https://github.com/alexmengoli/g-spec/releases) or [build it from a checkout](#build-and-test-the-release-zip). Extract it, then run the appropriate command from your game folder using the path to the extracted installer.

**Windows (PowerShell)**

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\g-spec-vX.Y.Z\install.ps1"
```

**macOS and Linux**

```sh
sh "/path/to/g-spec-vX.Y.Z/install.sh"
```

To run from another folder, append `-Destination "C:\path\to\game"` on Windows or `"/path/to/game"` on macOS and Linux.

## Framework development

### Build and test the release ZIP

From a Git checkout of g-spec, run these commands with Python 3.11 or later. The build creates `g-spec-v1.1.0.zip` in the current folder. Follow the [ZIP installation steps](#install-from-a-downloaded-zip) to try the framework locally.

```sh
python .github/package_release.py v1.1.0
python tests/test_distribution.py g-spec-v1.1.0.zip
```

For changes to the skills, exercise the [manual acceptance scenarios](https://github.com/alexmengoli/g-spec/blob/main/tests/skill-scenarios.md). For asset-tool test commands, see the [2D guide](tools/asset-2d/README.md) and [3D guide](tools/asset-3d/README.md).

### Publish a framework release

Push a stable `vMAJOR.MINOR.PATCH` tag on the commit you want to release. For example, use the commands below for `v1.1.0` after pushing the commit.

```sh
git tag -a v1.1.0 -m "g-spec v1.1.0"
git push origin refs/tags/v1.1.0
```

GitHub Actions runs the installer tests on Windows, macOS, and Linux and the asset-tool tests on Linux. Once checks pass, it publishes the release with generated notes and attaches the versioned ZIP.

## Author

Alex Mengoli

## License

[MIT](LICENSE)
