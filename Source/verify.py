"""Headless Blender import smoke checks for the distributed character files."""
import os
import bpy,json,bmesh,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for form in os.getenv('FORMS', 'Basic Mini Full').split():
    d=root/form
    info=json.loads((d/'actions.json').read_text())
    for ext in ['blend','fbx','glb','lite']:
        path=str(d/(form+'-Lite.glb' if ext=='lite' else form+'.'+ext))
        if ext=='blend':
            bpy.ops.wm.open_mainfile(filepath=path)
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            imp=bpy.ops.import_scene.fbx if ext=='fbx' else bpy.ops.import_scene.gltf
            imp(filepath=path)
        s=bpy.context.scene
        rigs=[o for o in s.objects if o.type=='ARMATURE']
        assert len(rigs)==1
        rig=rigs[0]
        objs=[o for o in s.objects if o.type=='MESH' and o.find_armature()]
        print('VERIFY',form,ext,len(rig.pose.bones),len(objs),len(bpy.data.actions),[a.name for a in bpy.data.actions][:4],flush=True)
        assert len(objs)==(8 if form=='Basic' else 16)
        assert len(rig.pose.bones)==len(info['controls'])
        if ext!='lite':assert all(o.data.uv_layers for o in objs)
        if ext=='blend' and form!='Basic':
            # Protect the white rim from folding back on itself, and the
            # continuous mitten from developing a sharp notch at the thumb.
            for part,limit in [('Face',90),('Arm.L',40),('Arm.R',40)]:
                mesh=bmesh.new()
                mesh.from_mesh(s.objects[part].data)
                mesh.normal_update()
                assert all(e.is_manifold for e in mesh.edges),part
                peak=math.degrees(max(e.calc_face_angle() for e in mesh.edges))
                mesh.free()
                assert peak<limit,(form,part,'surface crease',peak)
        if form=='Basic':assert not any('Arm.' in b.name or 'Foot.' in b.name for b in rig.pose.bones)
        actions=[a for a in bpy.data.actions if any('pose.bones' in f.data_path for f in a.fcurves)]
        assert len(actions)==len(info['loopFrames']),[a.name for a in actions]
        morphs={k.name for ob in objs if ob.data.shape_keys for k in ob.data.shape_keys.key_blocks[1:]}
        assert morphs=={m for group in info['expressions'].values() for m in group}
        print('CONTROLS',sorted(morphs))
        for key,n in info['loopFrames'].items():
            act=next(a for a in actions if key in a.name)
            assert abs(act.frame_range[1]-act.frame_range[0]-n)<.1,(key,act.frame_range)
            rig.animation_data_create();rig.animation_data.action=act
            def snapshot(t):
                s.frame_set(int(round(t)))
                return [p.matrix.copy() for p in rig.pose.bones]
            a=snapshot(act.frame_range[0]);b=snapshot(act.frame_range[1])
            delta=max(max(abs(row[i]) for row in (p-q) for i in range(4)) for p,q in zip(a,b))
            assert delta<.002,(act.name,delta)
            m=snapshot(act.frame_range[0]+int(n/3))
            assert any((p-q)[i][j]>.00001 or (q-p)[i][j]>.00001 for p,q in zip(a,m) for i in range(4) for j in range(4))
        print('PASS',form,ext,flush=True)
