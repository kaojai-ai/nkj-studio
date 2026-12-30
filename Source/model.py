"""N'KaoJai. All dimensions in Blender units, Z up, camera on -Y."""
import bpy, bmesh, math, os, sys, json
from math import sin,cos,pi,radians,sqrt
from mathutils import Vector, Quaternion, Matrix
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
sys.path.insert(0,str(HERE))
from cast import CHARACTERS
CAST=os.environ.get('CAST','')
if CAST:
    body_hex, seam_hex, dye_name, costume=CHARACTERS[CAST]
FORM=os.environ.get('FORM','Full')
if FORM not in ('Basic','Mini','Full'):
    raise ValueError('FORM must be Basic, Mini or Full')
FULL=FORM=='Full'
MINI=FORM=='Mini'
LIMBED=FULL or MINI
START_ACTION='Dance' if not LIMBED else 'Wave'
if MINI:
    START_ACTION={'KaoOk':'Bow', 'KaoPan':'Celebrate', 'KaoPro':'Point'}.get(CAST,'Wave')
destination=Path(os.environ.get('OUTPUT_ROOT',OUT))
D=destination/'Cast'/CAST if CAST else destination/FORM
# Mini changes only the limbs and the ground-relative height of the head.
Z={'Basic':1.16, 'Mini':1.307, 'Full':1.73}[FORM]
# The shell spans two Blender units. The Full Form brief uses W=100.
UNIT = .02
# Lab dimensions. The foot and leg share a center line.
LEG_Y = 3*UNIT  # Set the stance back to clear the speech tail during Bounce.
LEG_W, LEG_D = 28*UNIT, 29*UNIT
FOOT_W, FRONT, REAR = 38*UNIT, 32*UNIT, 16*UNIT
PEAK, RISE, ROUND = .30, 19.5*UNIT, 3*UNIT
STEM_BASE, STEM_TOP, STEM_H = 16*UNIT, 12*UNIT, 8*UNIT
BALL = 12.5 * UNIT
TIP_Z = .85 + STEM_H + BALL if LIMBED else 1.136
# Align the shank center and the foot control with the same stance.
def leg_center(z):
    return 21*UNIT + (.88 - max(z, RISE*.32))*math.tan(radians(8))

# Give the floating tie enough room through the deepest recoil.
HOVER=.18 if CAST=='KaoPro' and not LIMBED else 0.
Z+=HOVER
HEIGHT=Z+TIP_Z+BALL
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.use_denoising=False
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.view_settings.exposure=.286
sc.render.resolution_percentage=100
sc.render.resolution_x=sc.render.resolution_y=1000
bpy.context.preferences.filepaths.save_version=0

def collection(name):
    c=bpy.data.collections.new(name); sc.collection.children.link(c)
    return c
char=collection('01   /   '+FORM+'    •    Character')
stage=collection('02   /   Studio    •    Camera and lights')
def lin(s):
    return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 if int(s[i:i+2],16)>10 else int(s[i:i+2],16)/3294.6 for i in (0,2,4))+(1,)
teal=lin(body_hex if CAST else '11BAA6')
white=lin('fffdfa')

def material(name,color,rough=.65,sheen=0,grain=0,spec=.28):
    if CAST:name=name.replace('Teal |',dye_name+' |')
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=color
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=spec
    p.inputs['Sheen Weight'].default_value=sheen
    p.inputs['Sheen Roughness'].default_value=.63
    if grain:
        n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-580,20)
        n.inputs['Scale'].default_value=205
        n.inputs['Detail'].default_value=2
        tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-800,20)
        nt.links.new(tex.outputs['Generated'],n.inputs['Vector'])
        b=nt.nodes.new('ShaderNodeBump');b.location=(-240,20)
        b.inputs['Strength'].default_value=grain
        b.inputs['Distance'].default_value=.0023
        nt.links.new(n.outputs['Fac'],b.inputs['Height'])
        nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
    m.use_fake_user=True
    return m
