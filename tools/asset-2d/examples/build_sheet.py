"""Assemble up to eight 64×64 PNG frames, in argument order, with transparent gutters."""

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _asset_paths import add_output_root, output_path, publish_files, run_cli, stage_for
from _raster import atlas_frames, pillow, raster_info, raster_source

CELL = 64
PADDING = 2
COLUMNS = 4
CAPACITY = 8

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--frames", type=Path, nargs="+", required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--metadata", type=Path, required=True)
add_output_root(parser)


def main():
    args = parser.parse_args()
    if len(args.frames) > CAPACITY:
        parser.error(f"At most {CAPACITY} frames are supported by this example.")
    output = output_path(args.output, args.output_root)
    metadata = output_path(args.metadata, args.output_root)
    if output.suffix.lower() != ".png" or metadata.suffix.lower() != ".json":
        parser.error("Use .png output and .json metadata.")
    step = CELL + PADDING
    rows = (len(args.frames) + COLUMNS - 1) // COLUMNS
    size = (min(COLUMNS, len(args.frames)) * step + PADDING, rows * step + PADDING)
    image_api = pillow()
    sheet = image_api.new("RGBA", size)
    frames = []
    for index, value in enumerate(args.frames):
        source = raster_source(value)
        metrics = raster_info(source)
        if (metrics["format"], metrics["frame_count"], metrics["dimensions_px"]) != ("PNG", 1, [CELL, CELL]):
            raise ValueError(f"Expected a single {CELL}×{CELL} PNG frame: {source}")
        x = PADDING + index % COLUMNS * step
        y = PADDING + index // COLUMNS * step
        with image_api.open(source) as frame:
            sheet.paste(frame.convert("RGBA"), (x, y))
        frames.append({"id": source.stem, "x": x, "y": y, "width": CELL, "height": CELL})
    with stage_for(output) as image_folder, stage_for(metadata) as metadata_folder:
        staged_image = Path(image_folder) / output.name
        staged_atlas = Path(metadata_folder) / metadata.name
        sheet.save(staged_image)
        raster_info(staged_image)
        staged_atlas.write_text(json.dumps({"size": size, "frames": frames}, indent=2) + "\n", encoding="utf-8")
        atlas_frames(staged_atlas, size)
        publish_files([(staged_image, output), (staged_atlas, metadata)])


if __name__ == "__main__":
    run_cli(main, parser)
