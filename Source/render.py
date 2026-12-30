"""Blender 4.3+. Open one of the masters in background and run this script."""
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians
import bpy,os
s=bpy.context.scene;cam=s.camera
rig=next(o for o in s.objects if o.type=='ARMATURE')
form=Path(bpy.data.filepath).stem
full=form=='Full'
mini=form=='Mini'
raw=Path(os.environ['RAW'])/form
raw.mkdir(exist_ok=True,parents=True)
s.render.use_persistent_data=True
s.render.use_compositing=False
s.render.film_transparent=True
s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=False
s.cycles.samples=12
def look(a,e,S,z,x=0,roll=0,y=0):
    a=radians(a);e=radians(e)
    target=Vector((x,y,z))
    cam.location=target+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*10
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    if roll:cam.rotation_euler.rotate_axis('Z',radians(roll))
    cam.data.ortho_scale=S
def pose(name=None,f=1):
    if name:
        rig.animation_data.action=bpy.data.actions[name]
    else:
        rig.animation_data.action=None
        for p in rig.pose.bones:p.matrix_basis.identity();p.location=(0,0,0);p.rotation_quaternion=(1,0,0,0);p.scale=(1,1,1)
        for b in ('Eyes','Smile'):
            for k in rig.pose.bones[b].keys():rig.pose.bones[b][k]=0.
        rig.update_tag()
    s.frame_set(f)
def output(key,px,samples):
    path=raw/(key+'.png')
    path.parent.mkdir(exist_ok=True,parents=True)
    if path.exists() and not os.getenv('REDO'):return
    s.render.resolution_x=s.render.resolution_y=px
    s.cycles.samples=samples
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
job=os.environ.get('JOB','plates')
if job=='family':
    # Each portrait uses a frame of the character's own opening performance.
    # Dress and lighting come directly from its Blender master.
    actor=Path(bpy.data.filepath).parent.name
    takes={
        'KaoOk': [('Nod',7,12),('Bow',20,9),('Wai',21,7)],
        'KaoPan':[('Celebrate',17,-17),('Celebrate',5,-8),('Dance',12,5)],
        'KaoPro':[('Think',10,11),('Point',23,4),('Present',28,-2)]
    }
    index=['Basic','Mini','Full'].index(form)
    clip,f,angle=takes[actor][index]
    pose(clip,f)
    look(angle,5,[3.22,3.88,4.26][index],[1.39,1.50,1.7][index]+(.18 if actor=='KaoPro' and index==0 else 0))
    output('Family/'+actor,1440,20)
if job in ('hero','lit'):
    if full:
        pose('Wave',1);look(0,1,4.06,1.67,-.035)
    elif mini:
        pose('Wave',1);look(0,1,3.64,1.46)
    else:
        pose('Idle',21);look(-21,-6,2.94,1.415,0,-6)
    if job=='lit':
        signal=s.objects['Signal']
        signal['Glow']=1.
        signal.update_tag()
        s.render.use_compositing=True
        # The full-bleed hero has an 8% head margin. Limit the light kernel
        # for this crop so the halo fades before the edge of the PNG.
        for n in s.node_tree.nodes:
            if n.type=='BLUR':
                n.factor_x=n.factor_y=5.4 if n.label=='Soft edge' else 8.
    output('Lit' if job=='lit' else 'Hero',1600,26)
if job=='plates':
    pose()
    for title,angle,el in [('Front',0,0),('ThreeQuarter',-36,6),('Left',90,0),('Right',-90,0),('Back',180,0),('RearQuarter',142,5),('Top',0,90),('Bottom',0,-90)]:
        look(angle,el,3.95 if full else 3.54 if mini else 2.96,1.667 if full else 1.48 if mini else 1.36)
        output('Views/'+title,1080,11)
if job=='poses':
    items=[('Idle',33,0),('Dance',10,-7),('Bow',31,17),('Think',37,-16),('Celebrate',21,5),('LookAround',20,4),('Bounce',17,-19)]
    if full or mini:items+=[('Jump',19,15),('Point',31,17),('Run',5,-53),('Wai',36,-8),('Walk',18,21),('Present',36,-15),('Hello',38,7),('Wave',1,-6)]
    items += [('Nod',13,3),('ShakeHead',18,0),('Listen',25,0),('Speak',12,0),
              ('Sorry',48,0),('Angry',31,0),('Frightened',33,0),('Euphoria',30,0),
              ('IntroThai',28,0),('TaglineThai',28,-4),('HelpThai',43,3),('IntroEnglish',51,0)]
    if full or mini:items += [('Explain',66,0),('HighFive',32,0)]
    for name,f,a in items:
        if mini and name=='Wai':continue
        if os.getenv('CLIP') and name not in os.environ['CLIP'].split(','):continue
        pose(name,f)
        if mini:look(a,4,4.16 if name in ('Jump','Euphoria') else 3.79,1.75 if name in ('Jump','Euphoria') else 1.51)
        else:look(a,4,4.74 if full else 3.37,2.07 if name=='Jump' else 1.72 if full else 1.48)
        output('Poses/'+name,880,8)
