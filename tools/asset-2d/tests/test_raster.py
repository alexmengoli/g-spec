import json
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zlib

from PIL import Image

TOOLS = Path(__file__).resolve().parents[1]


class Asset2DTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="g-spec 2d ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, entry, *args, ok=True, python=None):
        command = [sys.executable, *(python or []), str(TOOLS / entry), *map(str, args)]
        result = subprocess.run(command, cwd=self.root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def report(self, source, name):
        self.cli("inspect.py", "--input", source, "--report", name)
        return json.loads((self.root / name).read_text(encoding="utf-8"))["metrics"]

    def icon(self, name="candidate icon.png"):
        self.cli("examples/build_icon.py", "--output", name)
        return self.root / name

    def test_icon_vector_delivery_and_repeatability(self):
        icon = self.icon()
        with Image.open(icon) as first, Image.open(self.icon("repeat.png")) as second:
            self.assertEqual(first.tobytes(), second.tobytes())
            self.assertEqual(first.getpixel((32, 16)), (179, 235, 246, 255))
        metrics = self.report(icon, "icon.json")
        self.assertEqual(metrics["dimensions_px"], [64, 64])
        self.assertEqual(metrics["visible_bounds_px"], [6, 6, 59, 59])
        self.assertTrue(metrics["effective_transparency"])
        self.cli("export.py", "--input", icon, "--output", "delivery/icon.png")
        self.assertEqual((self.root / "delivery/icon.png").read_bytes(), icon.read_bytes())
        svg = TOOLS / "examples/gem.svg"
        self.assertEqual(self.report(svg, "vector.json")["view_box"], "0 0 64 64")
        self.cli("export.py", "--input", svg, "--output", "delivery/vector.svg")
        self.assertEqual((self.root / "delivery/vector.svg").read_bytes(), svg.read_bytes())

    def test_crop_resize_pad_without_changing_source(self):
        source = self.root / "input.png"
        Image.new("RGBA", (8, 8), (50, 100, 150, 128)).save(source)
        before = source.read_bytes()
        self.cli("export.py", "--input", source, "--output", "processed.png", "--crop",
                 2, 2, 6, 6, "--resize", 8, 8, "--pad", 1, 2, 3, 4)
        with Image.open(self.root / "processed.png") as result:
            self.assertEqual(result.size, (12, 14))
            self.assertEqual(result.getpixel((0, 0)), (0, 0, 0, 0))
            r, g, b, a = result.getpixel((1, 2))
            self.assertTrue(all(abs(observed - expected) <= 1 for observed, expected in zip((r, g, b, a), (50, 100, 150, 128))))
        self.assertEqual(source.read_bytes(), before)
        self.cli("export.py", "--input", source, "--output", "stretched.png", "--resize", 3, 4, ok=False)

    def test_sprite_sheet_order_padding_and_contact_sheet(self):
        paths = []
        for name, color in (("idle", (255, 0, 0, 255)), ("selected", (0, 255, 0, 120))):
            path = self.root / f"{name}.png"
            Image.new("RGBA", (64, 64), color).save(path)
            paths.append(path)
        self.cli("examples/build_sheet.py", "--frames", *paths, "--output", "sheet.png", "--metadata", "frames.json")
        metadata = json.loads((self.root / "frames.json").read_text())
        self.assertEqual(metadata["size"], [134, 68])
        self.assertEqual([(f["id"], f["x"], f["y"]) for f in metadata["frames"]], [("idle", 2, 2), ("selected", 68, 2)])
        with Image.open(self.root / "sheet.png") as sheet:
            self.assertEqual(sheet.getpixel((2, 2)), (255, 0, 0, 255))
            self.assertEqual(sheet.getpixel((67, 2)), (0, 0, 0, 0))
            self.assertEqual(sheet.getpixel((68, 2)), (0, 255, 0, 120))
        self.cli("preview.py", "--input", "sheet.png", "--atlas", "frames.json", "--out-dir", "views")
        self.assertTrue((self.root / "views/contact-sheet.png").is_file())

    def test_effective_alpha_and_preview(self):
        alpha = self.root / "opaque.png"
        Image.new("RGBA", (4, 4), (255, 0, 0, 255)).save(alpha)
        opaque = self.report(alpha, "opaque.json")
        self.assertTrue(opaque["has_alpha_channel"])
        self.assertFalse(opaque["effective_transparency"])
        icon = self.icon()
        before = icon.read_bytes()
        self.cli("preview.py", "--input", icon, "--out-dir", "views", "--size", 128)
        for name in ("checkerboard", "light", "dark"):
            with Image.open(self.root / "views" / f"{name}.png") as view:
                self.assertEqual(view.size, (128, 128))
                view.load()
        self.assertEqual(icon.read_bytes(), before)

    def test_invalid_inputs_and_refused_outputs(self):
        (self.root / "bad.png").write_bytes(b"unreadable")
        self.cli("inspect.py", "--input", "bad.png", "--report", "failed.json", ok=False)
        chunk = struct.pack(">IIBBBBB", 9000, 1, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n"
        for name, data in ((b"IHDR", chunk), (b"IDAT", b""), (b"IEND", b"")):
            png += struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        (self.root / "huge.png").write_bytes(png)
        self.cli("inspect.py", "--input", "huge.png", "--report", "failed.json", ok=False)
        xml = '<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/photo.png"/></svg>'
        (self.root / "external.svg").write_text(xml)
        self.cli("inspect.py", "--input", "external.svg", "--report", "unsafe.json", ok=False)
        self.assertTrue(json.loads((self.root / "unsafe.json").read_text())["warnings"])
        self.cli("export.py", "--input", "external.svg", "--output", "unsafe.svg", ok=False)
        icon = self.icon()
        for bad in (icon, "../escape.png", "vector.svg"):
            self.cli("export.py", "--input", icon, "--output", bad, ok=False)
        (self.root / "scope").mkdir()
        self.cli("export.py", "--input", icon, "--output", "escape.png", "--output-root", "scope", ok=False)
        self.assertFalse((self.root / "failed.json").exists())

    def test_missing_pillow_has_actionable_error(self):
        icon = self.icon()
        result = self.cli("inspect.py", "--input", icon, "--report", "no.json", ok=False, python=["-S"])
        self.assertIn("Pillow is required", result.stderr)
        self.assertFalse((self.root / "no.json").exists())
