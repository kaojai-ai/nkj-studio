"""Composite and encode the motion library. Input is render.py's RAW directory."""
from typography import outfit, TITLE
import sys,os,subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from finish import filterpic
from signal_shots import SHOTS_CAMERA
from shots import CAMERA
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RAW=Path(sys.argv[1])
POST=RAW/'post'
POST.mkdir(exist_ok=True)
def gradient(w,h):
    y,x=np.ogrid[:h,:w]
    r=np.clip(((x-w*.5)/w)**2*1.33+((y-h*.39)/h)**2,0,1)
    rgb=np.stack((254-33*r,254-14*r,250-12*r),axis=-1)
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8')).convert('RGBA')
def contact(pix,form,job):
    h=pix.height
    a=np.asarray(pix.getchannel('A'),dtype='float32')/255.
    bottom=np.max(np.nonzero(a>.5)[0])
    if form!='Basic':
        shots={'Spin':(4.10,1.67),'Bounce':(4.17,1.82),'Wave':(4.17,1.71),'Dance':(4.77,1.71),'Signals':SHOTS_CAMERA['Full'][:2],**{k:v[:2] for k,v in CAMERA['Full'].items()}}
        if form=='Mini':
            shots={'Spin':(3.62,1.48),'Bounce':(3.88,1.65),'Wave':(3.88,1.53),'Dance':(4.19,1.53),'Signals':SHOTS_CAMERA[form][:2],**{k:v[:2] for k,v in CAMERA[form].items()}}
        scale,center=shots[job]
        ground=round((.5+(center+.019)/scale)*h)
        r=np.arange(h)[:,None]
        col=np.max(a*np.exp(np.minimum((r-ground)/23,0)),axis=0)
        haze=np.max(a*np.exp(np.minimum((r-ground)/118,0)),axis=0)
        mask=np.zeros((h,h),dtype=float)
        for c,blur,spread,opacity in [(haze,38,19,.118),(col,14,10,.215),(col,6,5,.14)]:
            line=Image.fromarray((c[None,:]*255).astype('uint8')).filter(ImageFilter.GaussianBlur(blur))
            line=np.asarray(line,dtype='float32')[0]/255.
            mask+=line[None,:]*np.exp(-((r-ground)/spread)**2)*opacity
    else:
        ground=int(.944*h)
        gap=max(0,ground-bottom)
        r,x=np.ogrid[:h,:h]
        mask=np.exp(-((x-h*.5)/(125+gap*.25))**2-((r-ground)/(12+gap*.047))**2)*.24*np.exp(-gap/150)
    alpha=np.clip(mask*255,0,255).astype('uint8')
    shadow=Image.new('RGBA',pix.size,(12,65,62));shadow.putalpha(Image.fromarray(alpha))
    shadow.alpha_composite(pix)
    return shadow
def encoder(path,w,h):
    return subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
def deliver(video,im):
    video.stdin.write(im.convert('RGB').tobytes())
def close(video):
    video.stdin.close()
    if video.wait():raise RuntimeError('FFmpeg failed')
def get(form,clip,i):
    if form=='Basic' and clip=='Dance':i%=48
    p=POST/form/clip/('%04d.png'%i)
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        filterpic(RAW/form/clip/p.name,p,.007)
    return contact(Image.open(p).convert('RGBA'),form,clip)
def individual(form,clip,n):
    dest=ROOT/form/'Movies';dest.mkdir(exist_ok=True)
    path=dest/((clip if clip!='Spin' else 'Turntable')+'.mp4')
    bg=gradient(768,768)
    video=encoder(path,768,768)
    for i in range(n):
        img=bg.copy()
        img.alpha_composite(get(form,clip,i))
        deliver(video,img)
        if i%24==0:print(form,clip,i,flush=True)
    close(video)
def demo():
    bg=gradient(1600,900)
    video=encoder(ROOT/'Showreel.mp4',1600,900)
    fonts=Path(os.environ.get('DEMO_FONTS',RAW.parent))
    large=outfit(53,700)
    sm=ImageFont.truetype(str(fonts/'720.ttf'),24)
    label=ImageFont.truetype(str(fonts/'550.ttf'),22)
    positions=[('Basic',300,490),('Mini',800,538),('Full',1300,566)]
    for seg,ct in enumerate([64,96,96]):
        layout=bg.copy()
        d=ImageDraw.Draw(layout)
        d.text((76,55),TITLE,font=large,fill='#087c73',anchor='lm')
        d.text((1520,65),['01    /    Greeting','02    /    Turnaround','03    /    Dance'][seg],font=sm,fill='#087c73',anchor='rm')
        d.line((80,111,1520,111),width=2,fill='#d3e5df')
        for word,xc,_ in positions:
            d.text((xc,840),word,font=label,fill='#214e4a',anchor='mm')
        for i in range(ct):
            frame=layout.copy()
            for form,cx,size in positions:
                clip=(('Bounce' if form=='Basic' else 'Wave'),'Spin','Dance')[seg]
                pic=get(form,clip,i%32 if clip=='Bounce' else i)
                pic=pic.resize((size,size),Image.Resampling.LANCZOS)
                frame.alpha_composite(pic,(cx-size//2,469-size//2))
            deliver(video,frame)
        print('Chapter',seg+1,flush=True)
    close(video)
if __name__=='__main__':
    if len(sys.argv)==2 or sys.argv[2]=='clips':
        for form in os.getenv('FORMS','Basic Mini Full').split():
            for clip,count in [('Spin',96),('Dance',96),('Bounce',32)]+([('Wave',64)] if form!='Basic' else []):
                individual(form,clip,count)
    if len(sys.argv)==2 or sys.argv[2]=='demo':demo()
