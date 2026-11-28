"""Draw the example gem icon directly with Pillow."""

import argparse
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _asset_paths import add_output_root, output_path, publish_files, run_cli, stage_for
from _raster import pillow, raster_info

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", required=True, type=Path)
add_output_root(parser)


def main():
    args = parser.parse_args()
    destination = output_path(args.output, args.output_root)
    if destination.suffix.lower() != ".png":
        parser.error("Specify a .png output.")
    image = pillow().new("RGBA", (64, 64))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(image)
    draw.polygon([(32, 6), (58, 26), (32, 58), (6, 26)], fill="#235ba5")
    draw.polygon([(32, 6), (45, 26), (32, 58), (19, 26)], fill="#56bfe8")
    draw.polygon([(32, 6), (45, 26), (19, 26)], fill="#b3ebf6")
    with stage_for(destination) as folder:
        staged = Path(folder) / destination.name
        image.save(staged)
        raster_info(staged)
        publish_files([(staged, destination)])


if __name__ == "__main__":
    run_cli(main, parser)
