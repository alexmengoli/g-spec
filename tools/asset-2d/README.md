# asset-2d

Use direct Pillow scripts or SVG for authoring. These utilities preview, measure and stage delivery. Use an isolated Python 3.11+ environment. The tests were exercised on Windows with Python 3.11.13 and the Pillow version pinned in [requirements.txt](requirements.txt).

Windows PowerShell

```powershell
python -m venv .venv
$assetPython = '.\.venv\Scripts\python.exe'
$assetTools = 'tools/asset-2d'
& $assetPython -m pip install -r "$assetTools/requirements.txt"
& $assetPython "$assetTools/examples/build_icon.py" --output 'candidate/icon.png'
& $assetPython "$assetTools/preview.py" --input 'candidate/icon.png' --out-dir 'candidate/views'
& $assetPython "$assetTools/inspect.py" --input 'candidate/icon.png' --report 'candidate/inspection.json'
& $assetPython "$assetTools/export.py" --input 'candidate/icon.png' --output 'delivery/icon.png'
```

macOS and Linux

```sh
python3 -m venv .venv
asset_python=.venv/bin/python
asset_tools=tools/asset-2d
"$asset_python" -m pip install -r "$asset_tools/requirements.txt"
"$asset_python" "$asset_tools/examples/build_icon.py" --output candidate/icon.png
"$asset_python" "$asset_tools/preview.py" --input candidate/icon.png --out-dir candidate/views
"$asset_python" "$asset_tools/inspect.py" --input candidate/icon.png --report candidate/inspection.json
"$asset_python" "$asset_tools/export.py" --input candidate/icon.png --output delivery/icon.png
```

In an installed project, set the tools path to `.g-spec/framework/tools/asset-2d`. The sequence above demonstrates a fixture. For a real asset, review the candidate and obtain explicit final delivery authorization before exporting from the accepted checkpoint.

From a source checkout, run `python -m unittest discover -s tools/asset-2d/tests` with the virtual environment's Python.

## Commands

Run from the project root. Use `--help` on each script for arguments. Outputs must be new and under the working directory. Use `--output-root DIR` to restrict writes to an existing child directory. Relative arguments are relative to the working directory. Parent traversal and redirected output paths are rejected. Verified files are published without overwriting and use the destination directory's normal file permissions.

- `preview.py --input IMAGE --out-dir NEW_DIR [--size 512] [--atlas frames.json]` writes a PNG preview. The size sets the longest side (32–2048 pixels). Transparent rasters have checkerboard, light and dark views. Frame atlases and multi-frame rasters produce labeled contact sheets. Validated SVGs get a viewer path. Open it for visual review or rasterize with an authorized renderer when required. Pillow has no SVG renderer.
- `inspect.py --input FILE --report NEW_JSON` reports decoded format, dimensions, mode, alpha channel, transparency metadata, effective transparency, visible alpha bounds and frame count. Bounds use exclusive right and bottom edges. A fully transparent frame has null bounds. For UTF-8 SVG, it checks the root, dimensions and viewBox and flags active content and external references without loading them. A static check is only technical evidence.
- `export.py --input ACCEPTED --output NEW_FILE` delivers a lossless PNG copy, converts a supported single raster to PNG, or copies a checked SVG. Use `--crop L T R B`, `--resize W H` and `--pad L T R B` for explicit processing in that order. Resizing uses Lanczos and requires `--allow-stretch` to change proportions. Padding is transparent. CMYK converts to RGB. Review output when a transform or conversion changes presentation.

Raster inputs are limited to 128 MiB, an 8192-pixel side, 32 Mi pixels per image, 256 frames and 64 Mi decoded frame pixels. SVG input is limited to 2 MiB and simple static content. Inline styles, active SVG content and external resources are rejected. Atlas metadata is limited to 1 MiB.

## Sprite sheet example

Build `idle.png` and `selected.png` as distinct 64×64 PNGs with the icon script or with your own direct authoring code. The example preserves pixel sizes and input order and leaves transparent 2-pixel gutters. It fits at most eight frames, four per row. Each file stem becomes the frame ID and must be unique. `frames.json` records pixel coordinates, cell sizes and sheet size.

```text
python tools/asset-2d/examples/build_sheet.py --frames idle.png selected.png --output candidate/sheet.png --metadata candidate/frames.json
python tools/asset-2d/preview.py --input candidate/sheet.png --atlas candidate/frames.json --out-dir candidate/contact
```

`examples/gem.svg` is the vector fixture. Validate it with inspect and deliver it with export. Preserve the original authoring script, editable SVG, or sourced artwork and the provenance needed to reproduce or revise it.
