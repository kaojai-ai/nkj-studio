"""Loops at 24 fps. Local +X is character left, -Y faces the audience."""
from mathutils import Euler
def R(x=0,y=0,z=0):
    return Euler(tuple(map(radians,(x,y,z))),'XYZ').to_quaternion()
def setbone(name,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
    p=bones[name]
    p.location=loc
    p.rotation_quaternion=rot if isinstance(rot,Quaternion) else R(*rot)
    p.scale=scale
sole_points={o.name[-2:]:[v.co-centers['Foot'+o.name[-2:]] for v in o.data.vertices if v.co.z<.31] for o in objects if o.name.startswith('Leg')}
def pose(action,u):
    apply_face(action,u)
    a=2*pi*u
    sn=sin(a);cs=cos(a)
    ease=(1-cs)*.5
    beat=(1-cos(2*a))*.5
    b=.5-.5*cos(4*a)
    e=smooth(ease*2.35)
    lx=ly=h=rx=ry=rz=stretch=travel=0.
    flex=0.
    arms={1:[0,0,0,0,0,0,0],-1:[0,0,0,0,0,0,0]}
    # lift at shoulder, bend, wrist, forward pitch, forward elbow, thumb roll, fan
    feet={1:[0,0,0,0,0,0],-1:[0,0,0,0,0,0]}
    if action=='Idle':
        h=.044*ease if LIMBED else .124*ease
        ry=1.85*sn;rx=1.3*ease
        stretch=.012*ease
        for s in arms:arms[s][0]=3*ease+s*sn
    if action in ('Bounce','Jump'):
        j=action=='Jump'
        flight=max(0,1-((u-.5)/(.265 if j else .333))**2)
        if not j and not LIMBED:flight=ease
        crouch=math.exp(-((u-(.206 if j else .151))/.078)**2)+math.exp(-((u-(.794 if j else .849))/.078)**2)
        travel=(.64 if j else .251)*flight
        h=-.112*crouch+.028*flight
        stretch=(-.078*crouch+.046*flight) if j else (-.056*crouch+.026*flight)
        if j:
            ry=-5*flight
            rx=-6*crouch+4*flight
        for s in arms:
            arms[s]=[(63 if j else 19)*flight-3*crouch,(39 if j else 12)*flight,0,0,-9*flight,116*flight if j else 0,0]
            feet[s]=[s*.075*flight,s*.083*flight,.055*flight,(18+s*12)*flight,-s*10*flight,0]
    if action=='Dance':
        # Two alternating accents per bar, each answered by a smaller hop.
        side=sin(a*2)
        hop=(1-cos(8*a))*.5
        acc=(1-cos(4*a))*.5
        lx=.105*side
        h=.064*hop+.036*acc-.04
        travel=(.054 if LIMBED else .137)*acc
        ry=9*side;rz=18*sin(2*a-.62);rx=-5*cos(4*a-.75)
        stretch=-.028*cos(8*a)
        for s in arms:
            raiseup=.5+.5*s*side
            arms[s]=[13+42*raiseup,14+32*raiseup,9*sin(4*a),-10*hop,12*side,100*raiseup,7*sn]
            foot=max(0,-s*side)**2
            feet[s]=[s*.104*foot,-.147*foot,.139*foot,-12*foot,-s*7*foot,5*s*foot]
    if action in ('LookAround','Think'):
        think=action=='Think'
        rz=24*sn if not think else 13*e
        ry=4*sn if not think else 10*e
        rx=5*beat if not think else 9*e
        lx=.05*sn
        h=.053*beat
        if not LIMBED:h+=.071*ease
        # A deliberate, sub-degree lean is the only independent movement.
        flex=.55*e if think else .65*sn

    if action in ['Bow','Wai']:
        dip=smooth((ease-.22)/.78)
        rx=-(19 if action=='Wai' else 29)*dip
        h=-.107*dip
        ly=(.79*sin(radians(-rx))-.015*dip) if LIMBED else -.051*dip
        for s in arms:arms[s]=[-5*ease,-7*ease,0,-18*ease,-9*ease,0,0]
    if action=='Celebrate':
        ry=7*sn;rz=7*sin(a-.61)
        h=-.06+.087*b
        travel=.107*beat
        stretch=-.026*cos(4*a)
        for s in arms:arms[s]=[49+11*b+s*6*sn,58+17*sin(4*a-.4),-5*b,-7,0,136,0]
    if action in ['Wave','Hello']:
        # Hold the single, open silhouette of the approved reference.
        w=sin(3*a)
        ry=-3.9+1.85*sn; rz=-2+3*sn;rx=1.1*sn
        lx=-.012+.028*sn
        h=.014+.045*beat
        arms[-1]=[-1+1.3*sn,2+4.3*w,3*w,-167-4*sn,0,5*w,0]
        arms[1]=[.5+3*sn,0,0,-4,-2,3,0]
        if action=='Wave':
            feet[1][0]=.01
        else:
            for s in arms:
                arms[s]=[i*e for i in arms[s]]
            ry*=e;lx*=e;rz*=e;h*=e
    if action in ['Walk','Run']:
        run=action=='Run'
        ry=(4 if run else 2.6)*cs
        rz=(11 if run else 7)*sn
        rx=-8 if run else -3
        ly=.119 if run else .038
        lx=.04*cs
        h=.062*(1-beat)-(.007 if run else .035)
        travel=.124*max(0,1-2*beat) if run else 0
        for s in arms:
            swing=s*sn
            rise=max(0,s*cs)
            feet[s]=[s*.017,-(.277 if run else .267)*swing,(.17 if run else .153)*rise,((15 if run else 14)*rise-(15 if run else 18)*swing)*smooth(rise*3),0,0]
            arms[s]=[8 if run else 3,3,0,(49 if run else 27)*swing,-38 if run else -11,0,-swing*10]
    if action in ('Present','Point'):
        ry=-7*e;rz=10*e;h=.048*e
        arms[1]=[(36 if action=='Point' else 14)*e,(46 if action=='Point' else 36)*e,8*e,-21*e,-12*e,110*e,0]
        arms[-1]=[(-4 if action=='Point' else 13)*e,(3 if action=='Point' else 28)*e,0,-25*e,-14*e,20*e,0]
    # Everyday gestures are readable from the body alone.
    if action=='Nod':
        dip=pulse(u,.045,.245,.47)+.66*pulse(u,.43,.665,.92)
        rx=-14*dip+2*pulse(u,.26,.385,.49)
        ly=.145*dip if LIMBED else -.043*dip
        h=-.065*dip
        for s in arms:arms[s]=[1.8*dip,0,0,-7*dip,0,0,0]
    if action=='ShakeHead':
        lateral=sin(4*pi*u)*smooth(ease*2.3)
        rz=20*lateral
        ry=-3.2*lateral
        lx=.042*lateral
        h=.033*ease
        for s in arms:arms[s]=[3*ease,0,0,s*13*lateral,0,0,0]
    if action=='Listen':
        look=smooth(u/.23)*smooth((1-u)/.27)
        nod=pulse(u,.46,.54,.65)
        ry=11*look;rz=-11*look;rx=-4*look-4*nod
        ly=.06*look if LIMBED else 0
        lx=-.098*look;h=.026*look-.025*nod
        arms[1]=[6*look,4*look,0,-6*look,0,0,0]
        arms[-1]=[-2*look,10*look,0,-20*look,-2*look,0,0]
    if action in ('Speak','Explain','IntroThai','IntroEnglish'):
        intro=action.startswith('Intro')
        # Small gestures frame each clause. The eyes stay at their rest shape.
        first=pulse(u,.012,.162 if action=="IntroThai" else .225,.482)
        second=pulse(u,.47,.76,.99)
        stress=pulse(u,.71,.82,.915)
        rx=-(5.2*first+2.7*second+2*stress)
        ry=-3.2*first+3.5*second
        rz=4*first-4*second
        lx=.03*(first-second);ly=-(.008*rx) if LIMBED else 0.
        h=.04*beat-.025*stress+.021*ease
        if not LIMBED:h+=.078*ease
        for s in arms:
            v=first if s==-1 else second
            arms[s]=[6*v,6*v,0,-10*v,-9*v,0,0]
        if action=='Explain':
            for s in arms:
                hand=first if s==-1 else second
                arms[s]=[23*hand,40*hand,8*hand,-27*hand,-13*hand,106*hand,0]
        if intro:
            raised=smooth((u-.018)/.115)*smooth((.455-u)/.16)
            w=sin(10*pi*u)
            arms[-1]=[-raised,(3+3.8*w)*raised,2*w*raised,(-166+3*w)*raised,0,3*w*raised,0]
            offer=smooth((u-.42)/.185)*smooth((.992-u)/.14)
            arms[1]=[(23+6*stress)*offer,37*offer,6*offer,-31*offer,-12*offer,116*offer,0]
            if action=='IntroEnglish':
                arms[-1]=[x+y*stress for x,y in zip(arms[-1],[17,17,0,-22,-10,20,0])]
    if action=='TaglineThai':
        # A small tilt into the short invitation, then offer an open palm.
        notice=pulse(u,.016,.176,.402)
        offer=smooth((u-.056)/.318)*smooth((.99-u)/.247)
        accent=pulse(u,.486,.634,.846)
        ry=7.1*notice-5.2*offer;rx=-6*accent;rz=6*offer-5*notice
        h=.041*notice+.058*offer-.068*accent
        lx=.047*offer-.043*notice;ly=.063*accent if LIMBED else 0.
        arms[1]=[(21+5*accent)*offer,40*offer,8*offer,-34*offer,-14*offer,100*offer,0]
        arms[-1]=[7*offer,2*offer,0,-13*offer,-4*offer,4*offer,0]
    if action=='HelpThai':
        first=pulse(u,.047,.254,.475)
        second=pulse(u,.435,.68,.92)
        accent=pulse(u,.711,.816,.921)
        ry=-4*first+3*second;rx=-6.4*accent
        rz=-7*second+5*first
        h=.061*first+.046*second-.047*accent;ly=.063*accent if LIMBED else 0.
        lx=.043*second-.04*first
        arms[-1]=[27*second,35*second,6*second,-29*second,-16*second,100*second,0]
    if action=='HighFive':
        raised=smooth((u-.04)/.37)*smooth((.94-u)/.32)
        hit=pulse(u,.385,.485,.61)
        arms[-1]=[3*raised,11*raised,-2*raised,(-164*raised+31*hit),12*hit,-8*raised,0]
        ry=4.8*raised;rz=-8.4*raised
        lx=-.046*raised;h=.081*raised-.046*hit
        arms[1]=[8*raised,5*raised,0,14*raised,0,0,0]
    if action=='Sorry':
        dip=smooth((u-.135)/.234)*smooth((.88-u)/.233)
        rx=-11.8*dip
        ly=.14*dip if LIMBED else -.035*dip
        h=-.109*dip
    if action=='Euphoria':
        jump=max(0,1-((u-.404)/.213)**2)
        extra=max(0,1-((u-.745)/.096)**2)
        dip=pulse(u,.028,.15,.25)+pulse(u,.555,.63,.71)+.51*pulse(u,.802,.85,.95)
        reach=smooth((u-.08)/.145)*smooth((.967-u)/.17)
        travel=.464*jump+.114*extra
        h=-.12*dip+.013*reach
        ry=5*jump-2.1*extra
        rz=4.8*jump
        stretch=-.059*dip+.027*jump
        for s in arms:
            arms[s]=[55*reach+7*jump,57*reach+8*extra,0,-12*reach,-5*reach,120*reach,0]
            feet[s]=[s*.128*jump,s*.082*jump,.052*jump,(21+s*9)*jump,-s*13*jump,0]
    if action=='Angry':
        firm=smooth((u-.04)/.19)*smooth((.94-u)/.18)
        stomp=pulse(u,.16,.27,.37)
        impact=pulse(u,.30,.365,.51)
        rx=-7*firm-3*impact
        ly=.085*firm if LIMBED else -.088*firm
        lx=.055*stomp+.014*firm*sin(a*4)
        h=-.06*firm+.021*stomp-.048*impact
        stretch=-.033*impact
        for s in arms:arms[s]=[7*firm,-5*firm,0,-23*firm-7*impact,-30*firm,-18*firm,0]
        feet[-1]=[-.03*stomp,-.068*stomp,.117*stomp,8*stomp,0,0]
    if action=='Frightened':
        recoil=smooth((u-.035)/.122)*smooth((.94-u)/.28)
        jump=max(0,1-((u-.237)/.13)**2)
        brace=pulse(u,.315,.389,.53)
        quiver=sin(7*a)*pulse(u,.37,.496,.715)
        rx=9.8*recoil+4*jump;ry=2*quiver-3.4*recoil
        ly=-.087*recoil if LIMBED else .126*recoil
        lx=.024*quiver
        travel=.248*jump;h=.047*recoil-.103*brace
        stretch=.03*jump-.043*brace
        for s in arms:
            arms[s]=[11*recoil+11*jump,19*recoil,0,-65*recoil-3*quiver,-33*recoil,0,s*4*quiver]
            feet[s]=[s*.04*jump,0,.046*jump,9*jump,0,0]
    if MINI:
        # Mini has less leg travel. Keep the upper body expressive without
        # transferring the larger form's stride or crouch to the short feet.
        lx*=.5; ly*=.72; h*=.50; travel*=.72
        rx*=.65; ry*=.68; rz*=.68
    setbone('Root',(0,0,travel))
    r=R(rx,ry,rz)
    shell_scale=(1-.43*stretch,1-.37*stretch,1+stretch)
    setbone('Shell',(lx,ly,h),r,shell_scale)
    # Anchor at the top of the moving shell and cancel its squash on the
    # post. The post and ball share a fixed axis and length, including on
    # takeoff and landing. The signal cue is a material change only.
    setbone('Antenna',rot=(0,flex,0),scale=tuple(1/k for k in shell_scale))
    setbone('Tip')
    if CAST=='KaoPan':
        # Complete whole revolutions in each loop. The hub stays fixed to Tip.
        turns=max(1,round(clips.get(action,0)/48))
        setbone('Rotor',rot=Quaternion(ROTOR_AXIS,a*turns))
    setbone('Eyes');setbone('Smile')
    if MINI:
        mini_pose(action,u,arms,feet,r,shell_scale,Vector((lx,ly,h)))
        return
    if not FULL:return
    for s,suf in ((1,'.L'),(-1,'.R')):
        up,bend,wrist,pitch,pitch2,roll,fan=arms[s]
        setbone('Arm'+suf,rot=R(pitch,-s*up,-s*fan))
        elbow_offset=Vector((s*.035*max(0,bend)/70,0,0))
        turn=0
        if s==-1 and action in ('Wave','Hello','HighFive','IntroEnglish','IntroThai'):
            if action in ('Wave','Hello'):raised=1 if action=='Wave' else e
            reach=.081+.039*max(0,-sin(3*a))**2+.033*sin(pi*raised)
            elbow_offset=Vector((s*reach,0,.088))*raised
            turn=25*raised
        setbone('Elbow'+suf,loc=elbow_offset,rot=R(pitch2,-s*bend,0))
        setbone('Hand'+suf,loc=(s*.023*max(0,bend)/60,0,-.018*max(0,bend)/60),rot=R(0,-s*wrist,turn))
        setbone('Thumb'+suf,rot=R(0,0,s*roll*.074))
        apology=action in ('Wai','Sorry')
        thinking=action=='Think' and s==-1
        showing=action in ('Explain','HelpThai') and s==1
        if apology or thinking or showing:
            if apology:
                v=smooth(ease*2.26) if action=='Wai' else smooth((u-.07)/.21)*smooth((.96-u)/.19)
            elif thinking:v=e
            else:v=smooth(u/.2)*smooth((.98-u)/.22)
            root=centers['Arm'+suf]
            eb=centers['Elbow'+suf]
            palm=centers['Hand'+suf]
            start=Vector((s*.869,-.265,Z-.279))
            elbow=Vector((s*.777,-.86,Z-.906))
            fingertip=Vector((s*.155,-1.07,Z-.645))
            extension,arch,roll=.781,24,38
            if thinking:
                elbow=Vector((s*.874,-.813,Z-.823))
                fingertip=Vector((s*.355,-1.12,Z-.438))
                extension,arch,roll=.33,19,37
            if showing:
                start=Vector((s*.88,-.26,Z-.19))
                elbow=Vector((s*1.255,-.629,Z-.728))
                fingertip=Vector((s*.664,-1.081,Z-.787+.113*second))
                extension,arch,roll=.20,2,29
            spread=Vector((s*.22,-.03,0))*sin(pi*v)
            mid=elbow+spread
            rot1=(eb-root).rotation_difference(mid-start)
            rot2=(Vector((s*1.325,-.231,Z-.737))-eb).rotation_difference(fingertip-mid)
            q=Quaternion().slerp(rot1,v)
            q2=Quaternion().slerp(rot2,v)
            setbone('Arm'+suf,(start-root)*v,q)
            # Sweep in front of the case before meeting at center.
            clearance=Vector((s*.16,-.321,0))*sin(pi*v)
            setbone('Elbow'+suf,q.inverted()@((mid-start)*v+(eb-root)*(1-v)+clearance)-(eb-root),q.inverted()@q2)
            setbone('Hand'+suf,loc=(palm-eb)*extension*v,rot=R(0,s*arch*v,s*roll*v))
            setbone('Thumb'+suf,rot=R(0,0,s*5*v))
        hip=centers['Thigh'+suf];knee=centers['Shin'+suf];foot=centers['Foot'+suf]
        dx,dy,dz,fx,fy_,fz=feet[s]
        footrot=R(fx,fy_,fz)
        # The lowest edge of the rolling sole must clear the stage.
        if abs(fx)+abs(fy_)>1e-6:
            lift=-foot.z-min((footrot@p).z for p in sole_points[suf])
            dz=max(dz,lift+.00045)
        delta=Vector((dx,dy,dz))
        origin=centers['Shell']
        moved=origin+r@((hip-origin)*Vector(shell_scale))+Vector((lx,ly,h))
        hipoffset=moved-hip
        # Independent landing targets with a compliant knee.
        kneeoffset=hipoffset*.485+delta*.515+Vector((0,-max(0,dz-h)*.22-min(.076,max(0,-rx*.0038)),0))
        hiprot=R(rx*.75,ry*.52,rz*.53)
        kneerot=R(-dy*18,-dx*22,rz*.21)
        setbone('Thigh'+suf,hipoffset,hiprot)
        setbone('Shin'+suf,hiprot.inverted()@(knee+kneeoffset-moved)-(knee-hip),hiprot.inverted()@kneerot)
        setbone('Foot'+suf,kneerot.inverted()@(foot+delta-knee-kneeoffset)-(foot-knee),kneerot.inverted()@footrot)
clips={'Idle':72,'Bounce':32,'Dance':96,'LookAround':84,'Think':72,'Bow':60,'Celebrate':72}
clips.update({'Nod':48,'ShakeHead':48,'Listen':72,'Speak':96,**{name:len(curves)-1 for name,curves in recordings.items()},
              'Sorry':96,'Euphoria':72,'Angry':72,'Frightened':72})
if LIMBED:clips.update({'Wave':64,'Hello':72,'Walk':24,'Run':16,'Jump':36,'Wai':72,'Present':72,'Point':60,'HighFive':64,'Explain':96})
if MINI:clips.pop('Wai')
if os.environ.get('TESTPOSE'):
    for ob in objects:
        ob.modifiers['Polish • Render'].show_render=False
    sc.render.use_persistent_data=True
    for key in os.environ.get('TESTPOSE').split(','):
        name,phase,angle=key.split('_')
        pose(name,float(phase))
        camera(float(angle),0,4.21 if FULL else 3.5,1.665 if FULL else 1.45)
        render(Path(os.environ['TESTDIR'])/(key+'.png'),int(os.environ.get('PX',480)),int(os.environ.get('SAMPLES',6)))
pose('Rest',0)

if os.getenv('POSED'):
    pose('Wave' if FULL else 'Rest',0)
    bpy.context.view_layer.update()
    root=Path(os.environ['PARTS'])/FORM
    root.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
        bpy.ops.wm.stl_export(filepath=str(root/(ob.name.replace(' • ','-')+'.stl')),export_selected_objects=True)
        ob.select_set(False)
