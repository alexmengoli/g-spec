"""Measure a loaded Blender asset and write a JSON inspection."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _blend import arguments, bpy, cli, loaded_source, measure, require_geometry, roles, scale_meters
from _asset_paths import add_output_root, output_path, report_for, run_cli, write_report

parser = cli(__doc__)
parser.add_argument("--collection", default="ASSET")
parser.add_argument("--report", required=True, type=Path)
add_output_root(parser)


def main():
    args = arguments(parser)
    source = loaded_source()
    destination = output_path(args.report, args.output_root)
    groups = roles(args.collection)
    scale = scale_meters()
    metrics = {role: measure(objects, scale) for role, objects in groups.items()}
    require_geometry(metrics["visual"])
    metrics["meters_per_blender_unit"] = scale
    warnings = ["Geometry-node instances must be realized to include them in measured mesh geometry.",
                "Material factors cover unlinked inputs on one Principled shader. Review textures and other shading visually."]
    report = report_for("asset-3d/inspect", bpy.app.version_string, source, metrics, warnings=warnings)
    write_report(destination, report)


if __name__ == "__main__":
    run_cli(main, parser)
