"""N’KaoPan's open smile and propeller cap, built from model.py's helpers."""

def pan_face():
    charcoal=material('Pan • Mouth',lin('302F35'),.78,0,.04,.06)
    coral=material('Pan • Tongue',lin('FF8054'),.75,0,.04,.08)
    # Half-width, upper lip centre, opening height, lift at the corners.
    poses={
        'Basis':(.233,-.177,.265,.048),
        'Grin':(.275,-.143,.322,.061),
        'Thoughtful':(.146,-.210,.100,.013),
        'Concern':(.156,-.203,.073,-.061),
        'Firm':(.181,-.205,.058,-.024),
        'Gasp':(.117,-.143,.312,-.036),
        'SpeakWide':(.247,-.192,.156,.049),
        'SpeakSmall':(.126,-.225,.059,.016),
        'SpeakDeep':(.17,-.146,.32,.024),
    }

    # Normalized aperture. Use the same lower ellipse for the tongue's edge.
    def floor(x):return .24+.76*sqrt(max(0,1-x*x))
    right=[(.77*i/8,0) for i in range(8)]
    for i in range(7):
        a=i*pi/14
        right.append((.77+.23*sin(a),.24*(1-cos(a))))
    for i in range(17):
        x=cos(i*pi/32)
        right.append((x,floor(x)))
    mouth=right+[(-x,y) for x,y in reversed(right[1:-1])]
    tongue=[(.656*c,floor(.656*c)-.005+.235*(d-abs(d))) for c,d in polar(48)]

    def outline(name,shape):
        width,level,height,lift=poses[shape]
        is_tongue=name=='Tongue'
        path=tongue if is_tongue else mouth
        # The two low mouth shapes recover a closed expression by tucking the
        # tongue under the dark panel. The two meshes share Smile's controls.
        hide=is_tongue and shape in ('Concern','Firm')
        base=.017 if is_tongue else 0.
        rows=[]
        for k,depth in [(.09,.035),(.5,.034),(.85,.033),(.96,.032),(.994,.030),
                        (1,.026),(1,.007),(.97,-.014),(.74,-.018),(.1,-.018)]:
            row=[]
            for u,v in path:
                a=k*u
                b=mix(.80 if is_tongue else .47,v,k)
                h=level+lift*a*a-height*b
                x=width*a
                y=fy(x,h)+(.021 if hide else -base)-depth
                point=(x,y,Z+h)
                # loft and morph automatically wrap Smile on the panel.
                row.append(contour('Smile',point) if is_tongue else point)
            rows.append(row)
        return rows

    for name,mat in [('Smile',charcoal),('Tongue',coral)]:
        obj=loft(name,outline(name,'Basis'),mat,'Smile')
        if TOY:continue
        for key in poses:
            if key=='Basis':continue
            rows=outline(name,key)
            verts=[p for row in rows for p in row]
            verts.extend(sum(map(Vector,row),Vector())/len(row) for row in (rows[0],rows[-1]))
            morph(obj,key,verts)

