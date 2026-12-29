"""Optional independent STL check: blender -b -t 1 --factory-startup -P check_intersections.py"""
from pathlib import Path
import bmesh
import bpy
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[3]
for form in ["Basic", "Full"]:
    path = root / form / "Print" / f"{form}-100mm.stl"
    bpy.ops.wm.stl_import(filepath=str(path), use_mesh_validate=False)
    mesh = bmesh.new()
    mesh.from_mesh(bpy.context.object.data)
    mesh.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(mesh)
    intersections = [(i, j) for i, j in tree.overlap(tree) if i < j
                     and set(mesh.faces[i].verts).isdisjoint(mesh.faces[j].verts)]
    bad_edges = sum(not edge.is_manifold for edge in mesh.edges)
    print(form, len(mesh.faces), "facets,", bad_edges, "nonmanifold edges,",
          len(intersections), "nonadjacent triangle intersections")
    mesh.free()
    if bad_edges or intersections:
        raise ValueError(f"{form}: inspect print mesh")
