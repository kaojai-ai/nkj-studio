"""N'KaoOk and N'KaoPro accessories. Executed in model.py's build context.

All parts follow the shell. Each accessory has the same topology in Basic,
Mini and Full. Dimensions are in shell space, with the front toward -Y.
"""

def care_accessories():
    bpy.context.view_layer.update()
    shell = bpy.data.objects['Shell']

    def mount(x, z):
        hit, point, _, _ = shell.ray_cast((x, -2, z), (0, 1, 0))
        if not hit:
            raise ValueError('Accessory mount misses the shell')
        return point

    def component(name, mat, pieces):
        # A set of closed sweeps with one shared material and one rigid bind.
        verts, faces = [], []
        for rows, loop in pieces:
            n, first = len(rows[0]), len(verts)
            verts.extend(tuple(p) for row in rows for p in row)
            for j in range(len(rows) if loop else len(rows)-1):
                a, b = first+j*n, first+((j+1) % len(rows))*n
                for i in range(n):
                    k = (i+1) % n
                    faces.append((a+i, a+k, b+k, b+i))
            if not loop:
                for j in (0, len(rows)-1):
                    a, c = first+j*n, len(verts)
                    verts.append(tuple(sum(map(Vector, rows[j]), Vector())/n))
                    faces.extend((a+i, a+(i+1)%n, c) for i in range(n))
        mesh(name, verts, faces, mat, 'Shell')

    if CAST == 'KaoOk':
        # Seat the pin in the rounded upper corner. The outward tilt keeps
        # the six petals clear of the curved white panel in profile.
        normal = Vector((-.34, -1, .37)).normalized()
        right = Vector((1, -.34, 0)).normalized()
        up = normal.cross(right)
        center = mount(-.655, Z+.717) + .068*normal
        petals = []
        for i in range(6):
            theta = radians(94+60*i)
            radial = cos(theta)*right + sin(theta)*up
            tangent = -sin(theta)*right + cos(theta)*up
            rows = []
            for r, w, d in ((.022,.014,.026),(.053,.035,.043),(.10,.064,.057),
                            (.143,.085,.067),(.185,.100,.075),(.214,.102,.077),
                            (.247,.096,.072),(.276,.080,.060),(.299,.055,.040),
                            (.311,.030,.023),(.315,.012,.010)):
                origin = center+r*radial+(.032*(r/.315)**2-.009)*normal
                rows.append([origin+w*c*tangent+d*s*normal for c,s in polar(16)])
            petals.append((rows,False))
        component('Daisy.Petals', material('Daisy | Ivory',lin('FFFCF5'),.75,.055,.13,.15), petals)
        rows = [[center+d*normal+r*(c*right+s*up) for c,s in polar(24)]
                for d,r in ((-.131,.032),(-.116,.062),(-.041,.074),(.014,.093),
                            (.055,.101),(.077,.098),(.094,.088),(.109,.069),
                            (.121,.046),(.127,.016))]
        component('Daisy.Center', material('Daisy | Pollen',lin('FFBE19'),.66,.04,.14,.18),
                  [(rows,False)])
        return

    def panel(x, h):
        return contour('Face',(x,fy(x,h),Z+h))[1]

    # Keep the marks on the same curved surface and preserve every speech
    # and expression key. A little vertical clearance above the smile lets
    # the rounded ends and the single tear read below the glasses.
    lift=.057
    for name,dy in (('Eye.L',lift),('Eye.R',lift),('Smile',-.034),('Tear',-.129)):
        if name not in bpy.data.objects:
            continue
        data=bpy.data.objects[name].data
        keys=data.shape_keys.key_blocks if data.shape_keys else []
        for points in ([key.data for key in keys] if keys else [data.vertices]):
            for point in points:
                x,y,z=point.co
                h=z-Z
                point.co=(x, y+panel(x,h+dy)-panel(x,h), z+dy)
        if keys:
            for v,k in zip(data.vertices,keys[0].data):
                v.co=k.co
        data.update()

    def rounded(a, exponent=.65):
        return math.copysign(abs(a)**exponent,a)

    def bezier(p,q,r,s,n):
        for i in range(n):
            t=i/n
            yield (1-t)**3*p+3*(1-t)**2*t*q+3*(1-t)*t*t*r+t**3*s

    # Each open lens follows the face crown. Rounded-square rims leave the
    # eyes unobstructed. The bridge and temples are separate closed sweeps.
    path = []
    for curve,n in [
        (((.208,.320),(.332,.324),(.487,.324),(.598,.320)),10),
        (((.598,.320),(.698,.317),(.727,.283),(.727,.184)),8),
        (((.727,.184),(.727,-.100),(.697,-.163),(.453,-.163)),12),
        (((.453,-.163),(.180,-.163),(.083,-.120),(.083,.143)),14),
        (((.083,.143),(.083,.269),(.114,.317),(.208,.320)),9)]:
        path.extend(bezier(*map(Vector,curve),n))
    glasses=[]
    for side in (-1,1):
        rows=[]
        for i,(x,h) in enumerate(path):
            dx,dz=(path[(i+1)%len(path)]-path[i-1]).normalized()
            rows.append([(side*(x-.045*dz*rounded(c)),panel(x,h+lift)-.055-.041*rounded(s),
                          Z+h+lift+.045*dx*rounded(c)) for c,s in polar(12)])
        glasses.append((rows,True))
        # A padded hinge turns around the edge into a short side piece.
        h=.284+lift
        y=panel(.695,h)-.055
        hinge=list(bezier(Vector((.658,y-.008)),Vector((.952,y+.009)),
                          Vector((.997,-.352 if LIMBED else -.257)),Vector((.970,.010)),18))
        hinge.append(Vector((.970,.010)))
        rows=[]
        for i,(x,depth) in enumerate(hinge):
            dx,dy=(hinge[min(i+1,len(hinge)-1)]-hinge[max(0,i-1)]).normalized()
            k=1-.32*smooth(i/18)
            rows.append([(side*(x-.044*dy*rounded(c)),depth+.044*dx*rounded(c),
                          Z+h-.05*i/18+.067*k*rounded(s)) for c,s in polar(12)])
        glasses.append((rows,False))
    rows=[]
    for i in range(-6,7):
        x=.105*i/6
        h=.217+lift-.028*(i/6)**2
        rows.append([(x,panel(x,h)-.057-.042*rounded(c),Z+h+.044*rounded(s))
                     for c,s in polar(12)])
    glasses.append((rows,False))
    component('Glasses',material('Glasses | Charcoal',lin('232730'),.53,.025,.035,.28),glasses)

    # The knot sits in the lower border. A small soft fold and a rounded
    # diamond tip keep the tie dimensional and clear of the legs.
    x=.033
    top=Z-.648
    y=mount(x,top-.072).y-.048
    pieces=[]
    for profile in (
        ((0,.048,.039),(.009,.104,.058),(.025,.133,.077),(.055,.139,.083),
         (.114,.121,.074),(.152,.095,.066),(.174,.079,.054),(.180,.053,.041)),
        ((.143,.054,.027),(.17,.078,.049),(.205,.086,.053),(.280,.112,.056),
         (.385,.135,.057),(.435,.139,.056),(.463,.127,.054),(.536,.060,.036),
         (.570,.022,.016),(.574,.009,.008))):
        rows=[]
        for dist,w,d in profile:
            # Mini's compact stance leaves less space below the knot.
            drop=dist-.15*max(0,dist-.18) if MINI else dist
            depth=y+.033*smooth((dist-.14)/.31)
            rows.append([(x+w*rounded(c,.81),depth+d*s-.010*c*c,top-drop)
                         for c,s in polar(24)])
        pieces.append((rows,False))
    component('Tie',material('Tie | Lagoon',lin('20B9B6'),.70,.05,.14,.15),pieces)

care_accessories()
