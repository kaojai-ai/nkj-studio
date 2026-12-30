"""Check facial controls against the masters and recorded performance cues.

Run from a fresh Blender 4.3 background process. The FBX and glTF importers
store one extra action per morph mesh, with different time origins.
"""
from pathlib import Path
from runpy import run_path
import json
import re

import os
import bpy
import numpy as np

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
DIALOGUE = run_path(str(SOURCE / 'shots.py'))['DIALOGUE']
SPEECH = {'SpeakSoft'}
SPECIAL = {
    'Sorry': {'Sorry.L', 'Sorry.R', 'Concern', 'TearDrop'},
    'Euphoria': {'Joy.L', 'Joy.R', 'Grin'},
    'Frightened': {'Wide.L', 'Wide.R', 'Gasp'},
    'Angry': {'Angry.L', 'Angry.R', 'Firm'},
}


def curves_for(actions, native, frames):
    """Return a column per keyed target. Sample from each action's first key."""
    pattern = (r'pose\.bones\["(?:Eyes|Smile)"\]\["(.+)"\]' if native
               else r'key_blocks\["(.+)"\]\.value')
    samples = {}
    for action in actions:
        first = action.frame_range[0]
        for curve in action.fcurves:
            match = re.fullmatch(pattern, curve.data_path)
            if not match:
                continue
            key = match.group(1)
            assert key not in samples, (key, action.name)
            samples[key] = np.array([curve.evaluate(first+i) for i in range(frames+1)])
    return samples


def check(form):
    folder = ROOT / form
    index = json.loads((folder / 'actions.json').read_text())
    keys = {k for names in index['expressions'].values() for k in names}
    assert len(keys) == 17
    bpy.ops.wm.open_mainfile(filepath=str(folder / (form + '.blend')))
    reference = {}
    for name, frames in index['loopFrames'].items():
        values = curves_for([bpy.data.actions[name]], True, frames)
        assert values.keys() == keys, name
        assert all(abs(v[0])+abs(v[-1]) < 1e-5 for v in values.values())
        expected = SPEECH if name in DIALOGUE or name in ('Speak','Explain') else SPECIAL.get(name, set())
        assert {k for k, v in values.items() if np.abs(v).max() > 1e-5} == expected, name
        if expected == SPEECH:
            w=values['SpeakSoft']
            peaks=np.flatnonzero((w[1:-1]>w[:-2]) & (w[1:-1]>w[2:]))+1
            assert len(peaks)>=2 and np.all(np.diff(peaks)>=12), (name,peaks)
            assert w.min()>=-1e-6 and .65<w.max()<=1 and np.abs(np.diff(w)).max()<.18
            curve=next(c for c in bpy.data.actions[name].fcurves if c.data_path.endswith('["SpeakSoft"]'))
            assert len(curve.keyframe_points)<frames//3
        if name in DIALOGUE:
            cues = json.loads((ROOT / 'Voice' / ('Intro-' + DIALOGUE[name] + '.json')).read_text())
            assert (frames, name) == (cues['frames'], cues['action'])
            assert np.allclose(np.column_stack([values[k] for k in cues['controls']]),
                               cues['weights'], atol=1e-5)
        reference[name] = values
    for suffix in ('.fbx', '.glb', '-Lite.glb'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        fbx = suffix == '.fbx'
        load = bpy.ops.import_scene.fbx if fbx else bpy.ops.import_scene.gltf
        load(filepath=str(folder / (form + suffix)))
        worst = 0
        for name, frames in index['loopFrames'].items():
            actions = [a for a in bpy.data.actions if
                       (a.name.endswith('|'+name) if fbx else a.name.startswith(name+'_'))]
            result = curves_for(actions, False, frames)
            assert result.keys() == keys, (form, suffix, name, keys - result.keys())
            for k, samples in result.items():
                delta = np.max(np.abs(samples-reference[name][k]))
                assert delta < .0003, (form, suffix, name, k, delta)
                worst = max(worst, delta)
        print('PASS', form + suffix, len(reference), 'actions, max face weight delta', worst, flush=True)


if __name__ == '__main__':
    for form in os.getenv('FORMS', 'Basic Mini Full').split():
        check(form)
