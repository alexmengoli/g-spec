"""Recolor the crate lid from the loaded checkpoint and save a distinct candidate."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path[:0] = [str(here.parents[2]), str(here.parent)]
from _asset_paths import add_output_root, run_cli
from _blend import arguments, bpy, cli, loaded_source
from crate_source import save_candidate

parser = cli(__doc__)
parser.add_argument("output", type=Path)
add_output_root(parser)


def main():
    args = arguments(parser)
    loaded_source()
    lid = bpy.data.materials.get("CrateLid")
    if lid is None:
        raise ValueError("Expected the crate fixture's CrateLid material.")
    lid.diffuse_color = (0.12, 0.41, 0.54, 1)
    lid.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = lid.diffuse_color
    save_candidate(args.output, args.output_root)


if __name__ == "__main__":
    run_cli(main, parser)
