"""Create a portable Thai speaking scene from a Blender master.

Run from the package root with Blender 4.3.2, once per form.
    blender -b Full/Full.blend --python-exit-code 1 -P Source/dialogue_scene.py
    blender -b Basic/Basic.blend --python-exit-code 1 -P Source/dialogue_scene.py
    blender -b Mini/Mini.blend --python-exit-code 1 -P Source/dialogue_scene.py
"""
import json
from math import cos, radians, sin
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Vector

shots = run_path(str(Path(__file__).with_name("shots.py")))
takes = [(action, "Intro-" + code) for action, code in shots["DIALOGUE"].items()
         if code.startswith("TH")]


def edit(scene, rig, voice):
    """Keep one NLA strip and one unmodified packed WAV per spoken take."""
    data = rig.animation_data
    assert not data.nla_tracks
    data.action = None
    data.use_nla = True
    track = data.nla_tracks.new()
    track.name = "Thai dialogue"
    editor = scene.sequence_editor_create()
    assert not editor.sequences
    editor.channels[1].name = "Thai voice"
    scene.frame_start = 1
    scene.sync_mode = 'AUDIO_SYNC'
    scene.use_audio = True
    scene.use_audio_scrub = True
    start = 1
    cues = []
    for index, (action, stem) in enumerate(takes, 1):
        wav = voice / (stem + ".wav")
        timing = json.loads(wav.with_suffix(".json").read_text())
        assert timing["action"] == action and timing["fps"] == scene.render.fps == 24
        end = start + timing["frames"]
        label = f"{index:02d}  {action}"
        scene.timeline_markers.new(label, frame=start)
        # Each closing pose coincides with the first key of the next strip.
        strip = track.strips.new(label, start, bpy.data.actions[action])
        strip.name = label
        strip.extrapolation = 'NOTHING'
        strip.use_auto_blend = False
        strip.select = False
        sound = editor.sequences.new_sound(label, str(wav), 1, start)
        sound.select = False
        sound.show_waveform = True
        assert strip.frame_start == sound.frame_final_start == start
        assert strip.frame_end == sound.frame_final_end == end
        sound.sound.pack()
        assert sound.sound.packed_file.data == wav.read_bytes()
        sound.sound.filepath = "//../../Voice/" + wav.name
        text = " ".join(line["text"] for line in timing["sentences"])
        cues.append(f"{start:03d}–{end-1:03d}     {action}     {text}")
        start = end
    scene.frame_end = start - 1
    scene.frame_set(1)
    return cues


def setup_shot(scene, form):
    """A single steady camera covers all three gestures and their seated soles."""
    size, height, x = shots["CAMERA"][form][takes[0][0]]
    # Leave equal room on either side for both of the extended hands.
    if form == "Full":
        size, x = 4.58, .034
    camera = scene.camera
    target = Vector((x, 0, height))
    tilt = radians(3)
    camera.location = target + Vector((0, -cos(tilt), sin(tilt))) * 10
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale = size
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'

    # A render-only shadow catcher grounds the character against a warm backdrop.
    mesh = bpy.data.meshes.new("Studio floor")
    mesh.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)], [], [(0,1,2,3)])
    catcher = bpy.data.objects.new(mesh.name, mesh)
    camera.users_collection[0].objects.link(catcher)
    catcher.is_shadow_catcher = True
    catcher.hide_set(True)
    tree = scene.node_tree
    composite = next(node for node in tree.nodes if node.type=='COMPOSITE')
    subject = composite.inputs[0].links[0].from_socket
    background = tree.nodes.new("CompositorNodeAlphaOver")
    background.label = "Studio backdrop"
    background.location = composite.location.copy()
    background.inputs[1].default_value = (.738,.79,.767,1)
    composite.location.x += 230
    composite.label = "Movie"
    tree.links.new(subject, background.inputs[2])
    tree.links.new(background.outputs[0], composite.inputs[0])

    render = scene.render
    render.resolution_x = render.resolution_y = 1080
    render.resolution_percentage = 100
    render.image_settings.file_format = 'FFMPEG'
    render.image_settings.color_mode = 'RGB'
    render.ffmpeg.format = 'MPEG4'
    render.ffmpeg.codec = 'H264'
    render.ffmpeg.constant_rate_factor = 'HIGH'
    render.ffmpeg.audio_codec = 'AAC'
    render.ffmpeg.audio_channels = 'MONO'
    render.ffmpeg.audio_mixrate = 48000
    render.ffmpeg.audio_bitrate = 160
    render.filepath = f"//renders/{form}-TH-"
    render.use_persistent_data = True


def build():
    master = Path(bpy.data.filepath)
    form = master.stem
    assert form in shots["CAMERA"], "Open Basic.blend, Mini.blend or Full.blend first"
    scene = bpy.context.scene
    rig = next(obj for obj in scene.objects if obj.type == 'ARMATURE')
    cues = edit(scene, rig, master.parents[1] / "Voice")
    setup_shot(scene, form)
    text = bpy.data.texts["START HERE"]
    text.clear()
    text.write(f"""N'KaoJai   /   {form}   /   Thai dialogue

Press Space to play. The three recordings are packed inside this file.
Frames 1–{scene.frame_end} at 24 fps

{chr(10).join(cues)}

Edit the three body and face actions on the rig's Thai dialogue track
in the NLA Editor. Each strip is paired with one sound strip in the
Video Sequencer. Keep the matching strips aligned when moving a take.

Render Animation writes an H.264 MP4 with AAC sound to the renders
folder next to this file. For transparent PNGs, bypass Studio backdrop
in Compositing and select PNG with RGBA in Output Properties.

For an unrelated shot, start from the original {form}.blend.
""")
    text.cursor_set(0)
    destination = master.parent / "Movies" / "Thai.blend"
    destination.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    result = bpy.ops.wm.save_as_mainfile(filepath=str(destination), copy=True,
                                         relative_remap=False, compress=True)
    assert result == {'FINISHED'}
    print("Saved", destination, scene.frame_end, "frames")


if __name__ == "__main__":
    build()
