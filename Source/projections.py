"""Editable silhouette references, projected from pre-union parts."""
import argparse,io,zipfile
from pathlib import Path
import numpy as np
from typography import TITLE,title_face
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

def heading(label):
    # Outlines preserve Outfit in SVG tools with no local font installation.
    font=TTFont(title_face())
    scale=35/font['head'].unitsPerEm
    glyphs=font.getGlyphSet()
    cmap=font.getBestCmap()
    pen=SVGPathPen(glyphs)
    x=55.
    for ch in label:
        glyph=glyphs[cmap[ord(ch)]]
        glyph.draw(TransformPen(pen,(scale,0,0,-scale,x,71)))
        x+=glyph.width*scale
    return pen.getCommands()

import trimesh,manifold3d as m
base=Path(__file__).resolve().parents[1]
def body(data):
    piece=trimesh.load_mesh(io.BytesIO(data),file_type='stl')
    return m.Manifold(m.Mesh64(np.asarray(piece.vertices,dtype='float64',order='C').copy(),np.asarray(piece.faces,dtype='uint64',order='C').copy()))
def draw(form):
    archive=base/('Mini' if form=='Mini' else 'Full')/'Print/source/parts.zip'
    with zipfile.ZipFile(archive) as package:
        parts={Path(x).stem:body(package.read(x)) for x in package.namelist() if '/'+form+'/' in x}
    sheet={'Basic':'01','Full':'02','Mini':'03'}[form]
    centers=[267,630,979,1340]
    if form in ('Full','Mini'):
        # Same nominal shell and antenna, different standoffs under the head.
        z=1.307 if form=='Mini' else 1.73
        k,y0,tall,deep=(404/(z+1.606) if form=='Mini' else 121),584,85,59
        levels=[0,z-.85,z,z+.85,z+1.606]
        if form=='Full':centers=[285,598,920,1318]
    else:
        k,y0,tall,deep=161,612,85,43
        levels=[.16,.31,1.16,2.01,2.546]
    title=TITLE
    start=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="820" viewBox="0 0 1600 820">
<title>{title} / {form} / orthographic construction</title>
<defs><pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" stroke="#e0eeed" stroke-width="1" fill="none"/></pattern></defs>
<rect width="100%" height="100%" fill="#fbfdfc"/>
<g font-family="Open Sans, sans-serif" fill="#123c40">
<path aria-label="{title} / {form}" d="{heading(title+'   /   '+form)}"/>
<text x="1545" y="67" text-anchor="end" font-weight="600" font-size="18" letter-spacing="3" fill="#06796e">MODEL SHEET     •     {sheet}</text>
<rect x="48" y="112" width="1504" height="540" fill="url(#grid)"/>
'''
    for z in levels:
        start+=f'<path d="M48 {y0-z*k:.2f}h1504" opacity=".53" stroke="#70a7a7" stroke-dasharray="8 6"/>'
    for idx,(ang,label) in enumerate([(0,'Front'),(90,'Character left'),(180,'Back'),(-90,'Character right')]):
        cx=centers[idx]
        start+=f'<g id="{label.replace(" ","_")}" transform="translate({cx} {y0})"><path d="M0 -{y0-112}V{652-y0}" stroke="#70a7a7" stroke-dasharray="8 6" opacity=".53"/>'
        order=['Leg.R','Leg.L','Arm.R','Arm.L','Antenna-Stem','Antenna-Tip','Shell','Face','Eye.L','Eye.R','Smile']
        if idx==2:order=order[:7]
        elif idx in (1,3):
            tag='L' if idx==1 else 'R'
            other='R' if tag=='L' else 'L'
            order=['Leg.'+other,'Arm.'+other,'Leg.'+tag,'Antenna-Stem','Antenna-Tip','Shell','Face','Eye.'+tag,'Smile','Arm.'+tag]
        if form!='Basic':
            sides=['L','R'] if idx in (0,2) else [tag]
            for side in sides:
                order.insert(order.index('Leg.'+side),'Socket.Leg.'+side)
                order.insert(order.index('Arm.'+side),'Socket.Arm.'+side)
        for part in order:
            if part not in parts:continue
            piece=parts[part]
            if part=='Shell' and idx==2:
                # A flat projection of the entire solid draws the front tail
                # over the nearer right shank. Trace the rear cushion here.
                if form=='Basic':
                    # In Basic the front point peeks below the rear panel.
                    front=piece.rotate((0,0,-ang)).rotate((-90,0,0)).project().simplify(.0006)
                    for loop in front.to_polygons():
                        points=' '.join(f'{x*k:.2f},{-z*k:.2f}' for x,z in loop)
                        start+=f'<polygon points="{points}" fill="#0AA7A3"/>'
                piece=piece.trim_by_plane((0,1,0),.05)
            c=piece.rotate((0,0,-ang)).rotate((-90,0,0)).project().simplify(.0006)
            loops=c.to_polygons()
            paths=[]
            for loop in loops:
                if len(loop)<3:continue
                paths.append('M'+'L'.join(f'{x*k:.2f} {-z*k:.2f}' for x,z in loop)+'Z')
            color='#ffffff' if part=='Face' else '#0AA7A3' if part.startswith('Socket.') else '#11BAA6'
            stroke='none' if part.startswith(('Eye','Smile')) else '#a1c3be' if part=='Face' else '#078b82'
            start+=f'<path id="v{idx}_{part}" fill="{color}" stroke="{stroke}" stroke-width="1.2" d="{" ".join(paths)}"/>\n'
        start+='</g>'
        start+=f'<text x="{cx}" y="701" font-size="21" text-anchor="middle" font-weight="600">{label}</text>'
    start+=f'<path d="M48 737H1552" stroke="#9fc9c6"/><text x="50" y="785" font-size="18">Shell    /    100 wide × {tall} high × {deep} deep     •     Dimensions exclude antenna and speech tail.</text><text x="1550" y="785" text-anchor="end" font-size="18">#11BAA6   +   White</text></g></svg>'
    assert 'v0_Shell' in start
    (base/form/'Model-sheet.svg').write_text(start,encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--form',choices=['Basic','Mini','Full'])
    args=parser.parse_args()
    forms=['Basic','Full']
    if (base/'Mini/Print/source/parts.zip').is_file():
        forms.append('Mini')
    for form in ([args.form] if args.form else forms):draw(form)
