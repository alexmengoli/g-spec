"""Bounded raster and static SVG inspection for asset-2d."""

import json
import math
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

from _asset_paths import input_file

MAX_INPUT = 128 * 1024 ** 2
MAX_SVG = 2 * 1024 ** 2
MAX_SIDE = 8192
MAX_PIXELS = 32 * 1024 ** 2
MAX_FRAMES = 256
MAX_FRAME_PIXELS = 64 * 1024 ** 2
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
XLINK = "{http://www.w3.org/1999/xlink}"


def pillow():
    try:
        from PIL import Image
    except ModuleNotFoundError as error:
        raise RuntimeError("Pillow is required for raster work. Install asset-2d/requirements.txt in a venv.") from error
    return Image


def dimensions(size):
    width, height = size
    if not (1 <= width <= MAX_SIDE and 1 <= height <= MAX_SIDE and width * height <= MAX_PIXELS):
        raise ValueError(f"Unsupported image dimensions: {width} × {height}. See the asset-2d limits.")


def raster_info(path):
    image_api = pillow()
    try:
        with image_api.open(path) as image:
            dimensions(image.size)
            count = getattr(image, "n_frames", 1)
            if count > MAX_FRAMES:
                raise ValueError("Raster exceeds the frame count limit.")
            image.verify()
        frames = []
        with image_api.open(path) as image:
            metrics = {"format": image.format, "dimensions_px": list(image.size), "mode": image.mode,
                       "frame_count": count}
            decoded_pixels = 0
            for index in range(count):
                image.seek(index)
                dimensions(image.size)
                decoded_pixels += math.prod(image.size)
                if decoded_pixels > MAX_FRAME_PIXELS:
                    raise ValueError("Raster exceeds the decoded frame pixel limit.")
                image.load()
                alpha = image.convert("RGBA").getchannel("A")
                frames.append({"has_alpha_channel": "A" in {band.upper() for band in image.getbands()},
                               "has_transparency_metadata": "transparency" in image.info,
                               "effective_transparency": alpha.getextrema()[0] < 255,
                               "visible_bounds_px": alpha.getbbox()})
        metrics.update(frames[0])
        metrics["effective_transparency"] = any(frame["effective_transparency"] for frame in frames)
        if count > 1:
            metrics["frames"] = frames
        return metrics
    except image_api.DecompressionBombError as error:
        raise ValueError("Raster exceeds the decoded pixel limit.") from error


