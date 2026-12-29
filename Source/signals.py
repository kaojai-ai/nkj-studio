"""Composite the animated tip using a tracked halo and the native Cycles pass."""
import json, math, os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from typography import outfit, TITLE
from movies import RAW, ROOT, gradient, get, encoder, deliver, close
from beacon import light_level
from signal_shots import SHOTS, FRAME_COUNT

forms = [name for name in SHOTS if (RAW/name/'Signals/tracking.json').is_file()]
assert len(forms)>=2
centers=(300,800,1300) if len(forms)==3 else (440,1160)
sizes=(486,546,578) if len(forms)==3 else (552,648)
tracking = {f:json.loads((RAW/f/'Signals'/'tracking.json').read_text()) for f in forms}
fonts = Path(os.environ.get('DEMO_FONTS', RAW.parent))
large = outfit(53,700)
heading = ImageFont.truetype(str(fonts/'720.ttf'),24)
label = ImageFont.truetype(str(fonts/'800.ttf'),32)
sub = ImageFont.truetype(str(fonts/'550.ttf'),21)
base = gradient(1600,900)
square = gradient(768,768)

def cutout(form,i):
    p = get(form,'Signals',i)
    x,y,v,r = tracking[form][i]
    if v < .0001:
        return p
    # The location and scale are real camera projections of the tip bone.
    h = p.height
    yy,xx = np.ogrid[:h,:h]
    dist = np.hypot(yy/h-y,xx/h-x)/r
    falloff = np.exp(-np.maximum(0,dist-.85)**2*1.23)*.53
    halo = Image.new('RGBA',p.size,(255,196,35))
    halo.putalpha(Image.fromarray(np.uint8(falloff*v*255)))
    halo.alpha_composite(p)
    return halo

def layout(scene):
    page = base.copy()
    d = ImageDraw.Draw(page)
    d.text((76,55),TITLE,font=large,fill='#087c73',anchor='lm')
    d.text((1520,65),'Antenna light     /     0%d'%(scene+1),font=heading,fill='#087c73',anchor='rm')
    d.line((80,111,1520,111),width=2,fill='#d3e5df')
    for form,x in zip(forms,centers):
        mode,move = SHOTS[form][scene]
        d.text((x,754),mode,font=label,fill='#103739',anchor='mm')
        d.text((x,795),form+'   /   '+move,font=sub,fill='#476465',anchor='mm')
        points = [(x-204+j,866-35*light_level(mode,j/102)) for j in range(409)]
        d.line((x-204,866,x+204,866),width=2,fill='#d0dbd7')
        d.line(points,width=4,fill='#db9a19',joint='curve')
    return page

def make(sample=False):
    if not sample:
        reels = {f:encoder(ROOT/f/'Movies'/'Signals.mp4',768,768) for f in forms}
        movie = encoder(ROOT/'Guide'/'Signals.mp4',1600,900)
    for scene in range(len(SHOTS['Full'])):
        bg = layout(scene)
        for i in ([9,48] if sample else range(FRAME_COUNT)):
            frame = bg.copy()
            for form,x,size in zip(forms,centers,sizes):
                k = i+scene*FRAME_COUNT
                index = SHOTS[form][scene][0]
                v = light_level(index,i/24)
                assert abs(tracking[form][k][2]-v) < .0001
                p = cutout(form,k)
                if not sample:
                    one = square.copy()
                    one.alpha_composite(p)
                    deliver(reels[form],one)
                frame.alpha_composite(p.resize((size,size),Image.Resampling.LANCZOS),(x-size//2,430-size//2))
                meter = ImageDraw.Draw(frame)
                px = x-204+408*i/FRAME_COUNT
                py = 866-v*35
                meter.ellipse((px-8,py-8,px+8,py+8),fill='#087c73',outline='#ffffff',width=2)
            if sample:
                frame.save(RAW/('chapter-%d-%d.png'%(scene,i)))
            else:
                deliver(movie,frame)
                if i%24==0:print('Signals',k,flush=True)
    if not sample:
        for file in list(reels.values())+[movie]:
            close(file)

if __name__ == '__main__':
    make('--preview' in sys.argv)
