# Changelog

## Unreleased

## 1.4.0 — 2026-12-08

- Ask for variant count and guidance before sketching a visual draft. Default to four variants, including for 3D concepts. Model only the approved direction.
- Ship [the 1.3.0 to 1.4.0 migration](migrations/v1.3.0-to-v1.4.0.md).

## 1.3.0 — 2026-12-03

- Present each spec’s design, graybox test, and refinement scope for explicit confirmation before design approval.
- Record why a phase is inapplicable and keep partial scope confirmations available when review resumes.
- Ship [the 1.2.1 to 1.3.0 migration](migrations/v1.2.1-to-v1.3.0.md).

## 1.2.1 — 2026-12-01

- Integrate delivered assets into eligible game consumers without waiting for unrelated refinement.
- Publish asset files with destination permissions and check that delivered files intended for Git are readable.
- Fix Windows asset path validation on newer Python versions.
- Smoke-test the agreed release build and tie final approval to the verified result.
- Ship [the 1.2.0 to 1.2.1 migration](migrations/v1.2.0-to-v1.2.1.md).

## 1.2.0 — 2026-12-01

- Add a live terminal dashboard that groups specs by folder and shows filenames, titles, and phase states.
- Ship the dashboard as dependency-free PowerShell and POSIX shell scripts.
- Ship [the 1.1.0 to 1.2.0 migration](migrations/v1.1.0-to-v1.2.0.md).

## 1.1.0 — 2026-11-29

- Start discovery with the smallest playable loop and defer later work.
- Keep specs short and link review evidence instead of repeating it.
- Give shared playable layouts a clear owner and build placeholders in graybox.
- Ship [the 1.0.0 to 1.1.0 migration](migrations/v1.0.0-to-v1.1.0.md).
- Track project migration separately from the installed framework version.

## [1.0.0](https://github.com/alexmengoli/g-spec/releases/tag/v1.0.0) — 2026-11-29

- Released seven skills covering project setup, discovery, grayboxing, asset production, refinement, status, and changes to approved specs.
- Included Markdown templates for the game vision, specs, and agent instructions.
- Included optional 2D asset tools for raster previews and SVG inspection and export, plus Blender tools for rendering, inspection, and glTF and GLB export.
- Published a versioned ZIP with PowerShell and shell installers. Updates prompt before replacing shipped files and preserve project data and unrelated skills.
