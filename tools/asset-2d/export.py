"""Stage and verify a PNG or static SVG delivery without editing its source."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
if sys.path and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent:
    sys.path.pop(0)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import shutil
from _asset_paths import add_output_root, input_file, output_path, publish_files, run_cli, stage_for
from _raster import MAX_INPUT, MAX_SVG, dimensions, pillow, raster_info, svg_info

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--input", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--crop", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
parser.add_argument("--resize", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"))
parser.add_argument("--allow-stretch", action="store_true", help="Permit a resize to change aspect ratio")
parser.add_argument("--pad", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
                    help="Add transparent pixels on the listed edges")
add_output_root(parser)


def transform(source, staged, args):
    image_api = pillow()
    with image_api.open(source) as original:
        # Preserve pixels in a lossless PNG-compatible mode, including palette transparency.
        image = original.copy()
    if args.crop:
        l, t, r, b = args.crop
        if not (0 <= l < r <= image.width and 0 <= t < b <= image.height):
            raise ValueError("Crop must be within the image with positive area.")
        image = image.crop((l, t, r, b))
    if args.resize:
        width, height = args.resize
        dimensions((width, height))
        if not args.allow_stretch and width * image.height != height * image.width:
            raise ValueError("Resize would change aspect ratio. Use --allow-stretch if intended.")
        if image.mode in {"1", "P"} or "transparency" in image.info:
            image = image.convert("RGBA" if "transparency" in image.info else "RGB")
        image = image.resize((width, height), image_api.Resampling.LANCZOS)
    if args.pad:
        l, t, r, b = args.pad
        if min(args.pad) < 0:
            raise ValueError("Padding must be nonnegative.")
        size = (l + image.width + r, t + image.height + b)
        dimensions(size)
        canvas = image_api.new("RGBA", size)
        canvas.paste(image.convert("RGBA"), (l, t))
        image = canvas
    if image.mode == "CMYK":
        image = image.convert("RGB")
    if image.mode not in {"1", "L", "LA", "P", "RGB", "RGBA", "I;16", "I;16L", "I;16B"}:
        raise ValueError(f"Unsupported lossless PNG conversion from mode {image.mode}.")
    image.save(staged, format="PNG")


def main():
    args = parser.parse_args()
    svg = args.input.suffix.lower() == ".svg"
    source = input_file(args.input, MAX_SVG if svg else MAX_INPUT)
    destination = output_path(args.output, args.output_root)
    transforms = any((args.crop, args.resize, args.pad))
    if svg and (destination.suffix.lower() != ".svg" or transforms):
        raise ValueError("SVG delivery only supports copying validated SVG. Use an approved renderer for rasterization.")
    if not svg and destination.suffix.lower() != ".png":
        raise ValueError("Raster delivery requires PNG output. Raster-to-vector conversion is unsupported.")
    with stage_for(destination) as folder:
        staged = Path(folder) / destination.name
        if svg:
            _, issues = svg_info(source)
            if issues:
                raise ValueError(f"SVG contains unsupported content: {issues[0]}")
            shutil.copyfile(source, staged)
            svg_info(staged)
        else:
            before = raster_info(source)
            if before["frame_count"] != 1:
                raise ValueError("Deliver individual frames or assemble an atlas explicitly for multi-frame input.")
            if before["format"] == "PNG" and not transforms:
                shutil.copyfile(source, staged)
            else:
                transform(source, staged, args)
            after = raster_info(staged)
            if after["format"] != "PNG":
                raise ValueError("Staged delivery is not PNG.")
            if not transforms and (before["dimensions_px"], before["effective_transparency"]) != (
                after["dimensions_px"], after["effective_transparency"]
            ):
                raise ValueError("Conversion changed dimensions or effective transparency.")
        publish_files([(staged, destination)])


if __name__ == "__main__":
    run_cli(main, parser)
