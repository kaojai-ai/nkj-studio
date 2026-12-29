"""Blender 4.3.2. Read the Full master and extract the shared material library."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Full'/'Full.blend'))
payload=set()
for m in bpy.data.materials:
    if m.name[:2].isdigit():
        m.asset_mark();m.asset_data.description="N’KaoJai • "+m.name[5:]
        payload.add(m)
for g in bpy.data.node_groups:
    if 'Short pile' in g.name:
        g.asset_mark()
        payload.add(g)
print(sorted(x.name for x in payload))
assert len(payload)==10
file=root/'Materials'/'Looks.blend'
file.parent.mkdir(exist_ok=True)
bpy.data.libraries.write(str(file),payload,fake_user=True,compress=True)
with bpy.data.libraries.load(str(file)) as (contents,_):
    assert len(contents.materials)==9
    assert len(contents.node_groups)==1
