# asset-3d

Author assets directly with Blender Python. This toolset renders, inspects and exports the resulting `.blend`. The baseline is Blender 4.5 LTS or 5.0 with the built-in glTF importer/exporter. Use background mode without personal startup configuration or source auto-execution. Inspect authoring scripts before executing them. Blender runs them with the process's privileges.

## Example from the source repository

Open [the crate sketch](examples/crate-sketch.svg) to review shape and dimensions. The commands below demonstrate the technical flow. In a game, accept the sketch before authoring and use the accepted checkpoint for final delivery.

PowerShell

```powershell
$assetBlender = 'blender' # Or the full path to blender.exe
$assetTools = 'tools/asset-3d'
& $assetBlender -b --factory-startup --disable-autoexec --python-exit-code 1 --python "$assetTools/examples/build_model.py" -- 'candidate/model.blend'
& $assetBlender -b --factory-startup --disable-autoexec 'candidate/model.blend' --python-exit-code 1 --python "$assetTools/render.py" -- --out-dir 'candidate/views'
& $assetBlender -b --factory-startup --disable-autoexec 'candidate/model.blend' --python-exit-code 1 --python "$assetTools/inspect.py" -- --report 'candidate/inspection.json'
& $assetBlender -b --factory-startup --disable-autoexec 'candidate/model.blend' --python-exit-code 1 --python "$assetTools/export.py" -- --output 'delivery/model.glb' --report 'delivery/round-trip.json'
```

macOS and Linux

```sh
asset_blender=blender  # Or the full path to the Blender binary
asset_tools=tools/asset-3d
"$asset_blender" -b --factory-startup --disable-autoexec --python-exit-code 1 --python "$asset_tools/examples/build_model.py" -- candidate/model.blend
"$asset_blender" -b --factory-startup --disable-autoexec candidate/model.blend --python-exit-code 1 --python "$asset_tools/render.py" -- --out-dir candidate/views
"$asset_blender" -b --factory-startup --disable-autoexec candidate/model.blend --python-exit-code 1 --python "$asset_tools/inspect.py" -- --report candidate/inspection.json
"$asset_blender" -b --factory-startup --disable-autoexec candidate/model.blend --python-exit-code 1 --python "$asset_tools/export.py" -- --output delivery/model.glb --report delivery/round-trip.json
```

Use `.g-spec/framework/tools/asset-3d` for the tools path in the installed layout. Find Blender on PATH or use its installed executable. Blender's macOS app bundle typically contains it at `/Applications/Blender.app/Contents/MacOS/Blender`. Pass paths containing spaces as single quoted arguments. For a revision, load the accepted candidate and run `examples/revise_model.py` after `--python` with a new positional output path after `--`. Keep both checkpoint sources and the revision script.

## CLI and scene contract

Run from the project root. All options follow Blender's `--`. Use `--help` there for script options. Outputs must be new and within the working directory. An existing `--output-root DIR` can further restrict writes. Relative paths start at the working directory. Output links and parent traversal are rejected. Verified files are published without overwriting and use the destination directory's normal file permissions. Source size limit is 1 GiB. Preserve editable source and keep textures packed or portable.

- `render.py --out-dir NEW_DIR` renders actual candidate geometry using temporary Workbench studio lights. Choose square `--resolution` from 64 to 2048 and any of `--views perspective isometric front side top`. It derives framing from measured geometry by default. Reuse `--framing-size UNITS --framing-center X Y Z` across revisions for fixed framing. Workbench previews show geometry and material display colors. Use the project's rendering workflow for final shader or lighting checks.
- `inspect.py --report NEW_JSON` measures visual, collision and preview groups separately. It reports evaluated surface triangles and world AABBs and records object names, hierarchy, transforms, pivots, materials and empty markers. The source scene's declared units determine meters in the report. Realize geometry-node instances before measuring them.
- `export.py --output MODEL.glb [--collision-output PROXY.glb] [--report NEW_JSON]` stages a visual export and optionally a separate collision proxy. A visual `.gltf` path exports the JSON plus its sidecars. The export checks each file in a new Blender scene, comparing bounds, triangle and object counts, transforms, pivots, hierarchy, markers, material names and measurable Principled settings. Set `--tolerance` in meters and `--transform-tolerance` for the linear transform. Verify texture appearance and engine import separately when required.

Use disjoint `ASSET`, `COLLISION` and `PREVIEW` collections (children included). Use `--collection NAME` for a different visual collection. The exporter includes mesh and empty objects plus necessary empty ancestors. Bake other geometry to meshes in a separate approved source if needed. Cameras and lights are excluded. It uses Blender's glTF axis conversion. Use one Blender unit per meter, Z up, X width and Y depth for export. Establish forward direction and attachment conventions in the asset spec.

## Tests

Run from a source checkout under Python 3.11+. Set `BLENDER_BIN` to the full path when Blender is not on PATH. The integration suite was exercised on Windows with Blender 5.0.0.

```powershell
$env:BLENDER_BIN = 'C:/Program Files/Blender Foundation/Blender 5.0/blender.exe'
python -m unittest discover -s tools/asset-3d/tests
```

```sh
BLENDER_BIN=/path/to/blender python3 -m unittest discover -s tools/asset-3d/tests
```

The suite reports Blender integration cases as skipped if the executable is unavailable. Its path and missing-runtime tests run independently.
