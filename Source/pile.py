"""Short render-only fibres. The underlying mesh remains exportable and editable."""
def fleece():
    g=bpy.data.node_groups.new('N • Short pile','GeometryNodeTree')
    def node(ty,x,y):
        n=g.nodes.new(ty);n.location=(x,y);return n
    link=g.links.new
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    density=g.interface.new_socket(name='Fibres per unit²',in_out='INPUT',socket_type='NodeSocketFloat')
    density.default_value=6200;density.min_value=0; density.max_value=120000
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    start=node('NodeGroupInput',-950,250)
    end=node('NodeGroupOutput',950,250)
    scatter=node('GeometryNodeDistributePointsOnFaces',-650,175)
    link(start.outputs[0],scatter.inputs['Mesh'])
    link(start.outputs[1],scatter.inputs['Density'])
    strand=node('GeometryNodeCurvePrimitiveLine',-865,-130)
    strand.inputs[0].default_value=(0,0,-.002)
    strand.inputs[1].default_value=(0,0,.0098)
    radius=node('GeometryNodeSetCurveRadius',-410,-90)
    link(strand.outputs[0],radius.inputs[0])
    t=node('GeometryNodeSplineParameter',-862,-430)
    taper=node('ShaderNodeMapRange',-653,-390)
    taper.inputs[3].default_value=.00112
    taper.inputs[4].default_value=.00012
    link(t.outputs[0],taper.inputs[0])
    link(taper.outputs[0],radius.inputs['Radius'])
    inst=node('GeometryNodeInstanceOnPoints',-159,170)
    link(scatter.outputs[0],inst.inputs[0]);link(scatter.outputs[2],inst.inputs['Rotation'])
    profile=node('GeometryNodeCurvePrimitiveCircle',-433,-768)
    profile.inputs['Resolution'].default_value=3
    profile.inputs['Radius'].default_value=1
    fiber=node('GeometryNodeCurveToMesh',-166,-700)
    link(radius.outputs[0],fiber.inputs['Curve'])
    link(profile.outputs[0],fiber.inputs['Profile Curve'])
    link(fiber.outputs[0],inst.inputs['Instance'])
    rng=node('FunctionNodeRandomValue',-405,-359);rng.data_type='FLOAT_VECTOR'
    rng.inputs[0].default_value=(.82,.82,.68);rng.inputs[1].default_value=(1.08,1.08,1.5)
    link(rng.outputs[0],inst.inputs['Scale'])
    spin=node('FunctionNodeRandomValue',-136,-254);spin.data_type='FLOAT_VECTOR'
    spin.inputs[0].default_value=(-.76,-.78,-1);spin.inputs[1].default_value=(.83,.88,1)
    spin.inputs['Seed'].default_value=32
    tilt=node('GeometryNodeRotateInstances',47,146)
    link(inst.outputs[0],tilt.inputs[0]);link(spin.outputs[0],tilt.inputs['Rotation'])
    real=node('GeometryNodeRealizeInstances',258,145)
    link(tilt.outputs[0],real.inputs[0])
    nap=material('09 • Teal | Fine nap',teal if CAST else lin('22c9c4'),.84,.1,0,.14)
    setmat=node('GeometryNodeSetMaterial',445,146)
    setmat.inputs['Material'].default_value=nap
    link(real.outputs[0],setmat.inputs[0])
    join=node('GeometryNodeJoinGeometry',733,235)
    link(start.outputs[0],join.inputs[0]);link(setmat.outputs[0],join.inputs[0])
    link(join.outputs[0],end.inputs[0])
    return g
pile=fleece()
pile.use_fake_user=True
def addpile():
    for ob in objects:
        if ob.active_material==fabric:
            m=ob.modifiers.new('Plush • Fibres','NODES');m.node_group=pile
            m.show_viewport=False;m.show_render=True;m.show_expanded=False
if os.environ.get('PILE'):addpile()
