"""Check stem seating, axial alignment and ball shape in the saved Blender rigs."""
import os
import bpy
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
def xyz(v):
    return np.asarray(tuple(v),dtype=float)

def angle(a,b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b)))

for form in os.getenv('FORMS', 'Basic Mini Full').split():
    bpy.ops.wm.open_mainfile(filepath=str(root/form/(form+'.blend')))
    scene=bpy.context.scene
    rig=next(obj for obj in scene.objects if obj.type=='ARMATURE')
    shell,post,ball=(rig.pose.bones[k] for k in ('Shell','Antenna','Tip'))
    assert post.parent==shell and ball.parent==post
    length=np.linalg.norm(xyz(ball.bone.head_local)-xyz(post.bone.head_local))
    meshes=[scene.objects[k] for k in ('Shell','Antenna • Stem','Antenna • Tip')]
    faces=[[list(poly.vertices) for poly in mesh.data.polygons] for mesh in meshes]
    for action in bpy.data.actions:
        if not any('pose.bones' in c.data_path for c in action.fcurves):continue
        rig.animation_data.action=action
        lean=drift=error=0.
        for frame in range(1,int(action.frame_range[1])+1):
            scene.frame_set(frame)
            dg=bpy.context.evaluated_depsgraph_get()
            trees=[BVHTree.FromPolygons([v.co for v in obj.evaluated_get(dg).data.vertices],polys)
                   for obj,polys in zip(meshes,faces)]
            assert trees[0].overlap(trees[1]) and trees[1].overlap(trees[2]),(form,action.name,frame)
            up=np.asarray(shell.matrix.to_3x3(),float)[:,2]
            axis=xyz(ball.head)-xyz(post.head)
            lean=max(lean,angle(up,axis))
            if action.name=='Bounce':
                assert angle([0,0,1],axis)<.0002
            anchor=shell.matrix @ shell.bone.matrix_local.inverted() @ post.bone.head_local
            drift=max(drift,np.linalg.norm(xyz(anchor)-xyz(post.head)),abs(np.linalg.norm(axis)-length))
            for bone in (post,ball):
                linear=np.asarray(bone.matrix.to_3x3(),float)
                error=max(error,np.max(abs(linear.T@linear-np.eye(3))))
        allowed={'Think':.551,'LookAround':.651}.get(action.name,.0002)
        print(f'{form} {action.name} {frame} samples | angle {lean:.6f} deg | mount or length drift {drift:.8f} | scale error {error:.8f}',flush=True)
        assert lean<allowed and drift<.00001 and error<.00001
