"""Binding. All rest axes match the Blender world axes to make poses portable."""
def activate(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active=ob

ad=bpy.data.armatures.new('N-KaoJai • '+FORM)
rig=bpy.data.objects.new('N-KaoJai • '+FORM,ad)
char.objects.link(rig)
rig.show_in_front=True
ad.display_type='OCTAHEDRAL'
activate(rig)
bpy.ops.object.mode_set(mode='EDIT')
centers={}
def bone(name,x,y,z,parent,size=.15):
    b=ad.edit_bones.new(name)
    b.head=(x,y,z);b.tail=(x,y+size,z)
    if parent:b.parent=ad.edit_bones[parent]
    centers[name]=Vector((x,y,z))
bone('Root',0,0,0,None,.35)
bone('Shell',0,0,Z,'Root',.66)
bone('Eyes',0,(-.674 if LIMBED else -.441),Z+.074,'Shell',.12)
bone('Smile',0,(-.674 if LIMBED else -.441),Z-.257,'Shell',.08)
bone('Antenna',0,0,Z+.825,'Shell')
bone('Tip',0,0,Z+TIP_Z,'Antenna')
if CAST=='KaoPan':bone('Rotor',*ROTOR_CENTER,'Tip',.10)
if MINI:mini_bones()
if FULL:
    for s,suf in [(1,'.L'),(-1,'.R')]:
        bone('Arm'+suf,s*.89,-.218,Z-.134,'Shell',.31)
        bone('Elbow'+suf,s*1.215,-.225,Z-.382,'Arm'+suf,.21)
        bone('Hand'+suf,s*1.312,-.218,Z-.614,'Elbow'+suf,.18)
        bone('Thumb'+suf,s*1.121,-.345,Z-.80,'Hand'+suf,.09)
        bone('Thigh'+suf,s*leg_center(.92),LEG_Y,.92,'Root',.26)
        bone('Shin'+suf,s*leg_center(.556),LEG_Y,.556,'Thigh'+suf,.2)
        bone('Foot'+suf,s*leg_center(.245),LEG_Y-.061,.245,'Shin'+suf,.25)
bpy.ops.object.mode_set(mode='OBJECT')
# Generated wire shapes are stored with the rig and never exported.
widgets=collection('03   /   Control shapes    •    Hidden')
widgets.hide_render=True
widgets.hide_viewport=True
def widget(name,xyz,segments=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(xyz,segments or [(i,(i+1)%len(xyz)) for i in range(len(xyz))],[])
    w=bpy.data.objects.new(name,me); widgets.objects.link(w); w.hide_render=True
    return w
circle=widget('Ring',[(x,0,z) for x,z in polar(40)])
ground=widget('Compass',[(x,y,0) for x,y in polar(48)])
diamond=widget('Diamond',[(1,0,0),(0,0,1),(-1,0,0),(0,0,-1)])
frame=widget('Shell outline',[(math.copysign(abs(x)**.45,x),0,math.copysign(abs(z)**.45,z)) for x,z in polar(60)])
bones=rig.pose.bones
for p in bones:
    name=p.name.split('.')[0]
    shp=frame if name in ('Shell','Smile','Eyes') else ground if name=='Root' else diamond if name in ('Shin','Elbow','Thumb') else circle
    p.custom_shape=shp
    p.use_custom_shape_bone_size=False
    size={'Root':(1.12,.88,1),'Shell':(1.035,1,.899),'Eyes':(.577,1,.199),'Smile':(.279,1,.126),'Tip':(.295,1,.295),'Rotor':(.22,1,.22),'Antenna':(.13,1,.13),'Hand':(.145,1,.145),'Thumb':(.056,1,.056),'Arm':(.172,1,.172),'Elbow':(.126,1,.126),'Foot':(.218,1,.166),'Thigh':(.157,1,.157),'Shin':(.118,1,.118)}[name]
    p.custom_shape_scale_xyz=size
    p.bone.color.palette='THEME04' if p.name.endswith('.L') else 'THEME03' if p.name.endswith('.R') else 'THEME09'
    group='Arm • '+p.name[-1] if name in ('Arm','Elbow','Hand','Thumb') else 'Leg • '+p.name[-1] if name in ('Thigh','Shin','Foot') else 'Face' if name in ('Eyes','Smile') else 'Body'
    bc=ad.collections.get(group) or ad.collections.new(group)
    bc.assign(p.bone)
for ob in objects:
    w=weights[ob.name]
    if isinstance(w,str):
        ob.vertex_groups.new(name=w).add(list(range(len(ob.data.vertices))),1,'REPLACE')
    else:
        for v in ob.data.vertices:
            for b,f in (w(v.co) if callable(w) else w[v.index]).items():
                if f>.000001:
                    grp=ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                    grp.add([v.index],f,'REPLACE')
    ob.parent=rig
    mod=ob.modifiers.new('Deform • '+FORM,'ARMATURE');mod.object=rig
    sub=ob.modifiers.new('Polish • Render','SUBSURF')
    sub.levels=1;sub.render_levels=1
    sub.show_viewport=False
    sub.show_render=True
    sub.show_expanded=False
    if os.environ.get('QUICK')!='1':
        activate(ob)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=radians(60),island_margin=.009,area_weight=.42)
        bpy.ops.object.mode_set(mode='OBJECT')
activate(rig)