if job in ('voice','reactions'):
    import runpy
    specs=runpy.run_path(str(Path(__file__).with_name('shots.py')))
    for ob in s.objects:
        if ob.type!='MESH':continue
        for m in ob.modifiers:
            if m.type in ('NODES','SUBSURF'):m.show_render=False
    s.cycles.max_bounces=3
    for clip in specs['DIALOGUE'] if job=='voice' else specs['REACTIONS']:
        if os.getenv('CLIP') and clip not in os.environ['CLIP'].split(','):continue
        size,height,x=specs['CAMERA'][form][clip]
        n=int(bpy.data.actions[clip].frame_range[1]-1)
        for i in range(n):
            if os.getenv('FRAMES') and str(i) not in os.environ['FRAMES'].split(','):continue
            pose(clip,i+1)
            look(specs['ANGLE'].get(clip,0),2,size,height,x)
            output(clip+'/%04d'%i,768 if job=='voice' else 608,8 if job=='voice' else 6)
if job=='movies':
    for ob in s.objects:
        if ob.type!='MESH':continue
        for m in ob.modifiers:
            if m.type in ('NODES','SUBSURF'):m.show_render=False
    s.cycles.max_bounces=3
    for clip in (('Spin','Dance','Wave','Bounce') if full or mini else ('Spin','Dance','Bounce')):
        if os.getenv("CLIP") and clip!=os.environ["CLIP"]:continue
        n={'Spin':96,'Dance':96,'Wave':64,'Bounce':32}[clip]
        pose("Wave" if full and clip=="Spin" else None)
        for i in range(n):
            if form=="Basic" and clip=="Dance" and i>=48:break
            if clip=='Spin':look(i*360/n,5,4.10 if full else 3.62 if mini else 3.11,1.67 if full else 1.48 if mini else 1.355)
            else:
                pose(clip,i%int(bpy.data.actions[clip].frame_range[1]-1)+1)
                if mini:look(0,3,4.19 if clip=='Dance' else 3.88,1.65 if clip=='Bounce' else 1.53)
                else:look(0,3,(4.77 if clip=='Dance' else 4.17) if full else 3.36,
                          (1.82 if clip=='Bounce' else 1.71) if full else 1.51,-.035 if clip=='Wave' else 0)
            output(clip+'/%04d'%i,768,7)

if job=='signals':
    from bpy_extras.object_utils import world_to_camera_view
    import json,runpy
    specs=runpy.run_path(str(Path(__file__).with_name('signal_shots.py')))
    size,height,x=specs['SHOTS_CAMERA'][form]
    for ob in s.objects:
        if ob.type!='MESH':continue
        for m in ob.modifiers:
            if m.type in ('NODES','SUBSURF'):m.show_render=False
    s.cycles.max_bounces=3
    signal=s.objects['Signal']
    frames=specs['FRAME_COUNT']
    data=[]
    for scene,(mode,move) in enumerate(specs['SHOTS'][form]):
        look((8,-10,2)[scene] if full else (-10,0,-9)[scene],3,size,height,x)
        rig.animation_data.action=action=bpy.data.actions[move]
        # Fit each body action to one light cycle. The saved actions are untouched.
        factor=frames/(action.frame_range[1]-1)
        for curve in action.fcurves:
            for p in curve.keyframe_points:
                p.co.x=(p.co.x-1)*factor+1
            curve.update()
        signal.animation_data.action=bpy.data.actions['Signal - '+mode]
        for i in range(frames):
            s.frame_set(i+1)
            tip=rig.matrix_world @ rig.pose.bones['Tip'].head
            projected=world_to_camera_view(s,cam,tip)
            data.append((projected.x,1-projected.y,signal['Glow'],(.31 if full or mini else .25)/size))
            index=scene*frames+i
            sample=os.getenv('SAMPLE_ONLY')
            if sample and i not in [9,48]:continue
            output('Signals/%04d'%index,440 if sample else 768,4 if sample else 7)
    (raw/'Signals'/'tracking.json').write_text(json.dumps(data))

if job=='details' and full:
    # A soft card below the lens opens up the shadows under the planted shell.
    data=bpy.data.lights.new('Inspection softbox','AREA')
    data.energy=120
    data.shape='DISK'
    data.size=4.0
    light=bpy.data.objects.new('Inspection softbox',data)
    s.collection.objects.link(light)
    for title,name,a,e,sz,z,x in [
        ('Shoulder',None,-129,20,1.65,1.45,-.924),
        ('Front','Wave',-42,-19,1.89,1.0,-.4),
        ('Profile','Wave',-74,-15,1.92,.965,-.48),
        ('Rear','Wave',-140,-20,1.95,1.,-.4)]:
        pose(name)
        look(a,e,sz,z,x)
        target=Vector((x,0,z))
        light.location=target+(cam.location-target)*.44+Vector((0,0,-1.24))
        light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
        output('Details/'+title,896,16)
    # Sculpt references use the same Wave pose and a more directional key.
    data.energy=40
    for title,a,e,sz,z,x,y in [
        ('Thumb-up',0,0,1.25,1.98,-1.348,-.31),
        ('Thumb-down',0,0,1.16,1.09,1.333,-.33),
        ('Palm',0,3,1.49,.99,.892,-.85),
        ('Foot',0,1,1.16,.429,-.555,-.20),
        ('Toe',-30,4,1.26,.43,-.55,-.205),
        ('Heel',80,-4,1.30,.45,.55,-.20),
        ('Sole',17,-35,1.27,.255,.58,-.22)]:
        pose('Explain',30) if title=='Palm' else pose('Wave',1)
        look(a,e,sz,z,x,y=y)
        target=Vector((x,y,z))
        light.location=target+(cam.location-target)*.42+Vector((0,0,-1.29))
        light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
        output('Details/'+title,896,16)
    data.energy=0
    for title,angle in [('Wave-front',0),('Wave-angle',32),('Wave-side',90),('Wave-back',180)]:
        pose('Wave',1)
        look(angle,1,3.95,1.663)
        output('Details/'+title,1080,11)
