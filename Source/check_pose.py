"""Verify waving mitten clearance and both planted soles in the Full master."""
import bpy
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
rig = next(obj for obj in scene.objects if obj.type == 'ARMATURE')
head = scene.objects['Shell']
arm = scene.objects['Arm.R']
legs = [scene.objects['Leg.' + side] for side in ('L','R')]
# Forearm and mitten below the elbow in bind pose. Exclude the shoulder seat.
shell_faces = [list(p.vertices) for p in head.data.polygons]
distal = {v.index for v in arm.data.vertices if v.co.z < 1.21}
hand_faces = [list(p.vertices) for p in arm.data.polygons
              if all(i in distal for i in p.vertices)]
assert distal and hand_faces
for action in ['Wave','Hello']:
    clip=bpy.data.actions[action]
    rig.animation_data.action=clip
    gap=float('inf')
    foot_drift=0
    n=0
    anchors={}
    for frame in range(1, int(clip.frame_range[1]) + 1):
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        def points(obj):
            ob=obj.evaluated_get(dg)
            mat=ob.matrix_world
            return [mat @ v.co for v in ob.data.vertices]
        palm=points(arm)
        shell=BVHTree.FromPolygons(points(head),shell_faces)
        thumb=BVHTree.FromPolygons(palm,hand_faces)
        assert not shell.overlap(thumb), (action,frame,'hand touches shell')
        gap=min(gap,min(shell.find_nearest(palm[i])[3] for i in distal))
        for leg in legs:
            vertices=points(leg)
            contacts={i:p for i,p in enumerate(vertices) if abs(p.z)<1e-5}
            assert len(contacts)>=50 and min(p.z for p in vertices)>=-1e-5
            if frame==1:anchors[leg.name]=contacts
            foot_drift=max(foot_drift,max((vertices[i]-p).length for i,p in anchors[leg.name].items()))
        n+=1
    assert foot_drift<1e-5, (action,foot_drift)
    print('PASS',action,'samples',n,'hand gap at vertices',round(gap,5),'maximum sole displacement',foot_drift)
