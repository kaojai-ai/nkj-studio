"""Read the native files and check every 24 fps sample of each light cycle."""
import os
import bpy
from pathlib import Path
from runpy import run_path

source = Path(__file__).resolve().parent
level = run_path(str(source / 'beacon.py'))['light_level']
for form in os.getenv('FORMS', 'Basic Mini Full').split():
    bpy.ops.wm.open_mainfile(filepath=str(source.parent / form / (form+'.blend')))
    scene = bpy.context.scene
    signal = scene.objects['Signal']
    ball = scene.objects['Antenna • Tip']
    material = ball.active_material
    assert all(obj == ball or obj.active_material != material for obj in scene.objects if obj.type=='MESH')
    assert ball.modifiers['Plush • Fibres'].node_group.nodes['Set Material'].inputs['Material'].default_value == material
    shader = material.node_tree.nodes['Principled BSDF']
    assert not signal.animation_data.action and signal['Glow'] == 0
    assert scene.render.use_compositing and any(n.type=='GLARE' for n in scene.node_tree.nodes)
    for state in ('Off','Detected','Thinking','Processing','Complete','Attention','Steady'):
        signal.animation_data.action = bpy.data.actions['Signal - '+state]
        for i in range(97):
            scene.frame_set(i + 1)
            value = level(state, i/24)
            assert abs(signal['Glow']-value)<.0001, (form,state,i)
            assert abs(shader.inputs['Emission Strength'].default_value-value*.69)<.0001, (form,state,i)
            assert abs(material.node_tree.nodes['Teal to yellow'].inputs[0].default_value-min(1,8.0*value))<.0001
        print('PASS',form,state,flush=True)
