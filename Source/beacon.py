"""A dedicated armature-independent signal channel, synchronized with Studio."""
from math import sin,pi
def light_level(name,seconds):
    def smooth(u):
        u=min(1,max(0,u))
        return u*u*(3-2*u)
    t=seconds%4
    def pulse(a,b,c,d):
        return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))
    if name=='Detected':return pulse(0,.12,.32,.84)
    if name=='Thinking':return .25+.75*sin(pi*t/4)**2
    if name=='Processing':
        t=t%2
        return .13+.87*(pulse(0,.28,.38,.84)+.78*pulse(.88,1.16,1.25,1.78))
    if name=='Complete':return pulse(0,.22,2.25,3.38)
    if name=='Attention':return pulse(0,.12,.37,.60)+pulse(.82,.94,1.19,1.42)
    if name=='Steady':return 1
    return 0
def install_signal():
    controller=bpy.data.objects.new('Signal',None)
    char.objects.link(controller)
    controller.empty_display_type='PLAIN_AXES'
    controller.empty_display_size=.13
    controller['Glow']=0.
    controller.id_properties_ui('Glow').update(min=0.,max=1.,description='Antenna light, from the resting color to luminous yellow')
    controller.animation_data_create()
    for pattern in ['Off','Detected','Thinking','Processing','Complete','Attention','Steady']:
        action=bpy.data.actions.new('Signal - '+pattern)
        action.use_fake_user=True
        controller.animation_data.action=action
        for frame in range(97):
            controller['Glow']=float(light_level(pattern,frame/24))
            controller.keyframe_insert(data_path='["Glow"]',frame=frame+1)
        curve=action.fcurves[0]
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.modifiers.new('CYCLES')
        action.use_cyclic=True
        action.asset_mark()
        action.asset_data.description='Antenna light • '+pattern+' / 96 frames'
    controller.animation_data.action=None
    controller['Glow']=0.
    def driver(socket,expr):
        d=socket.driver_add('default_value').driver;d.type='SCRIPTED'
        var=d.variables.new();var.name='v';var.type='SINGLE_PROP'
        var.targets[0].id=controller;var.targets[0].data_path='["Glow"]'
        d.expression=expr
    ball=bpy.data.objects['Antenna • Tip']
    lamp=ball.active_material.copy();lamp.name='Signal | Antenna ball';ball.data.materials[0]=lamp
    tree=lamp.node_tree;principled=tree.nodes.get('Principled BSDF')
    color=tree.nodes.new('ShaderNodeMixRGB');color.name='Signal color' if CAST else 'Teal to yellow';color.location=(-340,420)
    color.inputs[1].default_value=principled.inputs['Base Color'].default_value[:]
    color.inputs[2].default_value=lin('e69e14')
    driver(color.inputs[0],'min(1.0, v*8.0)')
    tree.links.new(color.outputs[0],principled.inputs['Base Color'])
    principled.inputs['Emission Color'].default_value=lin('ffb829')
    driver(principled.inputs['Emission Strength'],'v*0.69')
    # Fibers follow the ball instead of leaving a green layer on the yellow.
    mod=ball.modifiers.get('Plush • Fibres')
    if mod:
        mod.node_group=mod.node_group.copy()
        mod.node_group.name='Signal | Tip fibers'
        fiber=mod.node_group.nodes.get('Set Material')
        fiber.inputs['Material'].default_value=lamp
    # Animate the solid viewport swatch as well.
    for index,(a,b) in enumerate(zip(lamp.diffuse_color[:] if CAST else teal,lin('ffd343'))):
        if index==3:break
        d=lamp.driver_add('diffuse_color',index).driver
        v=d.variables.new();v.name='v';v.type='SINGLE_PROP'
        v.targets[0].id=controller;v.targets[0].data_path='["Glow"]'
        d.expression=f'{a}+({b-a})*min(1,v*8.0)'
    install_compositor(sc)

def install_compositor(scene):
    """Build premultiplied glow so the halo survives a transparent PNG export."""
    scene.use_nodes=True
    scene.view_layers[0].use_pass_emit=True
    nt=scene.node_tree
    nt.nodes.clear()
    def node(kind,x,y,title):
        n=nt.nodes.new('CompositorNode'+kind)
        n.location=x,y
        n.label=title
        n.width=182
        return n
    link=nt.links.new
    render=node('RLayers',-1010,380,'Studio render')
    glare=node('Glare',-747,68,'Reflected light')
    glare.glare_type='FOG_GLOW'
    glare.quality='HIGH'
    glare.size=8
    glare.threshold=.18
    glare.mix=1
    link(render.outputs['Emit'],glare.inputs[0])
    # Additive bloom alone has zero alpha outside the character silhouette.
    # Limit the additive term to the subject and place a separate, translucent
    # layer behind it. Only the antenna ball and its fibers emit in this scene.
    mask=node('Math',-478,168,'Surface glow')
    mask.operation='MULTIPLY'
    mask.inputs[1].default_value=.55
    link(render.outputs['Alpha'],mask.inputs[0])
    surface=node('MixRGB',-173,342,'Bloom on character')
    surface.blend_type='ADD'
    link(mask.outputs[0],surface.inputs[0])
    link(render.outputs['Image'],surface.inputs[1])
    link(glare.outputs[0],surface.inputs[2])
    channel=node('SepRGBA',-735,-302,'Ball emission')
    link(render.outputs['Emit'],channel.inputs[0])
    def softness(radius,x,y,title):
        out=node('Blur',x,y,title)
        out.filter_type='GAUSS'
        out.use_relative=True
        out.factor_x=out.factor_y=radius
        link(channel.outputs[0],out.inputs[0])
        return out
    core=softness(8,-472,-217,'Soft edge')
    haze=softness(18,-472,-529,'Wide falloff')
    opacity=node('Math',-178,-245,'Halo opacity')
    opacity.operation='ADD'
    opacity.use_clamp=True
    link(core.outputs[0],opacity.inputs[0])
    link(haze.outputs[0],opacity.inputs[1])
    gold=node('SetAlpha',96,-196,'Warm yellow')
    gold.mode='APPLY'
    gold.inputs[0].default_value=(1,.595,.035,1)
    link(opacity.outputs[0],gold.inputs[1])
    over=node('AlphaOver',340,310,'Glow behind subject')
    link(gold.outputs[0],over.inputs[1])
    link(surface.outputs[0],over.inputs[2])
    finish=node('Composite',594,310,'Transparent output')
    link(over.outputs[0],finish.inputs[0])
    scene.render.use_compositing=True