fabric=material('01 • Teal | Signature plush',teal if CAST else lin('05bcb9'),.71,.04,.28,.135)
snow=material('02 • Ivory | Face',white,.79,.085,.14,.19)
ink=material('03 • Teal | Smile and eyes',teal if CAST else lin('09bcb9'),.73,0,.04,.09)
flat=material('04 • Teal | Soft matte',teal,.67,0,0,.24)
vinyl=material('05 • Teal | Art vinyl',teal,.32,0,0,.39)
rubber=material('06 • Teal | Soft rubber',teal,.54,0,0,.33)
ivory=material('07 • Ivory | Smooth',white,.49,0,0,.25)
mark=material('08 • Teal | Graphic',teal,1,0,0,0)
seam=material('Socket | '+(dye_name if CAST else 'Deep teal'),lin(seam_hex if CAST else '0aa7a3'),.72,.025,0,.13)
objects=[]
weights={}
# Soft convex profile applied to all matching facial shapes, including the
# alternative expressions. The physical derivative retains tactile relief.
TOY=bool(os.environ.get('PARTS'))
def contour(name,p):
    x,y,z=p
    h=z-Z
    if name in ('Shell','Face','Eye.L','Eye.R','Smile','Tear'):
        d=x*x+h*h
        if name=='Shell':
            y-=.021*smooth((-y-.38)/.22)
        elif name!='Face':
            sheet=fy(x,h)
            y=sheet+min(y-sheet,0)*(1.32 if TOY else .255)+max(y-sheet,0)
        # Both standing forms carry more volume at the front. The face panel
        # rounds over the edge with a small, continuous visible return.
        if LIMBED:
            thick=.875+.088*smooth((-y+.14)/.57)
            y*=thick-.106*d
            if name!='Shell':y-=.039
        else:y*=.676-.113*d
        if name=='Shell':
            # Round the back of the tip only below the nominal shell floor.
            # Both sides of the body keep the same underside profile.
            if LIMBED and h<-.85:
                h+=.004*smooth((-h-.85)/.12)*smooth((y+.445)/.055)
            x*=1-.031*h*h-.051*y*y
            z=Z+h*(1-.036*x*x-.044*y*y)
    return x,y,z
def align_tail(contour,weight=1):
    # Join the left edge vertically and the diagonal at 135 degrees.
    # Keep the rounded tip (21..28) and both body joins fixed.
    def place(i,target):
        x,*rest=contour[i]
        contour[i]=(mix(x,target,weight),*rest)
    root=contour[12][0]
    left=contour[21][0]
    for i in range(13,16):
        place(i,mix(left,root,((16-i)/4)**2))
    for i in range(16,21):
        place(i,left)
    x,z=contour[28][0],contour[28][-1]
    for i in range(29,37):
        u,v=contour[i][0],contour[i][-1]
        target=x+v-z
        place(i,target)
    delta=target-u
    for i in range(37,40):
        place(i,contour[i][0]+delta*smooth((40-i)/4))

def mesh(name,verts,faces,mat=fabric,weight='Shell'):
    verts=[contour(name,p) for p in verts]
    if LIMBED and name=="Shell":
        # Correct the front lip after rounding the shell.
        for row in range(3,16):
            start = row*126
            outline = verts[start:start+126]
            align_tail(outline,smooth((row-2)/4)*smooth((16-row)/3))
            verts[start:start+126]=outline
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    bm.to_mesh(me);bm.free()
    obj=bpy.data.objects.new(name,me)
    char.objects.link(obj)
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    objects.append(obj)
    weights[name]=weight
    return obj

def loft(name,rings,mat=fabric,weight='Shell',cap=True):
    n=len(rings[0])
    v=[tuple(p) for row in rings for p in row]
    f=[]
    for j in range(0,len(v)-n,n):
        for i in range(n):
            a=j+i;b=j+(i+1)%n
            f.append((a,b,b+n,a+n))
    if cap:
        for start in (0,len(v)-n):
            c=len(v);v.append(tuple(sum((Vector(p) for p in v[start:start+n]),Vector())/n))
            f.extend([(start+i,start+(i+1)%n,c) for i in range(n)])
    return mesh(name,v,f,mat,weight)

def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def blend(a,b,t):
    return [(mix(x,u,t),mix(z,v,t)) for (x,z),(u,v) in zip(a,b)]
