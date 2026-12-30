"""Build a 100 mm print from overlapping, individually closed world-space STLs.

Run from a directory containing the input and output roots:
    python print_models.py --parts parts --out NKaoJai
By default the inputs are parts/{Basic,Full}/*.stl. Use --form Mini with
parts/Mini/*.stl for the compact form. All forms are Z-up with front -Y
and X/Y centered on the shell. Use Face or White in names for white.
Eye and mouth take precedence.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

import lib3mf
import manifold3d as m
import numpy as np
from scipy.spatial import ConvexHull
import trimesh


def require(ok, message):
    if not ok:
        raise ValueError(message)


def surface(name):
    label = name.casefold()
    if any(key in label for key in ("eye", "smile", "mouth", "teal", "shell")):
        return 0
    return int("face" in label or "white" in label or "plinth" in label)


def solid(path):
    mesh = trimesh.load_mesh(path, process=True)
    require(np.isfinite(mesh.vertices).all(), f"{path} has non-finite coordinates")
    if not mesh.is_winding_consistent or mesh.volume < 0:
        mesh.fix_normals(multibody=True)
    if not mesh.is_volume:
        mesh.update_faces(mesh.unique_faces() & mesh.nondegenerate_faces())
        mesh.remove_unreferenced_vertices()
        mesh.fix_normals(multibody=True)
    require(mesh.is_volume, f"{path.name} must be a closed volume")
    shape = m.Manifold(m.Mesh64(
        np.ascontiguousarray(mesh.vertices, dtype=np.float64),
        np.ascontiguousarray(mesh.faces, dtype=np.uint64)))
    require(shape.status() == m.Error.NoError, f"{path.name}: {shape.status()}")
    return shape


def plinth():
    """A 52 mm disk with a 3.6 mm crown, a coved neck and a hidden overlap."""
    profile = [(0, 0), (25.2, 0), (26, 0.8), (26, 1.8)]
    def arc(x, z, radius, first, last):
        for angle in np.radians(np.linspace(first, last, 13))[1:]:
            profile.append((x + radius * np.cos(angle), z + radius * np.sin(angle)))
    arc(24.2, 1.8, 1.8, 0, 90)
    profile.append((8.7, 3.6))
    arc(8.7, 6.8, 3.2, -90, -180)
    profile.extend([(5.5, 21), (0, 21)])
    return m.Manifold.revolve(m.CrossSection([profile]), 144).translate((0, 1.5, 0))


def build(parts, form, sole_trim):
    paths = sorted((parts / form).glob("*.stl"))
    require(paths, f"No component STLs in {parts / form}")
    # Extracting a new archive over a previous build can leave the four
    # moving joint covers behind. Fusing them creates ridges at the joints.
    covers = [path.name for path in paths if path.stem.startswith(("Socket.Leg.", "Socket.Arm."))]
    require(not covers, f"Found animation covers in {form}: {covers}. Extract into an empty folder.")
    items = {path.stem: solid(path) for path in paths}
    low = min(sh.bounding_box()[2] for sh in items.values())
    high = max(sh.bounding_box()[5] for sh in items.values())
    z0 = 9.5 if form == "Basic" else -sole_trim
    factor = (100 - z0) / (high - low)
    shift = (0, 0, z0 - low * factor)
    solids = {name: sh.scale((factor,) * 3).translate(shift).as_original()
              for name, sh in items.items()}
    if form == "Basic":
        solids["Plinth"] = plinth().as_original()
    names = {sh.original_id(): name for name, sh in solids.items()}
    shape = m.Manifold.batch_boolean(list(solids.values()), m.OpType.Add)
    if form != "Basic" and sole_trim > 0:
        shape = shape.trim_by_plane((0, 0, 1), 0)
    # Trim sub-micron slivers before conversion to binary STL single precision.
    shape = shape.with_precision(1e-5).remove_degenerates()
    require(shape.status() == m.Error.NoError, f"Union: {shape.status()}")
    bodies = shape.decompose()
    if len(bodies) != 1:
        for body in bodies:
            sources = set(names.get(idx, "trimmed") for idx in body.to_mesh64().run_original_id)
            print(f"{body.volume():.4f} mm³: {sorted(sources)}")
        raise ValueError("Disconnected parts or internal shells")
    mesh = shape.to_mesh64()
    vertices = mesh.vert_properties[:, :3].astype(np.float32)
    vertices[np.abs(vertices[:, 2]) < 1e-4, 2] = 0
    vertices[np.abs(vertices[:, 2] - 100) < 1e-4, 2] = 100
    faces = mesh.tri_verts.astype(int)
    colors = np.zeros(len(faces), dtype=int)
    patches = Counter()
    for first, last, idx in zip(mesh.run_index, mesh.run_index[1:], mesh.run_original_id):
        key = names.get(idx, "Soles")
        start, stop = int(first) // 3, int(last) // 3
        colors[start:stop] = surface(key)
        patches[key] += stop - start
    require(set(colors) == {0, 1}, "Expected teal and white surfaces")
    print("Triangles by part", dict(patches))
    return trimesh.Trimesh(vertices, faces, process=False), colors


def write_3mf(path, mesh, colors, form):
    """Core 3MF, one connected object with per-triangle base material IDs."""
    content = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""
    model = f"""<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<metadata name="Title">N'KaoJai · {form} · 100 mm</metadata>
