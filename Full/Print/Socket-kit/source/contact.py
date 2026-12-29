"""Share identical triangulation across the four curved and annular seats.

Build exposed surfaces, the mating shell contours and the flat lands separately.
Give shell and limb matching copies of the two contact patches with opposing
winding. This avoids splitting through coincident surfaces at the counterbore.
"""
import numpy as np
import trimesh


def arrays(shape):
    src = shape.to_mesh64()
    vertices = src.vert_properties[:, :3].astype(np.float32).astype(float)
    # Snap only the outer assembly limits after float32 conversion.
    for z in (0, 100):
        vertices[np.abs(vertices[:, 2] - z) < 1e-4, 2] = z
    labels = np.zeros(shape.num_tri(), dtype=int)
    for start, stop, key in zip(src.run_index, src.run_index[1:], src.run_original_id):
        labels[int(start)//3:int(stop)//3] = key
    return vertices, src.tri_verts.astype(int), labels


def boundary(data, key):
    vertices, faces, labels = data
    patch = faces[labels == key]
    edges = np.vstack([patch[:, [0, 1]], patch[:, [1, 2]], patch[:, [2, 0]]])
    edges, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    edges = edges[counts == 1]
    return edges, {tuple(vertices[i]) for i in np.unique(edges)}


def conform(data, key, target, incident):
    """Match collinear perimeter samples on a solid (2 faces) or open patch (1)."""
    points, faces, labels = data
    edges, present = boundary(data, key)
    extra = sorted(target - present)
    if not extra:
        return data
    points = np.vstack((points, extra))
    faces, labels = faces.tolist(), labels.tolist()
    for at in range(len(points)-len(extra), len(points)):
        starts = points[edges[:, 0]]
        vectors = points[edges[:, 1]] - starts
        rel = points[at] - starts
        fraction = np.clip(np.sum(rel*vectors, axis=1) / np.sum(vectors*vectors, axis=1), 0, 1)
        distance = np.linalg.norm(rel - fraction[:, None]*vectors, axis=1)
        j = int(distance.argmin())
        if distance[j] > 0.00001 or not 0 < fraction[j] < 1:
            raise ValueError("Contact outlines do not agree after STL conversion")
        p, q = map(int, edges[j])
        adjacent = [i for i, tri in enumerate(faces) if p in tri and q in tri]
        if len(adjacent) != incident:
            raise ValueError("Nonmanifold contact edge")
        for i in adjacent:
            a, b, c = faces[i]
            while {a, b} != {p, q}:
                a, b, c = b, c, a
            faces[i] = [a, at, c]
            faces.append([at, b, c])
            labels.append(labels[i])
        edges[j] = (p, at)
        edges = np.vstack((edges, (at, q)))
    return points, np.asarray(faces), np.asarray(labels)


def improve_aspect(points, faces, labels, key):
    """Turn very thin internal diagonals without changing the contact boundary."""
    patch = np.flatnonzero(labels == key)
    # A chain of nearly collinear points can fan out from a single long
    # edge. After turning one diagonal, revisit its new neighbors.
    while turn_slivers(points, faces, patch):
        pass


def turn_slivers(points, faces, patch):
    changed = False
    tris = points[faces[patch]]
    areas2 = np.linalg.norm(np.cross(tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0]), axis=1)
    spans = np.linalg.norm(tris-np.roll(tris, 1, axis=1), axis=2).max(axis=1)
    candidates = np.flatnonzero(areas2 < spans * 0.0001)
    for i in patch[candidates[np.argsort(-spans[candidates])]]:
        tri = points[faces[i]]
        lengths = np.linalg.norm(tri-np.roll(tri, -1, axis=0), axis=1)
        j = int(lengths.argmax())
        a, b, c = np.roll(faces[i], -j)
        area2 = np.linalg.norm(np.cross(points[b]-points[a], points[c]-points[a]))
        if area2 / lengths[j] >= 0.0001:
            continue
        adjacent = patch[(faces[patch] == a).any(1) & (faces[patch] == b).any(1)]
        if len(adjacent) != 2:
            continue
        other = next(index for index in adjacent if index != i)
        d = next(k for k in faces[other] if k not in (a, b))
        if np.any((faces == c).any(1) & (faces == d).any(1)):
            continue
        normal = np.cross(points[a]-points[b], points[d]-points[b])
        na = np.cross(points[a]-points[c], points[d]-points[c])
        nb = np.cross(points[b]-points[d], points[c]-points[d])
        if np.dot(na, normal) <= 0 or np.dot(nb, normal) <= 0:
            continue
        # Only improve the smaller of the two triangle areas. Every
        # accepted change thus strictly increases the sorted area list.
        if min(np.linalg.norm(na), np.linalg.norm(nb)) > area2 * 1.05:
            faces[i] = [c, a, d]
            faces[other] = [d, b, c]
            changed = True
    return changed


def unify_edges(head, limbs):
    """Snap sub-tolerance edges on the common shell and limb boundary together."""
    from scipy.spatial import cKDTree
    points = np.vstack((head[0], limbs[0]))
    unique, mapping = np.unique(points, axis=0, return_inverse=True)
    for a, b in sorted(cKDTree(unique).query_pairs(1e-5)):
        unique[b] = unique[a]
    snapped = unique[mapping.ravel()]
    def welded(coords, data):
        xyz, ids = np.unique(coords, axis=0, return_inverse=True)
        faces = ids.ravel()[data[1]]
        keep = (faces != np.roll(faces, 1, axis=1)).all(axis=1)
        return xyz, faces[keep], data[2][keep]

    # Collapse vertices and the zero-length edges caused by rounding before
    # flipping diagonals. Otherwise a collapsed triangle can hide its neighbor.
    return welded(snapped[:len(head[0])], head), welded(snapped[len(head[0]):], limbs)