def svg_info(path):
    raw = path.read_bytes()
    if len(raw) > MAX_SVG:
        raise ValueError("SVG exceeds 2 MiB.")
    text = raw.decode("utf-8-sig")
    payload = text.lstrip()
    if payload.startswith("<?xml "):
        declaration, _, payload = payload.partition("?>")
        if re.search(r"encoding\s*=\s*['\"](?!utf-8['\"])", declaration, re.I):
            raise ValueError("Only UTF-8 SVG sources are supported.")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)|<\?", payload, re.I):
        raise ValueError("SVG declarations and processing instructions are forbidden.")
    try:
        root = ElementTree.fromstring(text)
    except ElementTree.ParseError as error:
        raise ValueError(f"Invalid SVG XML: {error}") from error
    if root.tag != f"{{{SVG_NAMESPACE}}}svg":
        raise ValueError("Expected a namespaced SVG root.")

    unsafe = []
    for element in root.iter():
        namespace, _, tag = element.tag.rpartition("}")
        if namespace != "{" + SVG_NAMESPACE:
            unsafe.append(f"Unsupported element {element.tag}")
        if tag.lower() in {"script", "foreignobject", "style", "animate", "animatemotion", "animatetransform", "set", "discard", "handler"}:
            unsafe.append(f"Unsupported element {tag}")
        for key, value in element.attrib.items():
            name = key.rsplit("}", 1)[-1].lower()
            value = value.strip()
            if name in {"href", "src"} and not re.fullmatch(r"#[\w.:-]+", value):
                unsafe.append(f"External or unsupported reference in {tag}.{name}: {value[:200]}")
            elif name.startswith("on") or name in {"base", "style"} or "\\" in value:
                unsafe.append(f"Unsupported attribute {tag}.{name}")
            elif "url" in value.lower() and not re.fullmatch(r"url\(\s*#[\w.:-]+\s*\)", value, re.I):
                unsafe.append(f"External or unsupported URL in {tag}.{name}")
            if key.startswith("{") and key not in {XLINK + "href", "{http://www.w3.org/XML/1998/namespace}space",
                                                  "{http://www.w3.org/XML/1998/namespace}lang"}:
                unsafe.append(f"Unsupported attribute namespace in {tag}.{name}")

    sizes = {}
    absolute_sizes = []
    for name in ("width", "height"):
        value = root.get(name)
        if value is None:
            continue
        match = re.fullmatch(r"([+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(px|cm|mm|in|pt|pc|em|ex|%)?", value.strip())
        if not match:
            raise ValueError(f"Invalid SVG {name}: {value}")
        number = float(match[1])
        factor = {"cm": 96 / 2.54, "mm": 96 / 25.4, "in": 96, "pt": 96 / 72, "pc": 16,
                  "em": 16, "ex": 8}.get(match[2], 1)
        if not 0 < number * factor <= MAX_SIDE:
            raise ValueError(f"SVG {name} exceeds limits: {value}")
        if match[2] != "%":
            absolute_sizes.append(number * factor)
        sizes[name] = value
    if len(absolute_sizes) == 2 and math.prod(absolute_sizes) > MAX_PIXELS:
        raise ValueError("SVG dimensions exceed the pixel area limit.")
    view_box = root.get("viewBox")
    if view_box is not None:
        values = [float(value) for value in re.split(r"[\s,]+", view_box.strip())]
        if (len(values) != 4 or not all(math.isfinite(value) and abs(value) <= 1e6 for value in values)
                or not all(0 < side <= MAX_SIDE for side in values[2:]) or math.prod(values[2:]) > MAX_PIXELS):
            raise ValueError(f"Invalid or excessive SVG viewBox: {view_box}")
    return {"format": "SVG", **sizes, "view_box": view_box}, list(dict.fromkeys(unsafe))


def raster_source(value):
    source = input_file(value, MAX_INPUT)
    if source.suffix.lower() == ".svg":
        raise ValueError("This operation expects a raster. Inspect the SVG or view it in a compatible viewer.")
    return source


def atlas_frames(value, size):
    entries = json.loads(input_file(value, 1024 ** 2).read_text(encoding="utf-8"))
    if not isinstance(entries, dict) or not isinstance(entries.get("frames"), list):
        raise ValueError("Atlas must have a frames list.")
    frames = entries["frames"]
    if entries.get("size") != list(size) or not 1 <= len(frames) <= MAX_FRAMES:
        raise ValueError("Atlas size or frame count does not match the image contract.")
    ids = set()
    rectangles = []
    for frame in frames:
        if not isinstance(frame, dict):
            raise ValueError("Invalid atlas frame.")
        name = frame.get("id")
        if not isinstance(name, str) or not name.strip() or len(name) > 80 or name in ids:
            raise ValueError("Atlas frame IDs must be unique and between 1 and 80 characters.")
        bounds = [frame.get(key) for key in ("x", "y", "width", "height")]
        if not all(type(value) is int for value in bounds):
            raise ValueError(f"Atlas frame coordinates must be integers: {name}")
        x, y, width, height = bounds
        if not (0 <= x < x + width <= size[0] and 0 <= y < y + height <= size[1]):
            raise ValueError(f"Atlas frame is outside image: {name}")
        ids.add(name)
        rectangles.append((name, (x, y, x + width, y + height)))
    return rectangles


def asset_version():
    version = sys.version.split()[0]
    return f"Python {version}"
