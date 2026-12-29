"""Instantiate Manrope for the reel. Run npm ci in Studio/source first."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import sys
base=Path(__file__).resolve().parents[1]
font=TTFont(base/'Studio/source/node_modules/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2')
dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True,parents=True)
for weight in [550,720,800]:
    instance=instantiateVariableFont(font,{'wght':weight})
    instance.flavor=None
    for item in instance['name'].names:
        if item.nameID in (1,4,6,16):
            item.string=('Manrope-'+str(weight)).encode(item.getEncoding())
    instance.save(dest/(str(weight)+'.ttf'))
