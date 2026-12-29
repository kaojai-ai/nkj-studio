"""Check the Thai films after copying each scene away from its audio files."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import json
import os
import shutil
import wave

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

source = Path(__file__).resolve().parent
takes = run_path(str(source / "dialogue_scene.py"))["takes"]


def check(form, folder):
    isolated = folder / "standalone" / form / "shot.blend"
    isolated.parent.mkdir(parents=True)
    shutil.copyfile(source.parent / form / "Movies" / "Thai.blend", isolated)
    bpy.ops.wm.open_mainfile(filepath=str(isolated))
    scene = bpy.context.scene
    rig = next(item for item in scene.objects if item.type == 'ARMATURE')
    track, = rig.animation_data.nla_tracks
    audio = sorted(scene.sequence_editor.sequences, key=lambda seq: seq.frame_final_start)
    assert len(track.strips) == len(audio) == len(scene.timeline_markers) == len(takes)
    assert scene.render.fps == 24 and scene.render.fps_base == 1
    assert scene.use_audio and scene.render.ffmpeg.audio_codec == 'AAC'
    assert scene.render.image_settings.file_format == 'FFMPEG'
    assert not bpy.data.libraries
    shapes = {key.name:key for mesh in scene.objects if mesh.type=='MESH' and mesh.data.shape_keys
              for key in mesh.data.shape_keys.key_blocks[1:]}
    characters = [obj for obj in scene.objects if obj.type=='MESH' and obj.find_armature()]
    start = 1
    expected = bytearray()
    margin = 1
    max_pose_error = 0
    for (action, name), animation, sound in zip(takes, track.strips, audio):
        assert animation.action.name == action
        assert not Path(bpy.path.abspath(sound.sound.filepath)).exists()
        wav = source.parent / "Voice" / (name + ".wav")
        assert sound.sound.packed_file.data == wav.read_bytes()
        timing = json.loads(wav.with_suffix(".json").read_text())
        n = timing["frames"]
        assert sound.frame_final_start == animation.frame_start == start
        assert sound.frame_final_end == animation.frame_end == start + n
        assert scene.timeline_markers.get(animation.name).frame == start
        with wave.open(str(wav), "rb") as handle:
            assert (handle.getnchannels(), handle.getsampwidth(), handle.getframerate(),
                    handle.getnframes()) == (1, 2, 48000, n * 2000)
            expected.extend(handle.readframes(n * 2000))
        for frame in range(n):
            scene.frame_set(start + frame)
            # Compare the NLA result against the original action and recording cues.
            for curve in animation.action.fcurves:
                value = rig.path_resolve(curve.data_path)
                if not isinstance(value, float):
                    value = value[curve.array_index]
                max_pose_error = max(max_pose_error, abs(curve.evaluate(frame + 1)-value))
            plans = dict(zip(timing["controls"], timing["weights"][frame]))
            for key, shape in shapes.items():
                assert abs(shape.value-plans.get(key,0)) < .00001, (form, action, frame, key)
            graph = bpy.context.evaluated_depsgraph_get()
            for item in characters:
                mesh = item.evaluated_get(graph)
                for point in mesh.bound_box:
                    x,y,z = world_to_camera_view(scene, scene.camera, mesh.matrix_world @ Vector(point))
                    assert z > 0
                    margin = min(margin, x, y, 1-x, 1-y)
        start += n
    assert scene.frame_start == 1 and scene.frame_end == start-1
    assert margin > .05 and max_pose_error < .00001, (form, margin, max_pose_error)
    # Compare exactly the 218 rendered frames. Blender can flush an extra
    # final buffer when exporting a separate WAV mixdown.
    output = folder / (form + ".wav")
    bpy.ops.sound.mixdown(filepath=str(output), check_existing=False, container='WAV',
                          codec='PCM', channels='MONO', format='S16', mixrate=48000,
                          accuracy=200)
    with wave.open(str(output), "rb") as handle:
        assert handle.readframes(len(expected)//2) == expected
        assert 0 <= handle.getnframes()-len(expected)//2 <= 200
    print(f"{form} passed • {start-1} frames • {len(expected)//2} samples • "
          f"max pose error {max_pose_error:.8f} • minimum framing margin {margin:.1%}")


if __name__ == "__main__":
    with TemporaryDirectory() as scratch:
        for form in os.getenv("FORMS", "Basic Mini Full").split():
            check(form, Path(scratch))