def profile(w,h,r,shape):
    # Loop begins on the lower left. The two front profiles of the speech tail
    # form its white center and teal rim. Four curves ease its return into the base.
    pts=[]
    def line(a,b,n):
        pts.extend([(mix(a[0],b[0],i/n),mix(a[1],b[1],i/n)) for i in range(n)])
    def curve(a,b,c,d,n):
        for i in range(n):
            t=i/n;s=1-t
            pts.append(tuple(s**3*j+3*s*s*t*k+3*s*t*t*l+t**3*m for j,k,l,m in zip(a,b,c,d)))
    a=(-w,-h+r)
    if shape=='white':
        b=(-.532,-h)
        curve(a,(-w,-h+.081),(-.708,-h),b,12)
        curve(b,(-.502,-h),(-.5,-h-.01),(-.505,-h-.046),4)
        line((-.505,-h-.046),(-.53,-h-.187),5)
        curve((-.53,-h-.187),(-.537,-h-.225),(-.514,-h-.242),(-.479,-h-.212),7)
        line((-.479,-h-.212),(-.24,-h-.026),8)
        curve((-.24,-h-.026),(-.21,-h-.004),(-.19,-h),(-.157,-h),4)
        line((-.157,-h),(w-r,-h),10)
    elif shape=='rim':
        b=(-.684,-h+.046)
        curve(a,(-w,-h+.176),(-.827,-h+.078),b,12)
        curve(b,(-.654,-h+.026),(-.654,-h+.02),(-.662,-h-.004),4)
        line((-.662,-h-.004),(-.67,-h-.048),5)
        curve((-.67,-h-.048),(-.681,-h-.176),(-.572,-h-.19),(-.48,-h-.133),7)
        line((-.48,-h-.133),(-.286,-h-.017),8)
        curve((-.286,-h-.017),(-.257,-h),(-.234,-h),(-.19,-h),4)
        line((-.19 if LIMBED else -.09,-h),(w-r,-h),10)
    else:
        curve(a,(-w,-h+r*.33),(-w+r*.33,-h),(-w+r,-h),12)
        line((-w+r,-h),(-w+r+.45*(w-r),-h),28)
        line((-w+r+.45*(w-r),-h),(w-r,-h),10)
    k=r*.33
    curve((w-r,-h),(w-k,-h),(w,-h+k),(w,-h+r),12)
    line((w,-h+r),(w,h-r),12)
    curve((w,h-r),(w,h-k),(w-k,h),(w-r,h),12)
    line((w-r,h),(-w+r,h),16)
    curve((-w+r,h),(-w+k,h),(-w,h-k),(-w,h-r),12)
    line((-w,h-r),a,12)
    return pts
def outline(p,y,bulge=0):
    return [(x,y+bulge*(x*x+z*z),Z+z) for x,z in p]
def scale(p,k):return [(k*x,k*z) for x,z in p]
def fy(x,z):return -.665+.042*(x*x+z*z)
def body():
    p=profile(.786,.643,.255,'white')
    q=profile(1,.85,.446,'rim')
    back=profile(1,.85,.446,'back')
    # White panel, front gently crowned, almost flush with plush surround
    rows=[]
    panel_edge=p
    if LIMBED:
        # Set the outline before crowning the panel. Moving X afterwards
        # would put a crease through the highlight above the speech tail.
        panel_edge=p.copy()
        align_tail(panel_edge)
    def panel(k,y):
        rows.append(outline(blend(scale(back,k*.755),scale(panel_edge,k),smooth(k/.91)),y,.042))
    if LIMBED:
        # A quarter ellipse rolls the front panel into the side wall.
        # Advance in depth even as the outline contracts behind the rim.
        for k in (.06,.22,.39,.55,.69,.8,.88,.934):
            panel(k,-.665)
        for i in range(5):
            a=i*pi/8
            panel(.962+.041*sin(a),-.665+.032*(1-cos(a)))
        panel(1.002,-.626)
        rows += [outline(scale(panel_edge,k),y,b) for k,y,b in ((1,-.619,.042),(.989,-.593,.041),(.974,-.561,.04))]
    else:
        for k in [.06,.22,.39,.55,.69,.8,.88,.934,.962,.978,.989,1,1.003,1.001]:
            panel(k,-.665+.023*smooth((k-.961)/.055))
        rows += [outline(scale(p,.993),-.617,.042),outline(scale(p,.975),-.57,.04)]
    for k in (.92,.74,.52,.25,.06):
        rows.append(outline(blend(scale(back,k*.75),scale(panel_edge,k),smooth(k)), -.549,.04))
    loft('Face',rows,snow)
    rows=[]
    for k in [.06,.28,.5,.72,.875,.97]:
        rows.append(outline(blend(scale(back,k*.76),scale(p,k),smooth(k)), -.629,.035))
    for t,y,b in [(0,-.63,.035),(.065,-.633,.035),(.18,-.63,.033),(.34,-.62,.029),(.51,-.601,.025),(.665,-.571,.02),(.8,-.53,.016),(.897,-.479,.011),(.959,-.416,.007),(.986,-.343,.003),(1,-.235,0)]:
        return_to_body=smooth((y+.514)/.185) if LIMBED else .13*smooth((t-.38)/.62)
        rows.append(outline(blend(blend(p,q,t),back,return_to_body),y,b))
    # The back is a single, unbroken cushion. The tail is limited to the front.
    for y,k,t in [(-.15,1.003,.30),(-.07,1.004,.5),(.006,1.004,.73),(.084,1.002,.916),(.16,1,1),(.25,.994,1),(.329,.979,1),(.407,.947,1),(.477,.895,1),(.532,.822,1),(.571,.73,1),(.595,.606,1),(.609,.47,1),(.618,.3,1),(.622,.13,1),(.623,.05,1)]:
        rows.append(outline(scale(blend(q,back,1 if LIMBED else t),k),y))
    loft('Shell',rows)
