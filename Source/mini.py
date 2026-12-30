"""Mini form. This file runs in model.py's construction context.

The arms are continuous soft drops, without the full-size mitten's thumb.
The two close-set column feet meet the shell directly and have flat soles.
"""
MINI_STANCE=.29

def mini_limbs(s,side):
    suffix='.'+side
    def foot_ring(z,rx,ry,toe=0):
        row=[]
        for c,d in polar(48):
            # A small rounded front bulge tapers out into the short shank.
            x=math.copysign(abs(c)**.86,c)
            y=math.copysign(abs(d)**.86,d)
            row.append((s*(MINI_STANCE+rx*x),.008+ry*y-toe*((1-d)*.5)**1.45,z))
        return row
    rows=[foot_ring(*ring) for ring in (
        (0,.068,.075,.05),(0,.13,.138,.072),(0,.164,.178,.087),
        (.005,.189,.199,.093),(.017,.214,.22,.098),(.036,.233,.238,.105),
        (.059,.246,.252,.11),(.093,.256,.262,.114),(.14,.259,.267,.108),
        (.183,.258,.266,.095),(.213,.256,.265,.079),(.25,.254,.262,.051),
        (.278,.252,.258,.032),(.308,.249,.254,.015),(.337,.247,.249,.006),
        (.367,.245,.245),(.407,.245,.24),(.455,.245,.236),
        (.51,.243,.225),(.57,.227,.208),(.619,.18,.164),(.655,.108,.10),(.675,.035,.035))]
    def foot_weights(p):
        f=min(1,max(0,(p.z-.12)/.335))
        return {'Foot'+suffix:(1-f)**2,'Shin'+suffix:2*f*(1-f),'Thigh'+suffix:f*f}
    loft('Leg'+suffix,rows,fabric,foot_weights)
    if not TOY:
        rows=[foot_ring(*ring) for ring in (
            (.45,.236,.218),(.455,.25,.235),(.461,.257,.245),(.471,.259,.248),
            (.48,.256,.246),(.491,.246,.24),(.503,.235,.23))]
        loft('Socket.Leg'+suffix,rows,seam,'Shell')
        rows=[]
        for dx,r in [(-.084,.122),(-.04,.16),(-.011,.181),(.006,.185),(.012,.18),(.021,.165),(.025,.137)]:
            rows.append([(s*(.987+dx-.046*max(0,-c)**2-.012*max(0,-d)**2),-.18+r*c,Z-.248+r*d) for c,d in polar(40)])
        loft('Socket.Arm'+suffix,rows,seam,'Shell')
    rows=[];indexes=[]
    a0=radians(39)
    def ring(u,offset=0,k=1):
        angle=a0+(pi/2-a0)*u
        x=.868+.656*(sin(angle)-sin(a0))+offset*cos(angle)
        z=Z-.144+.656*(cos(angle)-cos(a0))-offset*sin(angle)
        radius=(.159+.012*smooth((u-.24)/.68))*k
        depth=radius*1.048
        # On the one-piece print, blend the inner palm into the body to
        # open the narrow V at the join. Keep the outer silhouette unchanged.
        web = .065*k**3*smooth((u-.48)/.52) if TOY else 0
        rows.append([(s*(x+radius*c*sin(angle)-web*min(c,0)**2),-.18-.055*smooth(u)+depth*d,z+radius*c*cos(angle)) for c,d in polar(44)])
        f=smooth((u-.11)/.61)
        g=smooth((u-.56)/.44)
        indexes.extend([{'Arm'+suffix:1-f,'Elbow'+suffix:f*(1-g),'Hand'+suffix:f*g}]*44)
    for i in range(9,0,-1):
        a=i*pi/20
        ring(0,-.134*sin(a),cos(a))
    for i in range(21):ring(i/20)
    for i in range(1,13):
        a=i*pi/26
        ring(1,.18*sin(a),cos(a))
    ob=loft('Arm'+suffix,rows)
    weights[ob.name]=indexes+[{'Arm'+suffix:1},{'Hand'+suffix:1}]

def mini_bones():
    for s,suf in [(1,'.L'),(-1,'.R')]:
        bone('Arm'+suf,s*.966,-.18,Z-.243,'Shell',.204)
        bone('Elbow'+suf,s*1.06,-.197,Z-.393,'Arm'+suf,.166)
        bone('Hand'+suf,s*1.108,-.232,Z-.601,'Elbow'+suf,.135)
        bone('Thigh'+suf,s*MINI_STANCE,.008,.472,'Root',.21)
        bone('Shin'+suf,s*MINI_STANCE,.008,.295,'Thigh'+suf,.155)
        bone('Foot'+suf,s*MINI_STANCE,.008,.14,'Shin'+suf,.185)

def mini_pose(action,u,arms,feet,r,shell_scale,offset):
    a=2*pi*u
    for s,suf in [(1,'.L'),(-1,'.R')]:
        up,bend,wrist,pitch,pitch2,_,fan=arms[s]
        # Short arms greet by sweeping out and up in the frontal plane.
        if s==-1 and action in ('Wave','Hello','HighFive','IntroEnglish','IntroThai'):
            if action in ('Wave','Hello'):
                raised=1 if action=='Wave' else smooth((1-cos(a))*1.175)
                wave=sin(a*3)
            else:
                raised=min(1,max(0,-pitch/164))
                wave=sin(a*5)
            up=(100+7*wave)*raised
            bend=(17+8*wave)*raised
            pitch=(-13-(23 if action=='HighFive' else 0))*raised
            fan=0
        elif action=='Bow':
            v=(1-cos(a))*.5
            up,bend,pitch=8*v,3*v,-19*v
        elif action=='Sorry':
            # With no fingered palms, lift both hands gently before the bow.
            v=smooth((u-.07)/.21)*smooth((.96-u)/.19)
            up,pitch,pitch2,fan=21*v,-66*v,-11*v,14*v
        elif action=='Think' and s==-1:
            v=smooth((1-cos(a))*1.175)
            up,pitch,pitch2,fan=35*v,-77*v,-10*v,4*v
        else:
            up+=.35*max(bend,0)
            bend*=.61
        setbone('Arm'+suf,rot=R(pitch,-s*up,-s*fan))
        setbone('Elbow'+suf,rot=R(.65*pitch2,-s*bend,0))
        setbone('Hand'+suf,rot=R(0,-s*wrist,0))
        # Keep both landing pads flat at rest. Motion travels through the short
        # ankle with progressively less influence toward the sole.
        hip=centers['Thigh'+suf];knee=centers['Shin'+suf];foot=centers['Foot'+suf]
        dx,dy,dz,fx,fy_,fz=feet[s]
        footrot=R(fx*.45,fy_*.45,fz*.65)
        dz*=.55
        if abs(fx)+abs(fy_)>1e-6:
            lift=-foot.z-min((footrot@p).z for p in sole_points[suf])
            dz=max(dz,lift+.00045)
        delta=Vector((.56*dx,.54*dy,dz))
        origin=centers['Shell']
        moved=origin+r@((hip-origin)*Vector(shell_scale))+offset
        kneeoffset=(moved-hip+delta)*.5
        middle=footrot.slerp(r,.48)
        setbone('Thigh'+suf,moved-hip,r)
        setbone('Shin'+suf,r.inverted()@(knee+kneeoffset-moved)-(knee-hip),r.inverted()@middle)
        setbone('Foot'+suf,middle.inverted()@(foot+delta-knee-kneeoffset)-(foot-knee),middle.inverted()@footrot)
