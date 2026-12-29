"""Independent Blender checks for all seven STLs and the assembled 3MF in meters."""
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import bmesh
import bpy
from mathutils.bvhtree import BVHTree


def inspect(data, label):
    mesh = bmesh.new()
    mesh.from_mesh(data)
    mesh.faces.ensure_lookup_table()
    mesh.normal_update()
    tree = BVHTree.FromBMesh(mesh)
    crossing = sum(i < j and set(mesh.faces[i].verts).isdisjoint(mesh.faces[j].verts)
                   for i, j in tree.overlap(tree))
    bad_edges = sum(not edge.is_manifold for edge in mesh.edges)
    folds = sum(edge.calc_face_angle(0) >= math.radians(165) for edge in mesh.edges)
    print(label, len(mesh.faces), "triangles,", bad_edges, "nonmanifold edges,",
          crossing, "nonadjacent intersections,", folds, "folded edges")
    mesh.free()
    if bad_edges or crossing or folds:
        raise ValueError(f"Inspect mesh in {label}")


root = Path(__file__).resolve().parents[1]
files = sorted(p for folder in ("Parts", "Fit-test") for p in (root / folder).glob("*.stl"))
if len(files) != 7:
    raise ValueError("Expected five character pieces and two fit-test solids")
for path in files:
    bpy.ops.wm.stl_import(filepath=str(path), use_mesh_validate=False)
    inspect(bpy.context.object.data, path.name)

with ZipFile(root / "Full-assembly.3mf") as package:
    model = ET.fromstring(package.read("3D/3dmodel.model"))
objects = model.findall(".//{*}object")
if model.get("unit") != "millimeter" or len(objects) != 5:
    raise ValueError("Expected five assembly objects in millimeters")
for obj in objects:
    # Use the same scene units and vertex conversion as the animation.
    vertices = [tuple(float(v.get(a)) * 0.001 for a in "xyz") for v in obj.findall(".//{*}vertex")]
    faces = [tuple(int(t.get(a)) for a in ("v1", "v2", "v3")) for t in obj.findall(".//{*}triangle")]
    data = bpy.data.meshes.new(obj.get("name"))
    data.from_pydata(vertices, [], faces)
    inspect(data, "3MF " + obj.get("name"))