def pan_cap():
    gold=material('Pan • Sunflower',lin('FFB51D'),.63,.045,.14,.15)
    sunset=material('Pan • Tangerine',lin('F47234'),.71,.04,.21,.14)
    lagoon=material('Pan • Lagoon',lin('20AEB2'),.71,.04,.21,.14)
    graphite=material('Pan • Spindle',lin('3B3940'),.61,0,.05,.16)
    # Crown, bill and pin share the non-stretching antenna attachment.
    seat=Z+.825
    peak=seat+.482
    reach=.497 if LIMBED else .367
    back=.341 if LIMBED else .251
    # Pair opposite panels so each web mesh has one material. The inner
    # radius and support rings leave the centre under the spindle hidden.
    profile=[(.944,-.079),(.989,-.071),(.999,-.062)]
    profile.extend((cos(j*pi/32),-.056+.538*sin(j*pi/32)) for j in range(16))
    profile.extend(((.053,.481),(.024,.482)))
    edge=pi/6+.004
    sections=[(-edge,.028),(-edge,.87),(-edge,.984),(-edge,.994),(-.505,.999)]
    sections.extend((j*pi/36,1.) for j in range(-5,6))
    sections.extend(((.505,.999),(edge,.994),(edge,.984),(edge,.87),(edge,.028)))
    for index,(name,mat) in enumerate([('Gold',gold),('Lagoon',lagoon),('Sunset',sunset)]):
        vertices=[]; faces=[]
        n=len(sections)
        for opposite in (0,pi):
            theta=index*pi/3+opposite
            start=len(vertices)
            for j,(radius,h) in enumerate(profile):
                for i,(angle,k) in enumerate(sections):
                    a=theta+angle
                    x=.574*radius*k*sin(a)
                    # Fit the rear hem to the rounded back of each shell.
                    d=-cos(a)
                    y=radius*k*(reach*d-(reach-back)*max(0,d)**2)
                    vertices.append((x,y,seat+h))
                    if j:
                        p=start+j*n+i
                        q=start+j*n+(i+1)%n
                        faces.append((p-n,q-n,q,p))
            for ring in (start,len(vertices)-n):
                cap=len(vertices)
                vertices.append(tuple(sum(map(Vector,vertices[ring:ring+n]),Vector())/n))
                faces.extend((ring+i,ring+(i+1)%n,cap) for i in range(n))
        mesh('Cap.'+name,vertices,faces,mat,'Antenna')

    # A rounded, slightly downturned bill reaches out above the white panel.
    front=.866 if LIMBED else .668
    rear=.14 if LIMBED else .09
    rows=[]
    for k,dz in [(.08,-.022),(.65,-.022),(.92,-.022),(.977,-.019),(.997,-.009),
                 (1,.001),(.99,.012),(.963,.021),(.89,.024),(.54,.026),(.08,.026)]:
        row=[]
        for c,d in polar(64):
            x=.524*k*math.copysign(abs(c)**.787,c)
            t=.5-.5*k*math.copysign(abs(d)**.767,d)
            y=-mix(rear,front,t)
            z=seat+.014-.092*t**1.65-.033*(x/.524)**2+dz
            row.append((x,y,z))
        rows.append(row)
    loft('Visor',rows,gold,'Antenna')

    # Build the repurposed antenna without the regular post's profile warp.
    def replace_name(obj,name):
        weights[name]=weights.pop(obj.name)
        obj.name=name
        obj.data.name=name
    pin=[[(r*c,r*d,peak+h) for c,d in polar(32)] for h,r in
         ((-.066,.042),(-.01,.044),(.006,.044),(.028,.042),(.097,.042),(.126,.034))]
    replace_name(loft('Pin',pin,graphite,'Antenna'),'Antenna • Stem')
    center=peak+.11
    hub=[]
    for i in range(-9,10):
        a=i*pi/20
        hub.append([(.082*cos(a)*c,.082*cos(a)*d,center+.082*sin(a)) for c,d in polar(36)])
    replace_name(loft('Hub',hub,gold,'Tip'),'Antenna • Tip')

    # Two pitched foils taper at the spindle and round over at the outer edge.
    for sign,side in ((1,'L'),(-1,'R')):
        rows=[]
        a=sign*radians(31)
        for x,r in ((.028,.019),(.064,.026),(.097,.037),(.146,.055),(.205,.074),
                    (.256,.089),(.307,.096),(.347,.095),(.386,.081),(.414,.058),
                    (.43,.032),(.435,.012)):
            row=[]
            for c,d in polar(28):
                y=r*c
                z=.62*r*d
                row.append((sign*x,y*cos(a)-z*sin(a),center-.017-.021*smooth(x/.36)+y*sin(a)+z*cos(a)))
            rows.append(row)
        loft('Propeller.'+side,rows,gold,'Rotor')
    return (0,0,center)

def build_pan():
    for name in ('Smile','Antenna • Stem','Antenna • Tip'):
        old=bpy.data.objects[name]
        data=old.data
        objects.remove(old)
        weights.pop(name)
        bpy.data.objects.remove(old,do_unlink=True)
        bpy.data.meshes.remove(data)
    pan_face()
    return pan_cap()

ROTOR_CENTER=build_pan()
ROTOR_AXIS=(0,0,1)
