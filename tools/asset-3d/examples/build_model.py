"""Build the example 2 × 1 × 1 m crate directly in Blender."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path[:0] = [str(here.parents[2]), str(here.parent)]
from _asset_paths import add_output_root, run_cli
from _blend import arguments, bpy, cli
from crate_source import save_candidate

parser = cli(__doc__)
parser.add_argument("output", type=Path)
add_output_root(parser)


def material(name, color):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    if result.node_tree is None:
        result.use_nodes = True
    result.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
    return result


def main():
    args = arguments(parser)
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    visual = bpy.data.collections.new("ASSET")
    collision = bpy.data.collections.new("COLLISION")
    preview = bpy.data.collections.new("PREVIEW")
    for collection in (visual, collision, preview):
        scene.collection.children.link(collection)
    root = bpy.data.objects.new("CrateRoot", None)
    visual.objects.link(root)

    # Unit cube geometry is scaled directly into mesh coordinates. Object origins remain explicit.
    for name, center, size, paint, role in (
        ("Body", (0, 0, 0.4), (2, 1, 0.8), material("CrateWood", (0.38, 0.15, 0.05)), visual),
        ("Lid", (0, 0, 0.9), (2, 1, 0.2), material("CrateLid", (0.65, 0.34, 0.12)), visual),
        ("CollisionProxy", (0, 0, 0.5), (2, 1, 1), None, collision),
        ("PreviewStand", (0, 0, -0.1), (4, 3, 0.2), None, preview),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1, location=center)
        obj = bpy.context.object
        obj.name = name
        role.objects.link(obj)
        for collection in list(obj.users_collection):
            if collection != role:
                collection.objects.unlink(obj)
        for vertex in obj.data.vertices:
            for axis, dimension in enumerate(size):
                vertex.co[axis] *= dimension
        if role == visual:
            obj.parent = root
            obj.data.materials.append(paint)
    marker = bpy.data.objects.new("Hinge", None)
    visual.objects.link(marker)
    marker.parent = root
    marker.location = (0, 0.5, 0.8)
    save_candidate(args.output, args.output_root)


if __name__ == "__main__":
    run_cli(main, parser)