def polar(n):
    return [(cos(i*pi*2/n),sin(i*pi*2/n)) for i in range(n)]
def morph(ob,name,positions):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    target=ob.shape_key_add(name=name)
    for v,p in zip(target.data,positions):v.co=contour(ob.name,p)
def features():
    # Locate marks on the curved panel without stretching circles or line widths.
    def variant(ob,name,rows):
        coords=[point for row in rows for point in row]
        coords.extend([sum(map(Vector,row),Vector())/len(row) for row in (rows[0],rows[-1])])
        morph(ob,name,coords)
    rings=[(.09,-.019),(.44,-.018),(.79,-.016),(.916,-.014),(.977,-.011),
           (1,-.006),(1,.004),(.97,.021),(.75,.03),(.1,.03)]
    for s,tag in [(-1,'R'),(1,'L')]:
        def eye(style='Round'):
            rows=[]
            for r,y in rings:
                row=[]
                for c,d in polar(48):
                    u,v=r*c,r*d
                    x=s*.371+.159*u
                    z=.074+.159*v
                    if style=='Blink':z=.074+.0286*v
                    if style=='Joy':z=.120-.099*u*u+.034*v
                    if style=='Wide':
                        x=s*.371+.129*u
                        z=.092+.198*v
                    if style in ('Sorry','Angry'):
                        # Shape the solid disc itself into a half-lidded eye.
                        # Opposite diagonals distinguish apology and anger.
                        angle=radians((-26 if style=='Sorry' else 27)*s)
                        v=.598*v-.502*sqrt(v*v+.020)+.106
                        a,b=.166*u,.155*v
                        x=s*.371+cos(angle)*a-sin(angle)*b
                        z=.108+sin(angle)*a+cos(angle)*b
                    row.append((x,fy(x,z)+y,Z+z))
                rows.append(row)
            return rows
        ob=loft('Eye.'+tag,eye(),ink,'Eyes')
        if not TOY:
            for key in ('Blink','Joy','Sorry','Angry','Wide'):
                variant(ob,key+'.'+tag,eye(key))
    def smile(width=.195,depth=.109,level=-.297):
        # Every shape uses one swept stroke with the same two round ends.
        rows=[]
        def ring(t,offset,rad):
            x=width*t
            z=level+depth*(.78*t*t+.22*t**4)
            a=math.atan2(depth*(1.56*t+.88*t**3),width)
            row=[]
            for c,d in polar(16):
                u=x-sin(a)*c*rad+cos(a)*offset
                v=z+cos(a)*c*rad+sin(a)*offset
                row.append((u,fy(u,v)-.0215*d*rad/.048,Z+v))
            rows.append(row)
        for sign in [-1,1]:
            if sign==1:
                for i in range(33):ring(i/16-1,0,.048)
            for i in (range(6,0,-1) if sign<0 else range(1,7)):
                a=i*pi/13
                ring(sign,sign*.048*sin(a),.048*cos(a))
        return rows
    ob=loft('Smile',smile(),ink,'Smile')
    if TOY:return
    for key,dimensions in [
            ('Grin',(.251,.152,-.334)),('Thoughtful',(.134,.033,-.245)),
            ('Concern',(.149,-.069,-.185)),('Firm',(.189,-.032,-.205)),
            ('Gasp',(.105,-.058,-.205)),
            # Hold the ends at (±.195, -.188). Only the center lifts, by
            # at most .037. Even at full weight the stroke is a smile.
            ('SpeakSoft',(.195,.072,-.260))]:
        variant(ob,key,smile(*dimensions))

    def tear(active):
        rows=[]
        for r,y in rings:
            row=[]
            for c,d in polar(36):
                u,v=c*r,d*r
                # Round lower edge and a tapered, softened upper point.
                x=.549+(.066 if active else .033)*u*(1-.63*max(0,v))
                z=-.166+(.068 if active else .034)*v*(1+.70*max(0,v))
                row.append((x,fy(x,z)+(1.3*y if active else .033+y),Z+z))
            rows.append(row)
        return rows
    # The small drop is stowed inside the white panel in every ordinary pose.
    ob=loft('Tear',tear(False),ink,'Eyes')
    variant(ob,'TearDrop',tear(True))
