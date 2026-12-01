import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

TOOLS = Path(__file__).resolve().parents[1]
BLENDER = shutil.which(os.environ.get("BLENDER_BIN", "blender"))
sys.path.insert(0, str(TOOLS.parent))
from _asset_paths import output_path, publish_files


class ContractTests(unittest.TestCase):
    def test_refuses_traversal_and_existing_paths(self):
        with TemporaryDirectory(dir=Path.cwd()) as folder, TemporaryDirectory() as outside:
            root = Path(folder)
            (root / "exists").touch()
            for target in (root / ".." / "escape", root / "exists", Path(outside) / "escape"):
                with self.assertRaises(ValueError):
                    output_path(target, root)
            self.assertEqual(output_path(root / "candidate output", root), root / "candidate output")

    def test_refuses_redirected_output(self):
        with TemporaryDirectory(dir=Path.cwd()) as folder, TemporaryDirectory() as outside:
            root = Path(folder)
            if os.name == "nt":
                import _winapi
                _winapi.CreateJunction(outside, str(root / "jump"))
            else:
                (root / "jump").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                output_path(root / "jump" / "escaped", root)

    def test_publication_uses_destination_permissions(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "stage" / "source.bin"
            source.parent.mkdir()
            source.write_bytes(b"verified bytes")
            source.chmod(stat.S_IREAD)
            destination = root / "delivered.bin"
            try:
                publish_files([(source, destination)])
                self.assertEqual(destination.read_bytes(), source.read_bytes())
                self.assertFalse(destination.samefile(source))
                with destination.open("ab"):
                    pass
            finally:
                source.chmod(stat.S_IREAD | stat.S_IWRITE)

    def test_publication_rolls_back_without_overwriting(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source.bin"
            source.write_bytes(b"verified bytes")
            delivered = root / "delivered.bin"
            existing = root / "existing.bin"
            existing.write_bytes(b"keep me")
            with self.assertRaises(FileExistsError):
                publish_files([(source, delivered), (source, existing)])
            self.assertEqual(existing.read_bytes(), b"keep me")
            self.assertEqual(set(root.iterdir()), {source, existing})

    def test_actionable_error_without_blender_runtime(self):
        result = subprocess.run(
            [sys.executable, "-S", str(TOOLS / "render.py"), "--", "--out-dir", "views"],
            capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Run this script with Blender", result.stderr)


@unittest.skipUnless(BLENDER, "Blender integration not executed. Set BLENDER_BIN.")
class BlenderTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="g-spec 3d ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, entry, *args, source=None, ok=True):
        command = [BLENDER, "-b", "--factory-startup", "--disable-autoexec"]
        if source:
            command.append(str(source))
        command += ["--python-exit-code", "1", "--python", str(TOOLS / entry), "--", *map(str, args)]
        result = subprocess.run(command, cwd=self.root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def build(self, destination="accepted asset/crate.blend"):
        self.cli("examples/build_model.py", destination)
        return self.root / destination

    def report(self, source, name="inspection.json"):
        self.cli("inspect.py", "--report", name, source=source)
        return json.loads((self.root / name).read_text(encoding="utf-8"))["metrics"]

    def test_fixture_inspection_render_and_round_trip(self):
        source = self.build()
        original = source.read_bytes()
        metrics = self.report(source)
        visual = metrics["visual"]
        self.assertEqual(visual["triangles"], 24)
        for actual, expected in zip(visual["bounds_m"]["dimensions"], (2.0, 1.0, 1.0)):
            self.assertAlmostEqual(actual, expected, places=5)
        objects = {obj["name"]: obj for obj in visual["objects"]}
        self.assertEqual(objects["Lid"]["parent"], "CrateRoot")
        self.assertAlmostEqual(objects["Lid"]["pivot_m"][2], 0.9, places=6)
        self.assertTrue(objects["Hinge"]["marker"])
        self.assertAlmostEqual(objects["Hinge"]["pivot_m"][1], 0.5, places=6)
        self.assertEqual(metrics["collision"]["triangles"], 12)
        self.assertEqual(metrics["preview"]["triangles"], 12)

        self.cli("render.py", "--out-dir", "views", "--views", "isometric", "front", "side", "top", "perspective",
                 "--resolution", 128, source=source)
        for name in ("isometric", "front", "side", "top", "perspective"):
            png = (self.root / "views" / f"{name}.png").read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(int.from_bytes(png[16:20], "big"), 128)
            self.assertGreater(len(png), 200)

        self.cli("export.py", "--output", "delivery/crate.glb", "--collision-output", "delivery/proxy.glb",
                 "--report", "delivery/check.json", source=source)
        self.assertEqual((self.root / "delivery/crate.glb").read_bytes()[:4], b"glTF")
        report = json.loads((self.root / "delivery/check.json").read_text())
        self.assertEqual([entry["status"] for entry in report["checks"]], ["pass", "pass"])
        main_names = {obj["name"] for obj in report["metrics"]["visual"]["imported"]["objects"]}
        self.assertEqual(main_names, {"CrateRoot", "Body", "Lid", "Hinge"})
        proxy_names = {obj["name"] for obj in report["metrics"]["collision"]["imported"]["objects"]}
        self.assertEqual(proxy_names, {"CollisionProxy"})
        self.assertEqual(source.read_bytes(), original)

    def test_gltf_sidecars_and_iteration(self):
        source = self.build()
        original = source.read_bytes()
        baseline = self.report(source)
        recreated = self.build("repeat/crate.blend")
        self.assertEqual(baseline, self.report(recreated, "repeat.json"))
        self.cli("examples/revise_model.py", "candidate/crate.blend", source=source)
        candidate = self.root / "candidate/crate.blend"
        self.assertNotEqual(original, candidate.read_bytes())
        revised = self.report(candidate, "revision.json")
        self.assertEqual(baseline["visual"]["bounds_m"], revised["visual"]["bounds_m"])
        old_color = baseline["visual"]["material_factors"]["CrateLid"]["Base Color"]
        new_color = revised["visual"]["material_factors"]["CrateLid"]["Base Color"]
        self.assertNotEqual(old_color, new_color)
        self.cli("export.py", "--output", "delivery/crate.gltf", source=candidate)
        document = json.loads((self.root / "delivery/crate.gltf").read_text())
        self.assertTrue((self.root / "delivery" / document["buffers"][0]["uri"]).is_file())
        self.cli("examples/revise_model.py", source, source=source, ok=False)
        self.assertEqual(source.read_bytes(), original)

    def test_invalid_load_and_export_fail_without_delivery(self):
        corrupt = self.root / "corrupt.blend"
        corrupt.write_text("not a blend")
        self.cli("inspect.py", "--report", "invalid.json", source=corrupt, ok=False)
        self.assertFalse((self.root / "invalid.json").exists())
        source = self.build()
        self.cli("export.py", "--output", "never.glb", "--collection", "missing", source=source, ok=False)
        self.cli("export.py", "--output", "../escaped.glb", source=source, ok=False)
        self.cli("export.py", "--output", "wrong.obj", source=source, ok=False)
        self.cli("export.py", "--output", "collision.glb", "--collision-output", "collision.glb", source=source, ok=False)
        self.assertFalse((self.root / "collision.glb").exists())
        self.assertFalse((self.root / "never.glb").exists())
