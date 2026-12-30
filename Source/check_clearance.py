"""Run in the shipped Mini or Full master. Check the front speech tail and right leg at 24 fps."""
from mathutils.bvhtree import BVHTree
import bpy

scene = bpy.context.scene
rig = next(obj for obj in scene.objects if obj.type == 'ARMATURE')
shell, leg = scene.objects['Shell'], scene.objects['Leg.R']
# This lower corner is on the viewer's left. The front point clears the leg.
# The leg intentionally overlaps its socket farther back inside the body.
base = rig.data.bones["Shell"].head_local.z - .85
indices = {v.index for v in shell.data.vertices
           if v.co.z < base-.003 and v.co.x < -.19 and v.co.y < -.212}
assert indices, 'Front point is missing'
assert not any(v.co.z < base-.023 and v.co.y > .2 for v in shell.data.vertices), 'Unexpected rear protrusion'
faces = [list(p.vertices) for p in shell.data.polygons if indices.intersection(p.vertices)]
leg_faces = [list(p.vertices) for p in leg.data.polygons]
checked = 0
for action in bpy.data.actions:
    if not any('pose.bones' in curve.data_path for curve in action.fcurves):
        continue
    rig.animation_data.action = action
    gap = float('inf')
    for frame in range(1, int(action.frame_range[1]) + 1):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        head, thigh = [obj.evaluated_get(graph) for obj in (shell, leg)]
        # Compare both meshes in the same coordinate space.
        matrix = thigh.matrix_world.inverted() @ head.matrix_world
        points = [matrix @ v.co for v in head.data.vertices]
        edges = BVHTree.FromPolygons(points, faces)
        shank = BVHTree.FromPolygons([v.co for v in thigh.data.vertices], leg_faces)
        assert not edges.overlap(shank), (action.name, frame, 'lip intersects leg')
        gap = min(gap, min(shank.find_nearest(points[i])[3] for i in indices))
        checked += 1
    # Distances here are sampled at vertices, not exact surface distances.
    print('PASS', action.name, 'front %.4f' % gap, flush=True)
print('Checked', checked, 'frames including repeated end keys')
