"""Create named, editable cyclic actions, then export the runtime and film files."""
def phrase_curve(curve,keys):
    # Keep the master easy to edit. Horizontal handles at thirds evaluate to
    # exactly the same smoothstep as the 24 fps samples in the exchange files.
    points=curve.keyframe_points
    points.clear()
    points.add(len(keys))
    for i,(f,value) in enumerate(keys):
        key=points[i]
        x=f+1
        key.co=(x,value)
        key.interpolation='BEZIER'
        key.handle_left_type=key.handle_right_type='FREE'
        key.handle_left=(x-((f-keys[i-1][0])/3 if i else 1),value)
        key.handle_right=(x+((keys[i+1][0]-f)/3 if i+1<len(keys) else 1),value)
    curve.update()

if os.environ.get('BUILD'):
    D.mkdir(parents=True,exist_ok=True)
    for o in objects:
        o.select_set(True)
    activate(rig)
    rig.animation_data_create()
    actions={}
    for name,n in clips.items():
        act=bpy.data.actions.new(name)
        act.use_fake_user=True
        actions[name]=act
        rig.animation_data.action=act
        last={}
        for f in range(0,n+1,2 if not MINI and name in ("LookAround","Think","Bow","Present","Point","Wai") else 1):
            pose(name,(f%n)/n)
            for b in bones:
                if b.name in last and b.rotation_quaternion.dot(last[b.name])<0:
                    b.rotation_quaternion.negate()
                last[b.name]=b.rotation_quaternion.copy()
                for prop in ('location','rotation_quaternion','scale'):
                    b.keyframe_insert(data_path=prop,frame=f+1,group=b.name)
            for key,ctrl in face_controls.items():
                ctrl.keyframe_insert(data_path='["'+key+'"]',frame=f+1,group=ctrl.name)
        for fc in list(act.fcurves):
            if name in SOFT_KEYS and fc.data_path.endswith('["SpeakSoft"]'):
                phrase_curve(fc,SOFT_KEYS[name])
                continue
            if all(abs(k.co.y-fc.keyframe_points[0].co.y)<1e-6 for k in fc.keyframe_points):
                # Keep static pose channels keyed at the same two endpoints.
                value=fc.keyframe_points[0].co.y
                fc.keyframe_points.clear()
                fc.keyframe_points.insert(1,value);fc.keyframe_points.insert(n+1,value)
            for key in fc.keyframe_points:
                key.interpolation='LINEAR' if ']["' in fc.data_path else 'BEZIER'
                key.handle_left_type='AUTO_CLAMPED';key.handle_right_type='AUTO_CLAMPED'
        act.use_cyclic=True
        act.asset_mark()
        act.asset_data.description=FORM+'  /  '+name+'   •   '+str(n)+' frames at 24 fps'
    rig.animation_data.action=None
    pose('Rest',0)
    sc.frame_start=1;sc.frame_end=97
    sc.frame_set(1)
    for ob in objects:ob.select_set(True)
    if os.environ.get('BUILD')!='SOURCE':
        for ob in objects:
            ob.modifiers['Polish • Render'].show_render=False
        if not CAST:
            bpy.ops.export_scene.fbx(filepath=str(D/(FORM+'.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},apply_unit_scale=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0.0, use_mesh_modifiers=False, path_mode='AUTO')
        # Accessories keep their native materials. Swap only the plush surfaces
        # that have corresponding lightweight web materials.
        native={ob:ob.active_material for ob in objects}
        web={fabric:flat,snow:ivory,ink:mark}
        for ob,mat in native.items():
            surface=web.get(mat,mat)
            if ob.name=='Antenna • Tip':
                surface=surface.copy()
                surface.name='Signal | '+(CAST or 'Teal')+' antenna tip'
            ob.data.materials[0]=surface
        bpy.ops.export_scene.gltf(filepath=str(D/(FORM+'.glb')),use_selection=True,export_format='GLB',export_yup=True,export_armature_object_remove=True,export_texcoords=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_bake_animation=False,export_anim_slide_to_zero=True,export_morph_animation=False,export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_morph=True,export_morph_normal=True,export_materials='EXPORT',export_rest_position_armature=True,export_copyright="KaoJai.ai")
        finish_glb(D/(FORM+'.glb'))
        for ob,mat in native.items():
            ob.modifiers['Polish • Render'].show_render=True
            ob.data.materials[0]=mat
    if not os.environ.get('PILE'):addpile()
    install_signal()
    start=START_ACTION
    rig.animation_data.action=actions[start]
    sc.frame_end=clips[start]
    sc.frame_set(1)
    if MINI:camera(0,0,3.93,1.6)
    else:camera(0 if FULL else -16,0 if FULL else 5,4.85 if FULL else 3.57,1.91 if FULL else 1.41+HOVER)
    sc.render.resolution_x=sc.render.resolution_y=1440
    sc.cycles.samples=96
    sc.render.filepath='//frames/'+FORM+'-'
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=True
    for ob in stage.objects:ob.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_location=Vector((0,0,1.58 if FULL else 1.36+HOVER))
            sp.region_3d.view_distance=5.45 if FULL else 4.61
            sp.region_3d.view_rotation=R(86,0,-9)
            sp.region_3d.view_perspective='ORTHO'
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='WORLD'
            sp.shading.show_specular_highlight=False
    info=bpy.data.texts.new('START HERE')
    info.write((CAST or "N’KaoJai")+"    /    "+FORM+"\n24 fps. Facing −Y. Z is up. All materials are procedural.\n\nPress Space for the current loop. For another clip select the armature in the Outliner, choose Dope Sheet > Action Editor, then select a named action. Play frames 1 through its duration below. The extra final frame is a duplicate for a seamless loop.\n\n"+'\n'.join('%-20s %d frames'%(k,v) for k,v in clips.items())+"\n\nShow overlays with Shift Alt Z in the 3D view for rig controls. In Pose Mode use Shell for body tilt and Root for travel. Select the Eyes or Smile bone. Edit the keyed custom properties in Bone Properties to drive the shape keys. Ordinary gestures keep circular eyes. For a speaking shot, use Speak or one of the Intro actions. Render with F12. The final two modifiers on the body parts add subdivision and fine pile in renders. Disable the camera icons for quicker previews.\n")
    info.write('\nANTENNA\nKeep the stem and ball fixed to the shell during spring movements. The Antenna scale cancels shell compression. A small deliberate tilt is available for Think and LookAround.\n\nSIGNAL\nSelect Signal in the Outliner. Adjust Glow in Object custom properties or choose a Signal action in the Action Editor. The 96-frame light loop runs independently of body motion. Turn on compositing for glow.\n')
    info.write("\nDIALOGUE\nUse the audio in Voice. IntroThai uses Intro-TH.wav, TaglineThai uses Intro-TH2.wav and HelpThai uses Intro-TH3.wav. For IntroEnglish use Intro-EN.wav. Align the first audio sample to frame 1. The face curves are part of the action. The regular masters have no soundtrack.\n")
    if CAST=='KaoPan':
        info.write("\nThe Rotor bone spins the propeller. Smile drives the mouth and tongue together.\n")
    else:
        info.write("\nOn the Smile bone, edit SpeakSoft from 0 to 1. It lifts the center of the smile while the corners stay in place. Space the peaks about two thirds of a second apart and let the curve settle at a pause.\n")
    bpy.ops.wm.save_as_mainfile(filepath=str(D/(FORM+'.blend')),compress=True)
    if not CAST:
        (D/'actions.json').write_text(json.dumps({'form':FORM,'fps':24,'loopFrames':clips,'controls':list(centers),'expressions':{o.name:list(o.data.shape_keys.key_blocks.keys())[1:] for o in objects if o.data.shape_keys}},indent=2))
