"""Make an animated assembly directly from the colored fit-test 3MF (Blender 4.3)."""
import math, struct, json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import bpy
import bmesh
from mathutils import Vector

out = Path(__file__).resolve().parents[1]
with ZipFile(out / 'Full-assembly.3mf') as package:
    assembly = ET.fromstring(package.read('3D/3dmodel.model'))
assert assembly.get('unit') == 'millimeter'
assert all('transform' not in item.attrib for item in assembly.findall('.//{*}item'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.fps = 24
s.frame_start = 1
s.frame_end = 144
s.unit_settings.system = 'METRIC'
s.unit_settings.length_unit = 'MILLIMETERS'
materials = []
for base in assembly.findall('.//{*}base'):
    m = bpy.data.materials.new(base.get('name'))
    m.use_nodes = True
    rgb = [int(base.get('displaycolor')[i:i+2], 16)/255.0 for i in [1,3,5]]
    color = [u/12.92 if u <= .04045 else ((u+.055)/1.055)**2.4 for u in rgb]+[1.0]
    m.diffuse_color = color
    mat = m.node_tree.nodes['Principled BSDF']
    mat.inputs['Base Color'].default_value = color
    mat.inputs['Roughness'].default_value = .68
    mat.inputs['Specular IOR Level'].default_value = .23
    materials.append(m)
root = bpy.data.objects.new('Assembly',None)
root.empty_display_size = .008
s.collection.objects.link(root)
items = []
for node in assembly.findall('.//{*}object'):
    name = node.get('name')
    positions = [tuple(float(v.get(axis))*.001 for axis in 'xyz')
                 for v in node.findall('.//{*}vertex')]
    tris = node.findall('.//{*}triangle')
    indices = [tuple(int(t.get(key)) for key in ('v1','v2','v3')) for t in tris]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(positions,[],indices)
    for m in materials:mesh.materials.append(m)
    for poly,tri in zip(mesh.polygons,tris):
        poly.material_index = int(tri.get('p1',node.get('pindex','0')))
        poly.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(38) and len({f.material_index for f in e.link_faces})==1
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name,mesh)
    s.collection.objects.link(obj)
    obj.parent = root
    items.append(obj)
assert len(items)==5
# Every pose is a rigid translation along the measured insertion axis.
# Move the shell down over the planted legs, then slide both arms in.
def smoothstep(n,start,end):
    x = max(0,min(1,(n-start)/(end-start)))
    return x*x*(3-2*x)
for n in range(145):
    t=min(n,144-n)
    rise=.026*(1-smoothstep(t,8,34))
    side=.025*(1-smoothstep(t,36,58))
    for obj in items:
        if 'Leg' in obj.name: continue
        x=-side if 'Arm-R' in obj.name else side if 'Arm-L' in obj.name else 0
        obj.location=(x,0,rise)
        obj.keyframe_insert('location',frame=n+1)
    root.rotation_euler.z=math.radians(18*math.sin(math.tau*n/144))
    root.keyframe_insert('rotation_euler',frame=n+1)
for item in items+[root]:
    if item.animation_data:
        for f in item.animation_data.action.fcurves:
            for key in f.keyframe_points:key.interpolation='LINEAR'
    item.select_set(True)
for title,frame in [('Open',1),('Legs seated',35),('All four seated',59),('Withdraw arms',87),('Lift shell',111)]:
    s.timeline_markers.new(title,frame=frame)
s.name='Assembly'
s.frame_set(1)
s.frame_end=145
bpy.ops.export_scene.gltf(filepath=str(out/'Assembly.glb'),export_format='GLB',use_selection=True,
                          export_yup=True,export_texcoords=False,export_animations=True,
                          export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,
                          export_anim_scene_split_object=False,export_anim_slide_to_zero=True,
                          export_nla_strips_merged_animation_name='Assembly',
                          export_optimize_animation_size=True,export_copyright='KaoJai.ai')
raw=(out/'Assembly.glb').read_bytes()
doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(doc['animations'])==1 and len(doc['meshes'])==5
clip=doc['animations'][0]
assert len(clip['channels'])==4
for sampler in clip['samplers']:
    time=doc['accessors'][sampler['input']]
    assert time['min']==[0] and time['max']==[6], (time['min'],time['max'])
s.frame_end=144
s.render.engine='CYCLES'
s.cycles.samples=48
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=1200
s.render.filepath='//frames/Assembly-'
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('Soft light')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.95,.97,1,1)
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25
target=Vector((0,0,.062))
def add(name,data,loc):
    obj = bpy.data.objects.new(name,data)
    s.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.hide_set(True)
    return obj
for name,pt,power,size in [('Key',(-.107,-.125,.23),.34,.118),
                            ('Fill',(.103,-.083,.074),.133,.12),
                            ('Edge',(.07,.114,.204),.35,.121)]:
    light=bpy.data.lights.new(name,'AREA')
    light.energy=power;light.size=size;light.shape='DISK'
    add(name,light,pt)
s.camera=add('Portrait',bpy.data.cameras.new('Portrait'),(.035,-.36,.075))
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=.178
s.camera.data.clip_start=.0001
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.region_3d.view_location=target
        v.region_3d.view_distance=.24
        v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
        v.region_3d.view_perspective='ORTHO'
        v.overlay.show_overlays=False
        v.clip_start=.0001
        v.shading.color_type='MATERIAL'
        v.shading.show_cavity=True
        v.shading.show_specular_highlight=False
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Assembly.blend'),compress=True)
