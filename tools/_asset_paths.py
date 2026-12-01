"""Path checks and staged publication shared by the local asset utilities."""

import argparse
import json
import os
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from uuid import uuid4


def add_output_root(parser):
    parser.add_argument(
        "--output-root", type=Path, default=Path.cwd(),
        help="Existing authorized directory inside the current project (default: working directory)",
    )


def clean_path(value):
    path = Path(value)
    if ".." in path.parts or (path.anchor and not path.is_absolute()):
        raise ValueError(f"Invalid path: {path}")
    if os.name == "nt":
        is_reserved = getattr(os.path, "isreserved", None)
        parts = path.parts[1:] if path.anchor else path.parts
        for part in parts:
            reserved = is_reserved(part) if is_reserved else Path(part).is_reserved()
            if reserved or ":" in part or part.endswith((".", " ")):
                raise ValueError(f"Invalid Windows path: {path}")
    return path


def output_path(value, root=None):
    root = clean_path(root if root is not None else Path.cwd()).resolve(strict=True)
    if not root.is_dir() or not root.is_relative_to(Path.cwd().resolve()):
        raise ValueError("Output root must be an existing directory inside the working directory.")
    path = clean_path(value)
    # Relative paths are relative to the working directory, including with --output-root.
    path = path.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Output is outside authorized root: {path}")
    current = root
    for part in path.relative_to(root).parts:
        current = current / part
        if current.resolve() != current or current.is_symlink():
            raise ValueError(f"Output path contains a link or redirect: {current}")
    if path == root or path.exists():
        raise ValueError(f"Output already exists: {path}")
    return path


def input_file(value, limit):
    path = clean_path(value).resolve(strict=True)
    if not path.is_file():
        raise ValueError(f"Input is not a file: {path}")
    size = path.stat().st_size
    if not 0 < size <= limit:
        raise ValueError(f"Input must be between 1 and {limit} bytes: {path}")
    return path


def stage_for(destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    return TemporaryDirectory(prefix=".g-spec-stage-", dir=destination.parent)


def publish_files(files):
    """Install verified bytes with destination permissions and no overwrite."""
    published = []
    try:
        for source, destination in files:
            sibling = destination.with_name(f".g-spec-publish-{uuid4().hex}")
            with source.open("rb") as source_file:
                target_file = sibling.open("xb")
                try:
                    with target_file:
                        copyfileobj(source_file, target_file)
                    if os.name == "nt":
                        sibling.rename(destination)
                    else:
                        os.link(sibling, destination)
                    published.append(destination)
                finally:
                    sibling.unlink(missing_ok=True)
    except OSError:
        for destination in reversed(published):
            destination.unlink()
        raise


def write_report(destination, report):
    with stage_for(destination) as folder:
        staged = Path(folder) / destination.name
        staged.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        publish_files([(staged, destination)])


def report_for(tool, version, source, metrics, checks=(), warnings=()):
    return {
        "schema_version": 1,
        "tool": tool,
        "runtime_version": version,
        "input": str(source),
        "metrics": metrics,
        "checks": list(checks),
        "warnings": list(warnings),
    }


def run_cli(main, parser):
    try:
        return main()
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