<resources>
<basematerials id="1">
<base name="KaoJai teal" displaycolor="#11BAA6"/>
<base name="White" displaycolor="#FFFFFF"/>
</basematerials>
<object id="2" type="model" name="N'KaoJai {form}" pid="1" pindex="0">
<mesh><vertices>
"""
    model += "".join(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n'
                     for x, y, z in mesh.vertices)
    model += "</vertices><triangles>\n"
    model += "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}" pid="1" p1="{color}"/>\n'
                     for (a, b, c), color in zip(mesh.faces, colors))
    model += """</triangles></mesh></object></resources>
<build><item objectid="2"/></build></model>"""
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=7) as package:
        package.writestr("[Content_Types].xml", content)
        package.writestr("_rels/.rels", rels)
        package.writestr("3D/3dmodel.model", model)


def check_3mf(path, mesh, colors):
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    reader = model.QueryReader("3mf")
    reader.SetStrictModeActive(True)
    reader.ReadFromFile(str(path))
    require(not reader.GetWarningCount(), "3MF read warnings")
    require(model.GetUnit() == lib3mf.ModelUnit.MilliMeter, "Unexpected units")
    require(model.GetBuildItems().Count() == 1, "Unexpected build item count")
    meshes = model.GetMeshObjects()
    require(meshes.Count() == 1 and meshes.MoveNext(), "Expected one mesh")
    obj = meshes.GetCurrentMeshObject()
    require(obj.IsValid() and obj.IsManifoldAndOriented(), "Invalid 3MF mesh")
    require(obj.GetTriangleCount() == len(mesh.faces), "3MF triangle count changed")
    require(obj.GetVertexCount() == len(mesh.vertices), "3MF vertex count changed")
    mats = model.GetBaseMaterialGroups()
    require(mats.Count() == 1 and mats.MoveNext(), "Unexpected material count")
    group = mats.GetCurrentBaseMaterialGroup()
    palette = group.GetAllPropertyIDs()
    require(len(palette) == 2, "Both colors required")
    for prop, label in zip(obj.GetAllTriangleProperties(), colors, strict=True):
        require(set(prop.PropertyIDs) == {palette[label]}, "Material mismatch")


def floor_regions(mesh, contact):
    """Count connected, solid contact patches with no holes in the sole."""
    surface = trimesh.Trimesh(mesh.vertices, mesh.faces[contact], process=False)
    surface.remove_unreferenced_vertices()
    count = surface.body_count
    require(count == surface.euler_number, "Unexpected recess in the contact plane")
    return count


def check_stl(path, expected_count, form):
    mesh = trimesh.load_mesh(path, process=True)
    require(mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent, "STL is open")
    require(mesh.body_count == 1 and mesh.euler_number == 2, "Unexpected shells or handles")
    require(len(mesh.faces) == expected_count, "STL face count changed")
    require(np.all(mesh.nondegenerate_faces()), "Degenerate facets in STL")
    require(np.all(mesh.unique_faces()), "Duplicate facets in STL")
    require(np.isclose(mesh.bounds[0][2], 0) and np.isclose(mesh.bounds[1][2], 100), "Wrong height")
    floor = mesh.vertices[:, 2] < 1e-5
    contact = np.all(floor[mesh.faces], axis=1)
    area = mesh.area_faces[contact].sum()
    require(area > 160, "Limited build plate contact")
    patches = floor_regions(mesh, contact)
    require(patches == (1 if form == "Basic" else 2), "Unexpected support patches")
    max_angle = float(np.degrees(mesh.face_adjacency_angles).max())
    require(max_angle < 165, "Folded facets in STL")
    points = mesh.vertices[np.unique(mesh.faces[contact]), :2]
    hull = ConvexHull(points)
    com = mesh.center_mass
    margin = -(hull.equations[:, :2] @ com[:2] + hull.equations[:, 2]).max()
    require(margin > 8, "Low static stability")
    return {
        "units": "mm", "dimensions_xyz_mm": mesh.extents.round(3).tolist(),
        "triangles": len(mesh.faces), "watertight": True, "connected_bodies": 1,
        "volume_cm3": round(float(mesh.volume / 1000), 3),
        "floor_contact_mm2": round(float(area), 3), "flat_support_patches": patches,
        "max_adjacent_normal_angle_deg": round(max_angle, 3),
        "homogeneous_center_of_mass_mm": com.round(3).tolist(),
        "margin_to_support_hull_mm": round(float(margin), 3),
        "ideal_static_tip_angle_deg": round(math.degrees(math.atan(margin / com[2])), 2),
        "check_3mf": "lib3mf strict, oriented, per-triangle materials verified",
    }


def output(parts, out, form, sole_trim):
    mesh, colors = build(parts, form, sole_trim)
    target = out / form / "Print"
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as scratch:
        base = Path(scratch) / f"{form}-100mm"
        stl, three = base.with_suffix(".stl"), base.with_suffix(".3mf")
        mesh.export(stl)
        result = check_stl(stl, len(mesh.faces), form)
        write_3mf(three, mesh, colors, form)
        check_3mf(three, mesh, colors)
        result["teal_triangles"] = int((colors == 0).sum())
        result["white_triangles"] = int((colors == 1).sum())
        report = base.with_suffix(".json")
        report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(form, result)
        for generated in (stl, three, report):
            generated.replace(target / generated.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parts", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--form", choices=["Basic", "Mini", "Full"])
    parser.add_argument("--sole-trim", type=float,
                        help="Flat sole trim in mm (Full 0.10, Mini 0.80)")
    args = parser.parse_args()
    forms = [args.form] if args.form else ["Basic", "Full"]
    for label in forms:
        # Mini's rounded feet need a wider contact patch under the shell.
        trim = 0.80 if label == "Mini" else 0.10
        output(args.parts, args.out, label, trim if args.sole_trim is None else args.sole_trim)
    if not args.form or args.form == "Mini":
        source = args.out / (args.form or "Full") / "Print" / "source"
        source.mkdir(parents=True, exist_ok=True)
        with ZipFile(source / "parts.zip", "w", compression=ZIP_DEFLATED, compresslevel=7) as archive:
            for component in sorted(args.parts.glob("*/*.stl")):
                if component.parent.name in forms:
                    archive.write(component, f"parts/{component.parent.name}/{component.name}")
