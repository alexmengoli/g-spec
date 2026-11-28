"""Make PNG previews with transparent backgrounds and labeled frame contact sheets."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
if sys.path and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent:
    sys.path.pop(0)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
from _asset_paths import add_output_root, input_file, output_path, publish_files, run_cli, stage_for
from _raster import MAX_SVG, atlas_frames, pillow, raster_info, raster_source, svg_info

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--input", required=True, type=Path)
parser.add_argument("--out-dir", required=True, type=Path)
parser.add_argument("--size", type=int, default=512, help="Maximum presentation side in pixels")
parser.add_argument("--atlas", type=Path, help="Optional JSON frame metadata")
add_output_root(parser)


def scaled(image, size, image_api):
    ratio = size / max(image.size)
    return image.resize(tuple(max(1, round(side * ratio)) for side in image.size), image_api.Resampling.NEAREST)


def flatten(image, image_api, background=None):
    from PIL import ImageDraw
    canvas = image_api.new("RGBA", image.size, background or "#e5e5e5")
    if background is None:
        tile = 16
        draw = ImageDraw.Draw(canvas)
        for y in range(0, image.height, tile):
            for x in range((y // tile % 2) * tile, image.width, tile * 2):
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill="#adadad")
    return image_api.alpha_composite(canvas, image).convert("RGB")


def contact_sheet(source, atlas, count, size, image_api):
    from PIL import ImageDraw
    columns = 4
    tile = min(size, 192)
    cell_height = tile + 24
    with image_api.open(source) as image:
        if atlas and count != 1:
            raise ValueError("Frame atlas requires a single raster image.")
        entries = atlas_frames(atlas, image.size) if atlas else [
            (str(index), None) for index in range(count)
        ]
        rows = (len(entries) + columns - 1) // columns
        if rows * cell_height > 8192:
            columns = 8
            rows = (len(entries) + columns - 1) // columns
        canvas = image_api.new("RGB", (min(columns, len(entries)) * (tile + 8), rows * cell_height), "#f4f4f4")
        draw = ImageDraw.Draw(canvas)
        for index, (name, box) in enumerate(entries):
            if box is None:
                image.seek(index)
            frame = image.crop(box) if box is not None else image
            thumb = flatten(scaled(frame.convert("RGBA"), tile, image_api), image_api)
            x = index % columns * (tile + 8) + 4
            y = index // columns * cell_height
            canvas.paste(thumb, (x + (tile - thumb.width) // 2, y + (tile - thumb.height) // 2))
            label = f"{index + 1}. {name}"
            while draw.textlength(label) > tile:
                label = label[:-1]
            draw.text((x, y + tile + 4), label, fill="#202020")
    return canvas


def main():
    args = parser.parse_args()
    if not 32 <= args.size <= 2048:
        parser.error("--size must be between 32 and 2048.")
    destination = output_path(args.out_dir, args.output_root)
    if args.input.suffix.lower() == ".svg":
        source = input_file(args.input, MAX_SVG)
        _, issues = svg_info(source)
        if issues:
            raise ValueError(f"SVG contains unsupported content: {issues[0]}")
        print(f"Open the SVG in a compatible viewer for visual review: {source}")
        print("No PNG preview was generated. Pillow does not render SVG.")
        return
    source = raster_source(args.input)
    metrics = raster_info(source)
    image_api = pillow()
    with stage_for(destination) as folder:
        staged = Path(folder)
        if args.atlas or metrics["frame_count"] > 1:
            contact_sheet(source, args.atlas, metrics["frame_count"], args.size, image_api).save(staged / "contact-sheet.png")
        with image_api.open(source) as original:
            image = scaled(original.convert("RGBA"), args.size, image_api)
        if image.getchannel("A").getextrema()[0] < 255:
            for name, background in (("checkerboard", None), ("light", "#ffffff"), ("dark", "#16191f")):
                flatten(image, image_api, background).save(staged / f"{name}.png")
        else:
            image.convert("RGB").save(staged / "preview.png")
        files = list(staged.iterdir())
        for path in files:
            raster_info(path)
        destination.mkdir()
        try:
            publish_files((path, destination / path.name) for path in files)
        except OSError:
            destination.rmdir()
            raise


if __name__ == "__main__":
    run_cli(main, parser)
