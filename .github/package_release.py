"""Build the standalone release ZIP from tracked distribution files."""

from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {"README.md", "GUIDE.md", "LICENSE", "install.ps1", "install.sh"}
RESOURCE_ROOTS = {"migrations", "skills", "templates", "tools"}
RESOURCE_TYPES = {".md", ".ps1", ".py", ".sh", ".svg", ".txt"}


def distribution_files():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    for name in tracked.decode("utf-8").split("\0"):
        path = PurePosixPath(name)
        if name in ROOT_FILES or (
            len(path.parts) > 1
            and path.parts[0] in RESOURCE_ROOTS
            and path.suffix in RESOURCE_TYPES
            and not any(part.startswith(".") or part in {"tests", "__pycache__"} for part in path.parts)
        ):
            yield path


def package(tag):
    if not re.fullmatch(r"v(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", tag):
        raise ValueError(f"Invalid release tag {tag!r}. Expected vMAJOR.MINOR.PATCH, such as v1.0.0.")

    name = f"g-spec-{tag}"
    archive = Path(f"{name}.zip")
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as release:
        for path in distribution_files():
            source = ROOT / path
            if source.is_symlink() or not source.is_file():
                raise ValueError(f"Expected a regular distribution file: {path}")
            if path.suffix == ".sh":
                entry = ZipInfo(f"{name}/{path}")
                entry.create_system = 3
                entry.external_attr = 0o100755 << 16
                release.writestr(entry, source.read_bytes().replace(b"\r\n", b"\n"), ZIP_DEFLATED)
            else:
                release.write(source, f"{name}/{path}")
        release.writestr(f"{name}/VERSION", f"{tag}\n")
    return archive


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python .github/package_release.py vMAJOR.MINOR.PATCH")
    try:
        print(package(sys.argv[1]))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot package g-spec: {error}")
