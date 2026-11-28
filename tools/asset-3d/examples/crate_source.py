"""Save a new editable checkpoint for the crate example."""

from pathlib import Path
from _asset_paths import output_path, publish_files, stage_for
from _blend import bpy


def save_candidate(path, root):
    destination = output_path(path, root)
    if destination.suffix.lower() != ".blend":
        raise ValueError("Expected a .blend candidate path.")
    with stage_for(destination) as folder:
        staged = Path(folder) / destination.name
        result = bpy.ops.wm.save_as_mainfile(filepath=str(staged), copy=True)
        if result != {"FINISHED"} or not staged.is_file() or not staged.stat().st_size:
            raise ValueError("Blender did not save the candidate.")
        publish_files([(staged, destination)])
