"""Blender scene selection, measurement and round-trip comparison."""

import argparse
import math
from pathlib import Path
import sys

try:
    import bpy
except ModuleNotFoundError:
    raise SystemExit("Run this script with Blender in background mode. See asset-3d/README.md.") from None

from _asset_paths import input_file

BLEND_LIMIT = 1024 ** 3
GEOMETRY_TYPES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}


def cli(description):
    return argparse.ArgumentParser(description=description)


def arguments(parser):
    if "--" not in sys.argv:
        parser.error("Supply script arguments after Blender's -- separator.")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def loaded_source():
    if not bpy.data.filepath:
        raise ValueError("Load a valid .blend before --python.")
    return input_file(bpy.data.filepath, BLEND_LIMIT)


def collection_objects(name, required=False):
    def collections(root):
        yield root
        for child in root.children:
            yield from collections(child)

    for collection in collections(bpy.context.scene.collection):
        if collection.name == name:
            return set(collection.all_objects)
    if required:
        raise ValueError(f"Collection is absent from the active scene: {name}")
    return set()


def roles(visual):
    if visual in {"COLLISION", "PREVIEW"}:
        raise ValueError("Visual collection must be distinct from COLLISION and PREVIEW.")
    groups = {
        "visual": collection_objects(visual, required=True),
        "collision": collection_objects("COLLISION"),
        "preview": collection_objects("PREVIEW"),
    }
    for role, objects in groups.items():
        overlap = objects & set.union(*(other for name, other in groups.items() if name != role))
        if overlap:
            names = ", ".join(sorted(obj.name for obj in overlap))
            raise ValueError(f"Objects belong to multiple role collections: {names}")
    return groups


def export_objects(objects, excluded):
    allowed = {"MESH", "EMPTY"}
    selected = set()
    for obj in objects:
        if obj.type in {"LIGHT", "CAMERA"}:
            continue
        current = obj
        while current is not None:
            if current in excluded or current.type not in allowed:
                raise ValueError(f"Unsupported export object or excluded ancestor: {current.name} ({current.type})")
            if current not in objects and current.type != "EMPTY":
                raise ValueError(f"Geometry parent is outside the selected role: {current.name}")
            selected.add(current)
            current = current.parent
    if not any(obj.type == "MESH" for obj in selected):
        raise ValueError("Export requires mesh geometry in the selected collection.")
    return selected


def scale_meters():
    units = bpy.context.scene.unit_settings
    return units.scale_length if units.system != "NONE" else 1.0


def material_factors(material):
    """Measure simple Principled materials that can be compared across glTF."""
    if material.node_tree is None:
        return {}
    shaders = [node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED"]
    if len(shaders) != 1:
        return {}
    shader = shaders[0]
    factors = {}
    for name in ("Base Color", "Metallic", "Roughness"):
        socket = shader.inputs.get(name)
        if socket is not None and not socket.is_linked:
            value = socket.default_value
            factors[name] = list(value)[:3] if name == "Base Color" else [value]
    return factors


def measure(objects, scale=1.0):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    lower = [math.inf] * 3
    upper = [-math.inf] * 3
    data = []
    triangles = 0
    factors = {}
    for obj in sorted(objects, key=lambda item: item.name):
        evaluated = obj.evaluated_get(depsgraph)
        matrix = evaluated.matrix_world
        count = 0
        materials = []
        if obj.type in GEOMETRY_TYPES:
            mesh = evaluated.to_mesh()
            if mesh is not None:
                try:
                    mesh.calc_loop_triangles()
                    count = len(mesh.loop_triangles)
                    slots = {face.material_index for face in mesh.polygons}
                    used = [mesh.materials[slot] for slot in slots
                            if slot < len(mesh.materials) and mesh.materials[slot] is not None]
                    materials = sorted({material.name for material in used})
                    for material in used:
                        if material.name not in factors:
                            factors[material.name] = material_factors(material)
                    for vertex in mesh.vertices:
                        point = matrix @ vertex.co
                        for axis, value in enumerate(point):
                            value *= scale
                            lower[axis] = min(lower[axis], value)
                            upper[axis] = max(upper[axis], value)
                finally:
                    evaluated.to_mesh_clear()
        triangles += count
        data.append({
            "name": obj.name,
            "type": obj.type,
            "parent": obj.parent.name if obj.parent else None,
            "marker": obj.type == "EMPTY",
            "pivot_m": [value * scale for value in matrix.translation],
            "rotation_quaternion": list(matrix.to_quaternion()),
            "scale": list(matrix.to_scale()),
            "matrix_world": [list(row) for row in matrix],
            "triangles": count,
            "materials": materials,
        })
    bounds = None
    if all(math.isfinite(value) for value in lower + upper):
        bounds = {"min": lower, "max": upper, "dimensions": [hi - lo for lo, hi in zip(lower, upper)]}
    return {"bounds_m": bounds, "triangles": triangles, "objects": data,
            "material_factors": dict(sorted(factors.items()))}


def require_geometry(metrics):
    if metrics["bounds_m"] is None or not metrics["triangles"]:
        raise ValueError("Selected collection has no measurable surface geometry.")


def compare_measurements(expected, actual, tolerance, transform_tolerance):
    def close_vectors(left, right, slack):
        return len(left) == len(right) and all(abs(a - b) <= slack for a, b in zip(left, right))

    for edge in ("min", "max"):
        if not close_vectors(expected["bounds_m"][edge], actual["bounds_m"][edge], tolerance):
            raise ValueError(f"Reimported bounds {edge} differ from source: {actual['bounds_m'][edge]}")
    if expected["triangles"] != actual["triangles"]:
        raise ValueError("Reimported triangle count differs from source.")
    imported_objects = {obj["name"]: obj for obj in actual["objects"]}
    if set(imported_objects) != {obj["name"] for obj in expected["objects"]}:
        raise ValueError("Reimported object and marker names differ from source.")
    for obj in expected["objects"]:
        name = obj["name"]
        imported = imported_objects[name]
        for key in ("parent", "type", "materials", "triangles"):
            if obj[key] != imported[key]:
                raise ValueError(f"Reimported {name}: {key} differs from source.")
        if not close_vectors(obj["pivot_m"], imported["pivot_m"], tolerance):
            raise ValueError(f"Reimported {name}: pivot differs from source.")
        for row, imported_row in zip(obj["matrix_world"][:3], imported["matrix_world"][:3]):
            if not close_vectors(row[:3], imported_row[:3], transform_tolerance):
                raise ValueError(f"Reimported {name}: orientation or scale differs from source.")
    for name, factors in expected["material_factors"].items():
        imported = actual["material_factors"].get(name, {})
        for feature, values in factors.items():
            if not close_vectors(values, imported.get(feature, ()), 1e-4):
                raise ValueError(f"Reimported material {name}: {feature} differs from source.")