def antenna():
    if LIMBED:
        # Straight frustum, diameter 16 at the shell and 12 at the ball.
        # Continue the same slope into both surfaces to hide the end caps.
        stem = [(.85 + t*STEM_H, mix(STEM_BASE, STEM_TOP, t)/2)
                for t in (-3/8, 0, 1, 1+3.5/8)]
    else:
        # Preserve Basic's shorter flared post.
        profile = [(.752,.16),(.843,.16),(.86,.151),(.888,.13),(.95,.124),(1.035,.119),(1.12,.123),(1.18,.13)]
        stem = [(h-.099*smooth((h-.8)/.31), r*(1+.51*(1-smooth((h-.8)/.21)))) for h,r in profile]
    rows = [[(x*r, y*r, Z+h) for x,y in polar(36)] for h,r in stem]
    loft('Antenna • Stem',rows,fabric,'Antenna')
    rows=[]
    for i in range(-13,14):
        a=i*pi/28
        h = TIP_Z + BALL*sin(a)
        if not LIMBED:
            # Keep the existing blend into Basic's shorter stem.
            h += .099*(1-smooth((h+.099-.8)/.31))
        rows.append([(BALL*cos(a)*x,BALL*cos(a)*y,Z+h) for x,y in polar(48)])
    loft('Antenna • Tip',rows,fabric,'Tip')
def boot_profile():
    # Each section is (height, half width, front, back). Sampling only
    # controls tessellation. All distances come from the Lab dimensions.
    toe, crest = -FRONT, mix(-FRONT, REAR, PEAK)
    w, depth = LEG_W/2, LEG_D/2
    ankle = RISE + ROUND
    assert 2*ROUND < RISE and toe < crest < -depth and depth < REAR and ankle < .556
    # Quarter circle from the flat contact patch into the side wall.
    yield 0, FOOT_W/2-2*ROUND, toe+2*ROUND, REAR-2*ROUND
    for i in range(6):
        a = i*pi/10
        inset = ROUND*(1-sin(a))
        yield ROUND*(1-cos(a)), FOOT_W/2-inset, toe+inset, REAR-inset
    # Quarter ellipse to the crest, then a tangent arc into the shank.
    # The heel and width ease continuously through both arcs.
    def section(z, front):
        t = smooth((z-ROUND)/(ankle-ROUND))
        return z, mix(FOOT_W/2, w, t), front, mix(REAR, depth, t)
    for i in range(9):
        a = i*pi/16
        yield section(mix(2*ROUND, RISE, sin(a)), mix(crest, toe, cos(a)))
    for i in range(1,6):
        a = i*pi/10
        yield section(ankle-ROUND*cos(a), mix(crest, -depth, sin(a)))
    # Knee bend, hip, and hidden cap.
    for z in (.556, .96, 1.16):
        yield z, w, -depth, depth