def select(data, mask):
    vertices, triangles, labels = data
    return vertices, triangles[mask], labels[mask]


def merge(*groups):
    vertices, faces, labels = zip(*groups)
    offsets = np.cumsum([0] + [len(a) for a in vertices[:-1]])
    xyz, indices = np.unique(np.vstack(vertices), axis=0, return_inverse=True)
    triangles = np.vstack([t + offset for t, offset in zip(faces, offsets)])
    return xyz, indices.ravel()[triangles], np.concatenate(labels)


def flat_contact(posts, entries, frames):
    """Clip the post end faces by the D-shaped pocket lead-in at the seat.

    The bearing land ends at the peg bevel. The larger, exposed counterbore
    floor outside that radius belongs to the shell alone.
    """
    cap = arrays(posts - entries)
    xyz = cap[0][cap[1]]
    on_seat = np.zeros(len(xyz), bool)
    for center, basis in frames.values():
        axis = np.asarray(basis)[:, 2]
        on_seat |= np.abs((xyz - center) @ axis).max(axis=1) < 1e-5
    return select(cap, on_seat & (cap[2] == posts.original_id()))


def seal(exterior, contact):
    xyz, triangles, labels = merge(exterior, contact)
    mesh = trimesh.Trimesh(xyz, triangles, process=False)
    # Single-precision output can collapse a very short edge to one point.
    mesh.merge_vertices(digits_vertex=8)
    keep = mesh.nondegenerate_faces()
    mesh.update_faces(keep)
    mesh.remove_unreferenced_vertices()
    if not mesh.is_volume:
        raise ValueError("Invalid seam between mating and exposed surfaces")
    return mesh, labels[keep]


def divide(shell, limbs, sockets, posts, entries, frames, white_id):
    # Assign unique source IDs to each Boolean operand. Preserve the original
    # shell IDs on the exposed silhouette to retain the white inset.
    tool = shell.as_original()
    limbs, sockets, posts = (obj.as_original() for obj in (limbs, sockets, posts))
    blank = (shell + limbs) - (tool ^ (sockets - posts))
    key = -1
    xyz, faces, labels = arrays(blank)
    belongs_to_limb = np.isin(labels, [tool.original_id(), limbs.original_id(), posts.original_id()])
    exterior = xyz, faces, np.where(belongs_to_limb, key, labels)

    # Curved seat against the body, then flat shoulder inside the socket.
    # Both surfaces are oriented outward from the limbs.
    trimmed = arrays((limbs - tool) - sockets)
    curved = select(trimmed, trimmed[2] == tool.original_id())
    land = flat_contact(posts, entries, frames)
    surface = merge(curved, land)
    surface[2][:] = key

    perimeter = boundary(exterior, key)[1]
    exterior = conform(exterior, key, boundary(surface, key)[1], incident=2)
    surface = conform(surface, key, perimeter, incident=1)
    exterior, surface = unify_edges(exterior, surface)
    improve_aspect(*surface, key)
    improve_aspect(*exterior, key)
    mask = exterior[2] == key
    improve_aspect(exterior[0], exterior[1], ~mask, True)
    reverse = surface[0], surface[1][:, ::-1], surface[2]
    body, colors = seal(select(exterior, ~mask), reverse)
    pieces, _ = seal(select(exterior, mask), surface)
    if body.body_count != 1 or pieces.body_count != 4:
        raise ValueError("Expected one shell and four sealed limbs")
    pack = {"Shell": (body, (colors == white_id).astype(np.uint8))}
    for part in pieces.split(only_watertight=False, repair=False):
        kind = "Leg" if part.bounds[0, 2] < 0.01 else "Arm"
        name = kind + (".R" if part.center_mass[0] < 0 else ".L")
        if name in pack:
            raise ValueError(f"Duplicate limb {name}")
        pack[name] = part, np.zeros(len(part.faces), dtype=np.uint8)
    return pack


def check_contacts(pack, frames, metrics, land_radius):
    """Identify shared faces by their identical vertices in the saved precision."""
    def tag(triangle):
        return tuple(sorted(map(tuple, triangle.tolist())))
    shell = pack["Shell"][0]
    exterior = {tag(triangle): i for i, triangle in enumerate(shell.triangles)}
    for name, (center, basis) in frames.items():
        mesh = pack[name][0]
        contacts = np.array([exterior.get(tag(t), -1) for t in mesh.triangles])
        shared = contacts >= 0
        axis = np.array(basis)[:, 2]
        normals = mesh.face_normals[shared]
        other = shell.face_normals[contacts[shared]]
        if not np.allclose(normals, -other, atol=1e-5) or (normals @ axis).min() <= 0:
            raise ValueError(f"{name}: opposing contact or undercut")
        curved = shared & (((mesh.triangles_center - center) @ axis) < -0.1)
        land = shared & ~curved
        outer, inner = (float(mesh.area_faces[mask].sum()) for mask in (curved, land))
        if outer < 45 or inner < 17:
            raise ValueError(f"{name}: inadequate seating area")
        seat = (mesh.triangles[land] - center) @ np.asarray(basis)
        radius = np.linalg.norm(seat[:, :, :2], axis=2).max()
        if abs(radius - land_radius) > 1e-5 or np.abs(seat[:, :, 2]).max() > 1e-5:
            raise ValueError(f"{name}: wrong bearing land radius or height")
        metrics[name].update({
            "matching_curved_triangles": int(curved.sum()), "external_seat_gap_mm": 0.0,
            "matching_flat_triangles": int(land.sum()), "flat_contact_radius_mm": round(float(radius), 4),
            "curved_contact_mm2": round(outer, 3), "annular_contact_mm2": round(inner, 3),
        })
