"""Export and independently reimport a selected Blender collection before delivery."""

from contextlib import ExitStack
import json
import math
from pathlib import Path, PureWindowsPath
import sys
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _blend import (arguments, bpy, cli, compare_measurements, export_objects,
                    loaded_source, measure, require_geometry, roles, scale_meters)
from _asset_paths import add_output_root, output_path, publish_files, report_for, run_cli, stage_for

parser = cli(__doc__)
parser.add_argument("--collection", default="ASSET")
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--collision-output", type=Path, help="Optional separate COLLISION GLB")
parser.add_argument("--report", type=Path, help="Optional round-trip JSON report")
parser.add_argument("--tolerance", type=float, default=1e-4, help="Absolute tolerance in meters")
parser.add_argument("--transform-tolerance", type=float, default=1e-4)
add_output_root(parser)


def safe_sidecar_name(name):
    if (not name or name in {".", ".."} or name.endswith((".", " ")) or PureWindowsPath(name).is_reserved()
            or any(char in '/\\<>:"|?*' or ord(char) < 32 for char in name)):
        raise ValueError(f"Unsafe glTF sidecar name: {name!r}. Rename the texture or export GLB.")


def check_sidecars(staged):
    document = json.loads(staged.read_text(encoding="utf-8"))
    for entry in document.get("buffers", []) + document.get("images", []):
        if "uri" not in entry:
            continue
        name = unquote(entry["uri"])
        safe_sidecar_name(name)
        if not (staged.parent / name).is_file():
            raise ValueError(f"Missing staged glTF sidecar: {name}")


def export(staged, selected):
    separate = staged.suffix.lower() == ".gltf"
    if separate:
        for image in bpy.data.images:
            safe_sidecar_name(image.name)
            if image.filepath:
                safe_sidecar_name(Path(bpy.path.native_pathsep(image.filepath)).name)
    for obj in bpy.context.view_layer.objects:
        obj.select_set(False)
    for obj in selected:
        if bpy.context.view_layer.objects.get(obj.name) is None:
            raise ValueError(f"Object is excluded from the active view layer: {obj.name}")
        obj.hide_select = False
        obj.select_set(True)
        if not obj.select_get():
            raise ValueError(f"Unable to select {obj.name} for export.")
    result = bpy.ops.export_scene.gltf(
        filepath=str(staged),
        export_format="GLTF_SEPARATE" if separate else "GLB",
        use_selection=True, export_apply=True, export_animations=False,
        export_cameras=False, export_lights=False, export_keep_originals=False,
    )
    if result != {"FINISHED"} or not staged.is_file() or staged.stat().st_size == 0:
        raise ValueError(f"Blender export failed: {staged.name}")
    if separate:
        check_sidecars(staged)


def main():
    args = arguments(parser)
    source = loaded_source()
    if not all(math.isfinite(x) and x > 0 for x in (args.tolerance, args.transform_tolerance)):
        parser.error("Tolerances must be positive and finite.")
    if scale_meters() != 1:
        raise ValueError("Export requires one Blender unit per meter. Use a separately prepared checkpoint.")
    primary = output_path(args.output, args.output_root)
    collision = output_path(args.collision_output, args.output_root) if args.collision_output else None
    report = output_path(args.report, args.output_root) if args.report else None
    if primary.suffix.lower() not in {".glb", ".gltf"}:
        parser.error("--output must end in .glb or .gltf.")
    if collision and collision.suffix.lower() != ".glb":
        parser.error("--collision-output must end in .glb.")
    groups = roles(args.collection)
    jobs = [("visual", primary, export_objects(groups["visual"], groups["preview"] | groups["collision"]))]
    if collision:
        jobs.append(("collision", collision, export_objects(groups["collision"], groups["preview"] | groups["visual"])))

    with ExitStack() as stages:
        files = []
        comparisons = []
        for role, destination, selected in jobs:
            staged = Path(stages.enter_context(stage_for(destination))) / destination.name
            expected = measure(selected)
            require_geometry(expected)
            export(staged, selected)
            comparisons.append((role, staged, expected))
            for output in staged.parent.iterdir():
                if not output.is_file():
                    raise ValueError(f"Unexpected export artifact: {output.name}")
                target = output_path(destination.parent / output.name, args.output_root)
                files.append((output, target))
        if report:
            staged_report = Path(stages.enter_context(stage_for(report))) / report.name
            files.append((staged_report, report))
        if len({destination for _, destination in files}) != len(files):
            raise ValueError("Output and sidecar paths must be distinct.")

        metrics = {}
        checks = []
        for role, staged, expected in comparisons:
            bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
            result = bpy.ops.import_scene.gltf(filepath=str(staged))
            if result != {"FINISHED"}:
                raise ValueError(f"Independent import failed: {staged.name}")
            observed = measure(bpy.context.scene.objects)
            require_geometry(observed)
            compare_measurements(expected, observed, args.tolerance, args.transform_tolerance)
            metrics[role] = {"source": expected, "imported": observed}
            checks.append({"id": f"{role}-round-trip", "status": "pass",
                           "detail": "Bounds, geometry, names, hierarchy, pivots, transforms and simple material factors"})
        if report:
            warnings = ["Round trip does not verify texture appearance or arbitrary shader graphs."]
            payload = report_for("asset-3d/export", bpy.app.version_string, source, metrics, checks, warnings)
            staged_report.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        publish_files(files)


if __name__ == "__main__":
    run_cli(main, parser)