def limbs(s,side):
    suffix='.'+side
    rows=[]
    for z, radius, front, back in boot_profile():
        x=leg_center(z)
        # Join two half ellipses at the leg axis. Extending the toe never
        # moves the heel or the widest point on either side of the ankle.
        rows.append([(s*(x+radius*c), LEG_Y+d*(back if d>0 else -front), z)
                     for c,d in polar(48)])
    def legweights(p):
        # The raised forefoot is rigid with the sole. Bend above the instep.
        f=min(1,max(0,(p[2]-.272)/.56))
        f*=1-smooth((LEG_Y-p[1]-.285)/.18)*(1-smooth((p[2]-.47)/.19))
        return {'Foot'+suffix:(1-f)**2,'Shin'+suffix:2*f*(1-f),'Thigh'+suffix:f*f}
    loft('Leg'+suffix,rows,fabric,legweights)
    # Moving joint covers leave ridges on a solid print. The physical kit
    # cuts real sockets from the fused shell after the Wave pose is set.
    if not TOY:
        rows=[]
        # Rounded collar follows the same cross section as the leg.
        for i in range(8):
            a = pi*i/7
            z = Z-.79-.045*cos(a)
            rim = .012*sin(a)
            rows.append([(s*(leg_center(z)+(LEG_W/2+rim)*c), LEG_Y+(LEG_D/2+rim)*d,
                          z+.05*max(0,c)**2+.036*d*d) for c,d in polar(48)])
        loft('Socket.Leg'+suffix,rows,seam,'Shell')
        rows=[]
        for dx,r in [(-.121,.19),(-.071,.219),(-.025,.231),(.004,.239),(.02,.237),(.034,.229),(.046,.21),(.053,.185)]:
            rows.append([(s*(.956+dx-.181*max(-c,0)**2-.048*max(-d,0)**2),-.226+r*c,Z-.155+.99*r*d) for c,d in polar(48)])
        loft('Socket.Arm'+suffix,rows,seam,'Shell')
    # The arm and mitten share a single bent surface. The only lobe is
    # the thumb, formed directly in the palm with continuous skin weights.
    steps=80
    tx,tz,rad,blend_width,crease=.294,.052,.103,.119,.065
    palm_radius=.266
    grid=[]
    for t in (-1.47,-1.24,-.98,-.72,-.48,-.25):
        grid.append((.811+.125*sin(t),-.101+.034*(-sin(t)),15,.236*cos(t),-1))
    for i in range(42):
        u=i/41
        a=15+75*u
        x=.811+.703*(sin(radians(a))-sin(radians(15)))
        z=-.101+.703*(cos(radians(a))-cos(radians(15)))
        radius=.236+.004*smooth(u/.41)+(palm_radius-.240)*smooth((u-.49)/.51)
        grid.append((x,z,a,radius,u))
    endx,endz,a,radius,_=grid[-1]
    for i in range(1,21):
        t=i*pi/42
        grid.append((endx,endz-(palm_radius+.011)*sin(t),90,palm_radius*cos(t),1))
    # Two rounded volumes share one uninterrupted surface. Project the existing
    # rings outward from an internal point to preserve the continuous arm mesh.
    # A broad blend at the root narrows to the cleft between thumb and palm.
    def thumb(dx,dy,dz):
        if dx>-.026 or dz<-.30:return 0.,0.,0.,0.
        # Local coordinates along the thumb, across it and toward the fingertips.
        c0,d0=-cos(radians(32.5)),-sin(radians(32.5))
        u,v,w=dx*c0+dy*d0,-dx*d0+dy*c0,dz
        if u<.07 or abs(v)>.21:return 0.,0.,0.,0.
        bx,bz=.238,-.048
        ux,uz=tx-bx,tz-bz
        px,py,pz=u-.142,v,w+.006
        D=sqrt(px*px+py*py+pz*pz)
        px/=D;py/=D;pz/=D
        def surface(dist):
            x=u+dist*px
            y=v+dist*py
            z=w+dist*pz
            t=min(1,max(0,((x-bx)*ux+(z-bz)*uz)/(ux*ux+uz*uz)))
            gap=sqrt((x-bx-t*ux)**2+(y*.87)**2+(z-bz-t*uz)**2)-rad-.006*(1-t)
            k=blend_width+(crease-blend_width)*smooth((z+.005)/.144)
            h=max(0.,k-abs(gap-dist))
            return min(gap,dist)-h*h/(4*k)
        if surface(0)>=0:return 0.,0.,0.,0.
        lo,hi=0.,.20
        for j in range(18):
            mid=(lo+hi)*.5
            if surface(mid)<0:lo=mid
            else:hi=mid
        influence=smooth(lo/.098)
        return (lo*(px*c0-py*d0),lo*(px*d0+py*c0),lo*pz,influence)
    rows=[];indexes=[]
    for x,z,a,r,u in grid:
        row=[]
        y=-.218-.007*smooth(max(0,u))
        f=smooth((u-.15)/.64)
        g=smooth((u-.61)/.31)
        for c,d in polar(steps):
            # Put more sampling around the small thumb and notch.
            angle=math.atan2(d,c)
            angle-=.38*sin(angle-radians(212.5))*smooth((u-.14)/.57)
            c,d=cos(angle),sin(angle)
            px=x+r*sin(radians(a))*c
            py=y+r*d
            pz=z+r*cos(radians(a))*c
            ux,uy,uz,th=thumb(px-endx,py+.225,endz-pz)
            row.append((s*(px+ux),py+uy,Z+pz-uz))
            th*=g
            indexes.append({'Arm'+suffix:1-f,'Elbow'+suffix:f*(1-g),'Hand'+suffix:f*g*(1-th),'Thumb'+suffix:f*g*th})
        rows.append(row)
    ob=loft('Arm'+suffix,rows,fabric)
    weights[ob.name]=indexes+[{'Arm'+suffix:1},{'Hand'+suffix:1}]

