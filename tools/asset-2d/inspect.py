"""Inspect raster data or static SVG XML and write a JSON report."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
if sys.path and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent:
    sys.path.pop(0)  # Keep this entry point from shadowing the standard inspect module.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
from _asset_paths import add_output_root, input_file, output_path, report_for, run_cli, write_report
from _raster import MAX_INPUT, MAX_SVG, asset_version, pillow, raster_info, svg_info

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--input", required=True, type=Path)
parser.add_argument("--report", required=True, type=Path)
add_output_root(parser)


def main():
    args = parser.parse_args()
    svg = args.input.suffix.lower() == ".svg"
    source = input_file(args.input, MAX_SVG if svg else MAX_INPUT)
    destination = output_path(args.report, args.output_root)
    if svg:
        metrics, issues = svg_info(source)
        report = report_for("asset-2d/inspect", asset_version(), source, metrics, [
            {"id": "static-svg", "status": "fail" if issues else "pass",
             "detail": "XML and static reference checks only"},
        ], issues)
    else:
        metrics = raster_info(source)
        issues = []
        report = report_for("asset-2d/inspect", f"{asset_version()}, Pillow {pillow().__version__}",
                            source, metrics, [{"id": "decode", "status": "pass", "detail": "Decoded all frames"}])
    write_report(destination, report)
    if issues:
        raise ValueError(f"SVG contains unsupported content. See {destination}.")


if __name__ == "__main__":
    run_cli(main, parser)
