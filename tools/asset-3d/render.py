"""Render genuine PNG views of the selected Blender collection."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _blend import arguments, bpy, cli, loaded_source, measure, require_geometry, roles
from _asset_paths import add_output_root, output_path, publish_files, run_cli, stage_for
from math import isfinite, radians, tan
from mathutils import Vector

VIEWS = {
    "perspective": (1, -1, 0.8),
    "isometric": (1, -1, 1),
    "front": (0, -1, 0),
    "side": (1, 0, 0),
    "top": (0, 0, 1),
}

parser = cli(__doc__)
parser.add_argument("--collection", default="ASSET")
parser.add_argument("--out-dir", required=True, type=Path)
parser.add_argument("--views", nargs="+", choices=VIEWS, default=list(VIEWS))
parser.add_argument("--resolution", type=int, default=640)
parser.add_argument("--framing-size", type=float, help="Fixed orthographic span in Blender units")
parser.add_argument("--framing-center", type=float, nargs=3, metavar=("X", "Y", "Z"))
add_output_root(parser)


def main():
    args = arguments(parser)
    loaded_source()
    destination = output_path(args.out_dir, args.output_root)
    if not 64 <= args.resolution <= 2048:
        parser.error("--resolution must be between 64 and 2048.")
    if args.framing_size is not None and (not isfinite(args.framing_size) or args.framing_size <= 0):
        parser.error("--framing-size must be finite and positive.")
    if args.framing_center is not None and not all(map(isfinite, args.framing_center)):
        parser.error("--framing-center must be finite.")
    visual = roles(args.collection)["visual"]
    metrics = measure(visual)
    require_geometry(metrics)
    bounds = metrics["bounds_m"]
    center = Vector(args.framing_center) if args.framing_center else (Vector(bounds["min"]) + Vector(bounds["max"])) / 2
    span = args.framing_size or max(Vector(bounds["dimensions"]).length * 1.25, 0.01)
    distance = span / (2 * tan(radians(25))) + span / 2

    scene = bpy.context.scene
    for obj in scene.objects:
        obj.hide_render = obj not in visual or obj.type in {"LIGHT", "CAMERA"}
    camera = bpy.data.objects.new("g-spec preview camera", bpy.data.cameras.new("g-spec preview"))
    scene.collection.objects.link(camera)
    camera.data.angle = radians(50)
    camera.data.clip_start = min(0.001, span / 1000)
    camera.data.clip_end = max(distance + span * 5, 100)
    scene.camera = camera

    # Workbench uses temporary studio lighting, independent of lights in the source.
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.background_type = "WORLD"
    shading.show_cavity = True
    shading.show_shadows = True
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_x = scene.render.resolution_y = args.resolution
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.use_border = False
    with stage_for(destination) as folder:
        staged = Path(folder) / "views"
        staged.mkdir()
        for name in dict.fromkeys(args.views):
            direction = Vector(VIEWS[name]).normalized()
            camera.location = center + direction * distance
            camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
            camera.data.type = "PERSP" if name == "perspective" else "ORTHO"
            camera.data.ortho_scale = span
            path = staged / f"{name}.png"
            scene.render.filepath = str(path)
            if bpy.ops.render.render(write_still=True) != {"FINISHED"} or not path.is_file():
                raise ValueError(f"Render failed: {name}")
            image = bpy.data.images.load(str(path), check_existing=False)
            if tuple(image.size) != (args.resolution, args.resolution):
                raise ValueError(f"Render output is unreadable or has unexpected dimensions: {name}")
            bpy.data.images.remove(image)
        destination.mkdir()
        try:
            publish_files((image, destination / image.name) for image in staged.iterdir())
        except OSError:
            destination.rmdir()
            raise


if __name__ == "__main__":
    run_cli(main, parser)