body()
features()
antenna()
if MINI:
    path=HERE/'mini.py'
    exec(compile(path.read_text(),str(path),'exec'))
if LIMBED:
    for s,side in ((1,'L'),(-1,'R')):
        (mini_limbs if MINI else limbs)(s,side)

# Character-specific meshes use the same helpers and binding table as the body.
if CAST:
    path=HERE/costume
    exec(compile(path.read_text(),str(path),'exec'))

def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def camera(angle=0,el=0,scale=None,center=None):
    a=radians(angle);e=radians(el)
    target=Vector((0,0,center if center!=None else (HEIGHT*.5 if LIMBED else Z+.22)))
    cam.location=target+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*10
    cam.data.ortho_scale=scale or (4.12 if FULL else 3.5 if MINI else 3.21)
    aim(cam,target)
def lamp(name,pt,power,radius,tint):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=radius;data.color=tint
    ob=bpy.data.objects.new(name,data);stage.objects.link(ob)
    ob.location=(pt[0],pt[1],pt[2]+Z)
    aim(ob,(0,0,Z))
    return ob
cam=bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'))
stage.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
camera(-12,6)
sc.world=bpy.data.worlds.new('Pearl studio')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.885,.925,1,1);bg.inputs[1].default_value=.195
lamp('Key • softbox',(-3,-4.4,5.6),282,4.2,(.98,.966,1))
lamp('Fill • broad',(4.2,-3,2.6),170,4.8,(1,.972,1))
lamp('Rim • high',(1.7,2,4.0),285,3,(.79,.987,1))
lamp('Bounce • floor',(-.4,-3,-3.3),34,4,(.95,.98,1))
def render(img,size=640,spp=5,denoise=False):
    sc.render.resolution_x=sc.render.resolution_y=size
    sc.cycles.samples=spp;sc.cycles.use_denoising=denoise
    sc.render.filepath=str(img)
    bpy.ops.render.render(write_still=True)
if os.environ.get('STILL'):
    for a in (0,-36,-89):
        camera(a,0)
        render(Path(os.environ['STILL'])/(FORM+str(a)+'.png'),720,32)
if os.environ.get('PARTS') and not os.environ.get('POSED'):
    root=Path(os.environ['PARTS'])/FORM
    root.mkdir(parents=True,exist_ok=True)
    for ob in objects:
        ob.select_set(True)
        bpy.ops.wm.stl_export(filepath=str(root/(ob.name.replace(' • ','-')+'.stl')),export_selected_objects=True)
        ob.select_set(False)

if os.environ.get('RIG','1')!='0':
    for script in ['rig.py','pile.py','expression.py','motion.py','beacon.py','opening.py','publish.py']:
        if (HERE/script).exists():
            exec(compile((HERE/script).read_text(),str(HERE/script),'exec'))
