"""Fabrication derivative for the 100 mm N'KaoJai Wave pose. All dimensions are mm."""
from __future__ import annotations

import argparse
from collections import OrderedDict
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

import lib3mf
import manifold3d as m
import numpy as np
from scipy.spatial import ConvexHull
import trimesh

from contact import divide, check_contacts

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT.parent / "source"
sys.path.insert(0, str(SOURCE))
from print_models import floor_regions, require, solid  # Reuse the single-piece print importer.

# The origin of each frame is its flat annular seat. Local +Z points into the
# shell. The flat of each D is on -Y in this frame. R/L are character sides.
FRAMES = {
    "Leg.R": ([-12.00, 2.20, 29.65], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
    "Leg.L": ([14.25, 1.40, 31.24], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
    "Arm.R": ([-27.51, -5.90, 48.25], [[0, 0, 1], [1, 0, 0], [0, 1, 0]]),
    "Arm.L": ([27.01, -7.95, 48.50], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]),
}
FILES = {
    "Shell": "01-Shell", "Leg.R": "02-Leg-R", "Leg.L": "03-Leg-L",
    "Arm.R": "04-Arm-R-wave", "Arm.L": "05-Arm-L",
}
RADIUS, FLAT, LENGTH = 3.30, 2.10, 6.80
COLLAR, CLEARANCE, AXIAL = 4.70, 0.25, 0.55
BEVEL = 0.22
PRECISION = 1e-5
HEIGHT, TRIM = 100.0, 0.10
SEGMENTS = 96
EPS_MM = 0.00005


def frame(name):
    origin, basis = (np.array(x) for x in FRAMES[name])
    return np.column_stack([basis.T, -basis.T @ origin]), np.column_stack([basis, origin])


def join(pieces):
    return m.Manifold.batch_boolean(list(pieces), m.OpType.Add)


def cleaned(shape):
    result = shape.with_precision(PRECISION).remove_degenerates()
    require(result.status() == m.Error.NoError, f"Invalid solid: {result.status()}")
    require(len(result.decompose()) == 1 and result.genus() == 0, "Disconnected shell or handle")
    return result


def load(archive):
    """Match the 100 mm single-piece derivative, including its sole trim."""
    hashed = sha256()
    items = {}
    with TemporaryDirectory() as scratch, ZipFile(archive) as sources:
        for key in sorted(sources.namelist()):
            if key.startswith("parts/Full/") and key.endswith(".stl"):
                path = Path(scratch) / Path(key).name
                data = sources.read(key)
                hashed.update(key.encode("utf-8"))
                hashed.update(data)
                path.write_bytes(data)
                items[path.stem] = solid(path)
    expected = {"Shell", "Face", "Eye.L", "Eye.R", "Smile", "Antenna-Stem", "Antenna-Tip", *FRAMES}
    require(set(items) == expected, f"Unexpected Wave part set. Check {sorted(set(items) ^ expected)}")
    zmin = min(a.bounding_box()[2] for a in items.values())
    zmax = max(a.bounding_box()[5] for a in items.values())
    scale = (HEIGHT + TRIM) / (zmax - zmin)
    offset = -TRIM - scale * zmin
    world = {name: obj.scale((scale,) * 3).translate((0, 0, offset)).as_original()
             for name, obj in items.items()}
    return world, hashed.hexdigest()


def round_section(radius, lo, hi, end_radius=-1):
    return m.Manifold.cylinder(hi-lo, radius, end_radius, SEGMENTS).translate((0, 0, lo))


def d_section(lo, hi, low_extra, high_extra):
    """Taper the curved side and the flat by the same amount."""
    slope = (high_extra - low_extra) / (hi - lo)
    offset = (-FLAT - low_extra + lo * slope) / math.sqrt(1 + slope * slope)
    return round_section(RADIUS + low_extra, lo, hi, RADIUS + high_extra).trim_by_plane(
        (0, 1, slope), offset)


def pocket_entry():
    return d_section(-0.10, 0.32, CLEARANCE + 0.42, CLEARANCE)


def joint():
    root = d_section(-0.05, 0.16, 0.21, 0)
    stem = d_section(0.16, LENGTH - 0.45, 0, 0)
    lead = d_section(LENGTH - 0.45, LENGTH, 0, -0.45)
    collar = round_section(COLLAR, -4.65, -BEVEL)
    edge = round_section(COLLAR, -BEVEL, 0, COLLAR - BEVEL)
    post = join([root, stem, lead, collar, edge])
    counterbore = round_section(COLLAR + CLEARANCE, -8, 0)
    entry = pocket_entry()
    pocket = d_section(0.32, LENGTH + AXIAL, CLEARANCE, CLEARANCE)
    return post, join([counterbore, entry, pocket])


def make_parts(world):
    """Split the original silhouette only after creating the hidden clearances."""
    head = cleaned(join(obj for name, obj in world.items() if name not in FRAMES))
    peg, pocket = joint()
    limbs, cutters, posts, measurements = [], [], [], {}
    for name in FRAMES:
        local, absolute = frame(name)
        limb = world[name]
        if name.startswith("Leg"):
            limb = limb.trim_by_plane((0, 0, 1), 0)
        limbs.append(limb)
        anchor = round_section(COLLAR, -4.65, -4.35)
        require((anchor - limb.transform(local)).volume() < 1e-6, f"{name}: exposed anchor")
        cutters.append(pocket.transform(absolute))
        posts.append(peg.transform(absolute))
        exterior = m.Manifold.cube((35, 35, 35), center=True) - head.transform(local)
        depth = pocket.trim_by_plane((0, 0, 1), 0).min_gap(exterior, 12)
        require(depth > 1.6, f"{name}: socket too close to outer skin")
        measurements[name] = {
            "seat_center_xyz_mm": FRAMES[name][0],
            "insertion_direction": absolute[:, 2].astype(int).tolist(),
            "d_recess_to_original_outer_skin_mm": round(depth, 4),
        }
    for a, b in combinations(cutters, 2):
        require(a.min_gap(b, 12) > 4, "Socket cutters too close")
    entries = join(pocket_entry().transform(frame(name)[1]) for name in FRAMES)
    pack = divide(head, join(limbs), join(cutters), join(posts), entries, FRAMES,
                  world["Face"].original_id())
    check_contacts(pack, FRAMES, measurements, COLLAR - BEVEL)
    return pack, measurements


def test_pair():
    """Flat-sided grip and gauge. The same two solids cut the actual joints."""
    peg, cutter = joint()
    handle = join([round_section(8.2, 0, 0.4, 8.6), round_section(8.6, 0.4, 3),
                   round_section(8.6, 3, 3.4, 8.2)])
    puck = join([round_section(8.2, 0, 0.4, 8.6), round_section(8.6, 0.4, 12.05),
                 round_section(8.6, 12.05, 12.45, 8.2)])
    grip = handle.trim_by_plane((0, 1, 0), -7) + peg.translate((0, 0, 6.75))
    socket = puck.trim_by_plane((0, 1, 0), -7) - cutter.mirror((0, 0, 1)).translate((0, 0, 9.75))
    return {"Gauge-peg": cleaned(grip), "Gauge-pocket": cleaned(socket)}


def to_mesh(shape, white_id):
    raw = shape.to_mesh64()
    xyz = raw.vert_properties[:, :3].astype(np.float32)
    for z in (0, HEIGHT):
        xyz[np.abs(xyz[:, 2]-z) < 1e-4, 2] = z
    triangles = raw.tri_verts.astype(int)
    mesh = trimesh.Trimesh(xyz, triangles, process=False)
    white = np.zeros(len(triangles), dtype=np.uint8)
    for start, stop, idx in zip(raw.run_index, raw.run_index[1:], raw.run_original_id):
        if int(idx) == white_id:
            white[int(start)//3:int(stop)//3] = 1
    return mesh, white


def check_mesh(check, label):
    require(check.is_volume and check.is_watertight and check.is_winding_consistent,
            f"{label}: open or reversed facets")
    require(check.body_count == 1 and check.euler_number == 2, f"{label}: topology")
    require(check.nondegenerate_faces().all() and check.unique_faces().all(),
            f"{label}: degenerate or duplicate triangles")
    angles = np.degrees(check.face_adjacency_angles)
    require(np.isfinite(angles).all() and angles.max() < 165, f"{label}: folded adjacent faces")
    return round(float(angles.max()), 3)


def save_stl(file, mesh):
    mesh.export(file)
    check = trimesh.load_mesh(file, process=True)
    require(len(check.faces) == len(mesh.faces), f"{file.stem}: changed triangle count")
    slope = check_mesh(check, file.stem)
    spec = {"triangles": len(check.faces), "one_watertight_volume": True,
            "max_adjacent_normal_angle_deg": slope,
            "extents_xyz_mm": check.extents.round(3).tolist(),
            "solid_volume_cm3": round(float(check.volume / 1000), 4)}
    return solid(file), spec


TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def three_mf(path, pack):
    """Keep five independent objects in shared assembly coordinates."""
    data = """<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<metadata name="Title">N'KaoJai · Wave · Assembly reference · 100 mm</metadata>
<resources><basematerials id="1">
<base name="KaoJai teal" displaycolor="#11BAA6"/>
<base name="White" displaycolor="#FFFFFF"/>
</basematerials>
"""
    for index, (name, (mesh, colors)) in enumerate(pack.items(), 2):
        data += f'<object id="{index}" type="model" name="{FILES[name]}" pid="1" pindex="0">\n'
        data += "<mesh><vertices>\n"
        data += "".join(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n'
                        for x, y, z in mesh.vertices)
        data += "</vertices><triangles>\n"
        data += "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}" pid="1" p1="{color}"/>\n'
                        for (a, b, c), color in zip(mesh.faces, colors))
        data += "</triangles></mesh></object>\n"
    data += "</resources><build>" + "".join(
        f'<item objectid="{i}"/>' for i in range(2, 2+len(pack))) + "</build></model>"
    with ZipFile(path, "w") as package:
        for name, payload in [("[Content_Types].xml", TYPES), ("_rels/.rels", RELS),
                              ("3D/3dmodel.model", data)]:
            package.writestr(ZipInfo(name), payload, compress_type=ZIP_DEFLATED, compresslevel=7)
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    reader = model.QueryReader("3mf")
    reader.SetStrictModeActive(True)
    reader.ReadFromFile(str(path))
    require(reader.GetWarningCount() == 0, "3MF reader warnings")
    require(model.GetUnit() == lib3mf.ModelUnit.MilliMeter, "Unexpected units")
    objs = model.GetMeshObjects()
    require(objs.Count() == model.GetBuildItems().Count() == 5, "Expected five 3MF components")
    groups = model.GetBaseMaterialGroups()
    require(groups.Count() == 1 and groups.MoveNext(), "Missing material group")
    palette = groups.GetCurrentBaseMaterialGroup().GetAllPropertyIDs()
    expected = {FILES[name]: value for name, value in pack.items()}
    reloaded = {}
    names = {filename: name for name, filename in FILES.items()}
    while objs.MoveNext():
        obj = objs.GetCurrentMeshObject()
        mesh, colors = expected.pop(obj.GetName())
        require(obj.IsValid() and obj.IsManifoldAndOriented(), "Invalid 3MF mesh")
        require(obj.GetTriangleCount() == len(mesh.faces), "Changed triangle count")
        coords = np.array([list(v.Coordinates) for v in obj.GetVertices()])
        require(np.allclose(coords, mesh.vertices, rtol=0, atol=1e-5), "Changed vertex coordinates")
        indices = np.array([list(t.Indices) for t in obj.GetTriangleIndices()])
        require(np.array_equal(indices, mesh.faces), "Changed mesh connectivity")
        restored = trimesh.Trimesh(coords, indices, process=False)
        check_mesh(restored, obj.GetName())
        reloaded[names[obj.GetName()]] = restored, colors
        for prop, color in zip(obj.GetAllTriangleProperties(), colors, strict=True):
            require(set(prop.PropertyIDs) == {palette[color]}, "Wrong 3MF material")
    require(not expected, "3MF missing parts")
    check_contacts(reloaded, FRAMES, {name: {} for name in FRAMES}, COLLAR - BEVEL)


def hit(shape, p, q, axis):
    intersections = shape.ray_cast(p, q)
    require(intersections, f"Missing ray crossing from {p} to {q}")
    return intersections[0].position[axis]


def geometry_check(shell, limb):
    """Read back D and collar clearances in a local socket frame."""
    results = {}
    for label, z in [("peg", 3.10), ("collar", -0.80)]:
        gaps = []
        for i in range(48):
            angle = (i + 0.25) * math.pi / 24
            x, y = math.cos(angle), math.sin(angle)
            start, end = (0, 0, z), (8*x, 8*y, z)
            offset = []
            for obj in (limb, shell):
                ray = obj.ray_cast(start, end)
                require(ray, "Missing peg or wall in joint section")
                p = ray[0].position
                offset.append(math.hypot(p[0], p[1]))
            gaps.append(offset[1]-offset[0])
        require(abs(min(gaps)-CLEARANCE) < 0.005, f"{label}: incorrect radial clearance")
        results[label + "_min_radial_gap_48_rays_mm"] = round(min(gaps), 4)
    flat_peg, flat_body = (hit(a, (0, 0, 3.1), (0, -8, 3.1), 1) for a in (limb, shell))
    require(abs(flat_peg + FLAT) < 0.002 and abs(flat_peg-flat_body-CLEARANCE) < 0.002, "D flat")
    end, bottom = (hit(a, (0, 0, 3), (0, 0, 11), 2) for a in (limb, shell))
    require(abs(end-LENGTH) < 0.002 and abs(bottom-end-AXIAL) < 0.002, "Incorrect pocket depth")
    results["peg_tip_gap_mm"] = round(bottom-end, 4)
    contact = []
    for i in range(24):
        angle = (i+0.5) * np.pi / 12
        p, q = (4.15*math.cos(angle), 4.15*math.sin(angle), -0.6), (
            4.15*math.cos(angle), 4.15*math.sin(angle), 0.6)
        contact.append(hit(shell, p, q, 2) - hit(limb, p, q, 2))
    require(max(map(abs, contact)) < EPS_MM, "Shoulder not seated")
    results["max_abs_seating_error_24_rays_mm"] = round(max(map(abs, contact)), 7)
    return results


def motion_check(moving, others, direction):
    """Check a continuous axial withdrawal, equivalent to the reverse insertion.

    Distances between solids cannot close faster than the distance translated.
    Test each interval midpoint with a clearance at least its half-length.
    """
    axis = int(np.argmax(np.abs(direction)))
    step = 0.32
    distance = 0
    count = 0
    for fixed in others:
        a = np.array(moving.bounding_box()).reshape(2, 3)
        b = np.array(fixed.bounding_box()).reshape(2, 3)
        if any(a[0, i] > b[1, i] or b[0, i] > a[1, i] for i in range(3) if i != axis):
            continue
        travel = b[1, axis] - a[0, axis] if direction[axis] > 0 else a[1, axis] - b[0, axis]
        distance = max(distance, travel)
        # Short initial intervals account for the oblique outer contact.
        span, start = 0.0001, 0.0
        while start < travel:
            offset = start + span/2
            gap = moving.translate(direction * offset).min_gap(fixed, span)
            require(gap + EPS_MM >= span/2, f"Insertion interference at {offset} mm: gap {gap}")
            count += 1
            start += span
            span = min(step, span * 2)
    return {"withdrawal_until_axially_clear_mm": round(distance, 3),
            "intervals_checked": count, "insertion_path_clear": True}


def evaluate(parts, metrics, coupons):
    for name in FRAMES:
        limb = parts[name]
        local, absolute = frame(name)
        metrics[name].update(geometry_check(parts["Shell"].transform(local), limb.transform(local)))
        metrics[name].update(motion_check(limb, [shape for key, shape in parts.items() if key != name],
                                           -absolute[:, 2]))
        print("Fit and insertion checked:", name, flush=True)
    peg = coupons["Gauge-peg"].translate((0, 0, -6.75))
    socket = coupons["Gauge-pocket"].translate((0, 0, -9.75)).mirror((0, 0, 1))
    geometry_check(socket, peg)
    motion_check(peg, [socket], np.array([0, 0, -1]))
    intersections = {(a, b): abs((parts[a]^parts[b]).volume()) for a, b in combinations(parts, 2)}
    require(max(intersections.values()) < 0.0001, "Overlapping solids")
    # This section passes through the front point and the right leg. The
    # rear edge is rounded and must stay above the section plane.
    origin, endpoint = (-14, -32, 23.84), (-14, 32, 23.84)
    shell = [r.position[1] for r in parts["Shell"].ray_cast(origin, endpoint)]
    leg = [r.position[1] for r in parts["Leg.R"].ray_cast(origin, endpoint)]
    require(len(shell) == 2 and len(leg) == 2 and shell[1] < leg[0] < leg[1],
            "Expected one speech tail in front of the right leg")
    raw = parts["Shell"].to_mesh64().vert_properties
    rear_low = raw[raw[:, 1] > 5, 2].min()
    require(rear_low > 24.8, "Protrusion below rear shell")
    return {"joints": metrics, "max_overlap_volume_mm3": round(max(intersections.values()), 7),
            "maximum_withdrawal_step_mm": 0.32, "numerical_allowance_mm": EPS_MM,
            "right_leg_section_mm": {"x": -14, "z": 23.84, "front_lip_y": np.round(shell[:2], 3).tolist(),
                                     "leg_y": np.round(leg, 3).tolist(), "rear_lip": False,
                                     "rear_lowest_vertex_z_for_y_over_5": round(float(rear_low), 3)},
            "test_pair": "Clear insertion and flat shoulder seating"}


def balance(pack):
    meshes = [mesh for mesh, colors in pack.values()]
    vertices = np.vstack([mesh.vertices for mesh in meshes])
    footprint = []
    area = 0
    for mesh in meshes:
        floor = np.all(mesh.vertices[mesh.faces, 2] < 1e-5, axis=1)
        if floor.any():
            require(floor_regions(mesh, floor) == 1, "Each sole must be one flat, continuous patch")
            footprint.append(mesh.vertices[np.unique(mesh.faces[floor]), :2])
            area += mesh.area_faces[floor].sum()
    require(len(footprint) == 2 and area > 500, "Both feet must contact the ground")
    require(abs(vertices[:, 2].min()) < EPS_MM and abs(vertices[:, 2].max()-HEIGHT) < EPS_MM,
            "Assembly height")
    hull = ConvexHull(np.vstack(footprint))
    com = np.average([mesh.center_mass for mesh in meshes], axis=0, weights=[mesh.volume for mesh in meshes])
    margin = -(hull.equations[:, :2] @ com[:2] + hull.equations[:, 2]).max()
    require(margin > 8, "Narrow footprint")
    return {"dimensions_xyz_mm": np.ptp(vertices, axis=0).round(3).tolist(),
            "uniform_solid_center_of_mass_mm": com.round(3).tolist(),
            "foot_contact_mm2": round(float(area), 2), "flat_support_patches": len(footprint),
            "support_margin_mm": round(float(margin), 3),
            "ideal_static_tipping_angle_deg": round(math.degrees(math.atan(margin/com[2])), 2)}


def main(archive, output):
    world, digest = load(archive)
    pieces, metrics = make_parts(world)
    white_id = world["Face"].original_id()
    files, solid_parts, coupon_parts, reports = OrderedDict(), {}, {}, {}
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        root = Path(tmp)
        (root / "Parts").mkdir()
        (root / "Fit-test").mkdir()
        for name in FILES:
            mesh, colors = pieces[name]
            if name == "Shell":
                require(colors.sum() > 1000, "White panel missing")
            files[name] = (mesh, colors)
            path = root / "Parts" / (FILES[name] + ".stl")
            solid_parts[name], reports[name] = save_stl(path, mesh)
        for name, shape in test_pair().items():
            mesh, _ = to_mesh(shape, white_id)
            path = root / "Fit-test" / (name + ".stl")
            coupon_parts[name], reports[name] = save_stl(path, mesh)
        three_mf(root / "Full-assembly.3mf", files)
        results = {"source_full_parts_sha256": digest,
                   "3mf": "Strict lib3mf readback of five oriented solids, coordinates, indices, colors, fold and shared seat checks",
                   "assembly": balance(files), "parts": reports}
        results.update(evaluate(solid_parts, metrics, coupon_parts))
        (root / "Checks.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        for file in root.rglob("*"):
            if file.is_file():
                dest = output / file.relative_to(root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                file.replace(dest)
        print("Saved 5 parts, gauge pair, 3MF and checks to", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=SOURCE / "parts.zip")
    parser.add_argument("--out", type=Path, default=ROOT)
    options = parser.parse_args()
    main(options.archive, options.out)
