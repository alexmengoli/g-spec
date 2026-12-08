"""Check the release ZIP and exercise its installer from outside the source tree."""

import os
from pathlib import Path, PurePosixPath
from queue import Empty, Queue
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic
import unittest
from zipfile import ZipFile

SKILLS = {f"g-spec-{name}" for name in ("init", "discover", "graybox", "asset", "refine", "status", "change")}
FRAMEWORK = Path(".g-spec/framework")
INSTALLERS = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="g-spec release test ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.release = self.root / ARCHIVE.stem
        self.version = ARCHIVE.stem.removeprefix("g-spec-")
        self.game = self.root / "game [test]"
        self.game.mkdir()
        subprocess.run(["git", "init", "--quiet", str(self.game)], check=True)

    def install(self, answer="", *, explicit=False, ok=True):
        shell = os.environ.get("G_SPEC_TEST_SH")
        if os.name == "nt" and not shell:
            command = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                       str(self.release / "install.ps1")]
        else:
            command = [shell or "sh", (self.release / "install.sh").as_posix()]
        if explicit:
            if os.name == "nt" and not shell:
                command.append("-Destination")
            command.append(self.game.name)
        result = subprocess.run(command, cwd=self.root if explicit else self.game, input=answer.encode(),
                                capture_output=True, timeout=45)
        output = (result.stdout + result.stderr).decode(errors="replace")
        self.assertEqual(result.returncode == 0, ok, output)
        return output

    def test_archive_structure(self):
        with ZipFile(ARCHIVE) as package:
            self.assertIsNone(package.testzip())
            paths = [PurePosixPath(name) for name in package.namelist()]
            self.assertEqual(len(paths), len(set(paths)))
            for path in paths:
                self.assertEqual(path.parts[0], ARCHIVE.stem)
                self.assertFalse(any(part.startswith(".") or part in {"tests", "__pycache__"} for part in path.parts))
            files = {path.relative_to(ARCHIVE.stem).as_posix() for path in paths}
            self.assertEqual({path.split("/")[0] for path in files}, {
                "README.md", "GUIDE.md", "LICENSE", "VERSION", "install.ps1", "install.sh", "migrations", "skills", "templates", "tools",
            })
            self.assertEqual({path.split("/")[1] for path in files if path.startswith("skills/")}, SKILLS)
            self.assertLessEqual({
                *(f"skills/{name}/SKILL.md" for name in SKILLS),
                "migrations/README.md", "migrations/v1.0.0-to-v1.1.0.md", "migrations/v1.1.0-to-v1.2.0.md",
                "migrations/v1.2.0-to-v1.2.1.md", "migrations/v1.2.1-to-v1.3.0.md",
                "migrations/v1.3.0-to-v1.4.0.md",
                "skills/g-spec-discover/references/interview.md",
                "templates/AGENTS.md", "templates/spec.md", "templates/vision.md",
                "tools/_asset_paths.py", "tools/_raster.py", "tools/_blend.py",
                "tools/asset-2d/README.md", "tools/asset-2d/requirements.txt",
                "tools/asset-2d/preview.py", "tools/asset-2d/inspect.py", "tools/asset-2d/export.py",
                "tools/asset-3d/README.md", "tools/asset-3d/render.py", "tools/asset-3d/inspect.py", "tools/asset-3d/export.py",
                "tools/dashboard/dashboard.ps1", "tools/dashboard/dashboard.sh",
            }, files)
            self.assertEqual(package.read(f"{ARCHIVE.stem}/VERSION"), f"{self.version}\n".encode())

    def test_one_command_install(self):
        env = dict(os.environ, G_SPEC_TEST_ARCHIVE=ARCHIVE.as_posix(), G_SPEC_TEST_VERSION=self.version)
        shell = os.environ.get("G_SPEC_TEST_SH")
        if os.name == "nt" and not shell:
            env.update(G_SPEC_TEST_GAME=str(self.game), G_SPEC_TEST_INSTALLER=str(INSTALLERS / "install.ps1"))
            command = ["powershell.exe", "-NoProfile", "-Command", """
                $ErrorActionPreference = 'Stop'
                function Invoke-RestMethod {
                    param($Uri, [switch]$UseBasicParsing)
                    if ($Uri -ne 'https://api.github.com/repos/alexmengoli/g-spec/releases/latest') { throw $Uri }
                    @{ tag_name = $env:G_SPEC_TEST_VERSION }
                }
                function Invoke-WebRequest {
                    param($Uri, $OutFile, [switch]$UseBasicParsing)
                    $version = $env:G_SPEC_TEST_VERSION
                    if ($Uri -ne "https://github.com/alexmengoli/g-spec/releases/download/$version/g-spec-$version.zip") {
                        throw $Uri
                    }
                    Copy-Item -LiteralPath $env:G_SPEC_TEST_ARCHIVE -Destination $OutFile
                }
                Set-Location -LiteralPath $env:G_SPEC_TEST_GAME
                & ([scriptblock]::Create((Get-Content -LiteralPath $env:G_SPEC_TEST_INSTALLER -Raw)))
            """]
            script = b""
        else:
            command = [shell or "sh"]
            stub = b"""curl() {
    base=https://github.com/alexmengoli/g-spec/releases
    version=$G_SPEC_TEST_VERSION
    case "$*" in
        *" $base/latest") printf '%s' "$base/tag/$version" ;;
        *" $base/download/$version/g-spec-$version.zip -o "*) cp "$G_SPEC_TEST_ARCHIVE" "$4" ;;
        *) exit 1 ;;
    esac
}
"""
            script = stub + (INSTALLERS / "install.sh").read_bytes().replace(b"\r\n", b"\n")
        result = subprocess.run(command, cwd=self.game, env=env, input=script, capture_output=True, timeout=45)
        output = (result.stdout + result.stderr).decode(errors="replace")
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("$g-spec-init", output)
        self.assertEqual((self.game / FRAMEWORK / "VERSION").read_text().strip(), self.version)
        self.assertEqual({path.name for path in (self.game / ".agents/skills").iterdir()}, SKILLS)

    def test_installed_dashboard_updates(self):
        with ZipFile(ARCHIVE) as package:
            package.extractall(self.root)
        self.install()
        dashboard = self.game / FRAMEWORK / "tools/dashboard"
        shell = os.environ.get("G_SPEC_TEST_SH")
        if os.name == "nt" and not shell:
            command = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                       str(dashboard / "dashboard.ps1")]
        else:
            command = [shell or "sh", (dashboard / "dashboard.sh").as_posix()]

        nested = self.game / "src/nested"
        nested.mkdir(parents=True)
        spec = self.game / "specs/gameplay/movement.md"
        spec.parent.mkdir(parents=True)
        metadata = "---\nid: gameplay/{}\n{}design: {}\n"
        metadata += "graybox: not_applicable\nrefinement: pending\n---\n"
        spec.write_text(metadata.format("movement", "title: Movement\n", "draft"), encoding="utf-8")

        output = Queue()

        def capture(process):
            for line in process.stdout:
                output.put(line)
            output.put(None)

        def expect(pattern):
            received = []
            deadline = monotonic() + 12
            while monotonic() < deadline:
                try:
                    line = output.get(timeout=max(0, deadline - monotonic()))
                except Empty:
                    break
                if line is None:
                    break
                received.append(line)
                if re.search(pattern, "".join(received)):
                    return
            self.fail(f"Dashboard did not show {pattern!r}:\n{''.join(received)}")

        with subprocess.Popen(command, cwd=nested, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace") as process:
            reader = Thread(target=capture, args=(process,), daemon=True)
            reader.start()
            try:
                expect(r"File +Title +Design +Graybox +Refinement\ngameplay/\n  movement\.md +Movement +Draft +N/A +Pending")
                spec.write_text(metadata.format("movement", "title: >-\n  Player\n  movement\ndescription: Ignore me\n",
                                                "approved"), encoding="utf-8")
                broken = spec.with_name("invalid.md")
                broken.write_text(metadata.format("invalid", "description: Not a title\n", "draft"), encoding="utf-8")
                expect(r"Invalid files: 1[\s\S]*invalid\.md +Expected a[^\n]* +Invalid[^\n]*\n"
                       r"[\s\S]*movement\.md +Player movement +Approved +N/A +Pending")
                spec.unlink()
                expect(r"Design N/A .*Invalid files: 1")
                broken.unlink()
                expect(r"No specs found")
            finally:
                process.terminate()
                process.wait(timeout=5)
                reader.join(timeout=5)

    def test_fresh_install_repeat_and_update(self):
        with ZipFile(ARCHIVE) as package:
            package.extractall(self.root)
        self.assertIn("$g-spec-init", self.install())
        self.assertEqual({path.name for path in (self.game / ".agents/skills").iterdir()}, SKILLS)
        framework = self.game / FRAMEWORK
        for source in self.release.rglob("*"):
            if not source.is_file() or source.name in {"install.ps1", "install.sh"}:
                continue
            relative = source.relative_to(self.release)
            target = (self.game / ".agents" if relative.parts[0] == "skills" else framework) / relative
            self.assertEqual(target.read_bytes(), source.read_bytes(), relative)
        guide = framework / "GUIDE.md"
        for link in re.findall(r"\]\(([^:)]+)\)", guide.read_text(encoding="utf-8")):
            self.assertTrue((guide.parent / link).is_file(), link)
        result = subprocess.run([sys.executable, "-S", str(framework / "tools/asset-2d/inspect.py"), "--help"],
                                cwd=self.game, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

        project_files = {
            "specs/game.md", ".g-spec/vision.md", ".g-spec/assets-work/draft.png",
            "assets/sprite.png", "src/game.py", "AGENTS.md", ".agents/skills/other/SKILL.md",
            ".agents/skills/g-spec-asset/local-notes.md", ".g-spec/framework/tools/local-notes.md",
        }
        for name in project_files:
            path = self.game / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
        guide.write_bytes(b"local edit")
        self.assertIn("Installation cancelled", self.install("\n", explicit=True))
        self.assertEqual(guide.read_bytes(), b"local edit")
        output = self.install("y\n", explicit=True)
        self.assertIn(f"Installed g-spec {self.version}", output)
        self.assertIn(".g-spec/framework/migrations/", output)
        self.assertEqual(guide.read_bytes(), (self.release / "GUIDE.md").read_bytes())

        # Simulate a later release and an older installation without a version marker.
        (framework / "VERSION").unlink()
        major, minor, patch = self.version[1:].split(".")
        update = f"v{major}.{minor}.{int(patch) + 1}"
        (self.release / "VERSION").write_bytes(f"{update}\n".encode())
        (self.release / "GUIDE.md").write_bytes(b"updated guide")
        self.assertIn("Existing g-spec installation", self.install("y\n", explicit=True))
        self.assertEqual((framework / "VERSION").read_text().strip(), update)
        self.assertEqual(guide.read_bytes(), b"updated guide")
        for name in project_files:
            self.assertEqual((self.game / name).read_bytes(), name.encode())

    def test_conflict_leaves_existing_files_in_place(self):
        with ZipFile(ARCHIVE) as package:
            package.extractall(self.root)
        conflict = self.game / FRAMEWORK / "GUIDE.md"
        conflict.mkdir(parents=True)
        self.assertIn("Expected a regular file", self.install("y\n", ok=False))
        self.assertTrue(conflict.is_dir())
        self.assertFalse((self.game / ".agents").exists())


if __name__ == "__main__":
    ARCHIVE = Path(sys.argv.pop(1)).resolve()
    unittest.main(verbosity=2)
