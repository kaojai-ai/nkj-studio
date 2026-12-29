"""Encode lip-synced takes and the bilingual project’s Thai presentation cut."""
from pathlib import Path
import json, subprocess, sys, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from movies import ROOT, RAW, gradient, get, encoder, deliver, close
from shots import DIALOGUE, REACTIONS
from typography import TITLE, outfit

VOICE = ROOT / 'Voice'
THAI = [('Full','IntroThai'), ('Basic','TaglineThai'), ('Full','HelpThai')]

def track(action):
    return VOICE / ('Intro-' + DIALOGUE[action] + '.wav')

def cues(action):
    data=json.loads(track(action).with_suffix('.json').read_text())
    assert data['fps']==24 and data['action']==action
    with wave.open(str(track(action)),'rb') as w:
        assert w.getnframes()==data['frames']*2000 and w.getframerate()==48000
        pcm=w.readframes(w.getnframes())
    return data,pcm

def combine(silent,spoken,destination):
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(silent),'-i',str(spoken),
                    '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k',
                    '-metadata','title='+TITLE+' / '+destination.stem,
                    '-metadata:s:a:0','language='+('eng' if destination.stem=='IntroEnglish' else 'tha'),
                    '-movflags','+faststart',str(destination)],check=True)
    print('Wrote', destination,flush=True)

def single(form,action):
    timing,_=cues(action)
    dest=ROOT/form/'Movies'
    dest.mkdir(exist_ok=True,parents=True)
    simple=RAW/(form+'-'+action+'-silent.mp4')
    bg=gradient(768,768)
    video=encoder(simple,*bg.size)
    for i in range(timing['frames']):
        frame=bg.copy()
        frame.alpha_composite(get(form,action,i))
        deliver(video,frame)
    close(video)
    combine(simple,track(action),dest/(action+'.mp4'))

def fonts(size):
    return ImageFont.truetype(os.getenv('THAI_FONT','/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf'),size)

def timecode(t):
    ms=int(round(t*1000))
    return '00:%02d:%02d,%03d'%(ms//60000,ms//1000%60,ms%1000)

def title_cut(sample=False):
    bg=gradient(1600,900)
    dark,teal='#103739','#087C73'
    title=outfit(74)
    d=ImageDraw.Draw(bg)
    d.text((106,239),TITLE,font=title,fill=teal,anchor='ls')
    # Leave room above and below the Thai base line for stacked vowel marks.
    copy={
      'IntroThai': [('สวัสดีครับ',0),('ผมชื่อน้องเข้าใจ',1),('มีอะไรให้ช่วยครับ',2)],
      'TaglineThai': [('ให้น้องเข้าใจ',0),('ช่วยนะครับ',0)],
      'HelpThai': [('หากต้องการข้อมูลใด ๆ เพิ่มเติม',0),('สามารถทักหาน้อง',1),('ได้ตลอดเวลาเลยนะครับ',1)]
    }
    subtitles=[]
    audio=[]
    elapsed=0
    simple=RAW/'Thai-title-silent.mp4'
    if not sample:video=encoder(simple,*bg.size)
    for seq,(form,action) in enumerate(THAI):
        data,pcm=cues(action)
        assert ''.join(i[0] for i in copy[action])==''.join(i['text'] for i in data['sentences'])
        audio.append(pcm)
        wordmap=copy[action]
        levels=np.abs(np.frombuffer(pcm,dtype='<i2').astype(float)).reshape(-1,2000)/32768
        bars=np.minimum(1.,np.sqrt(np.mean(levels**2,axis=1))**.53*1.92)
        bars=np.convolve(bars,[.17,.58,.25],mode='same')
        style=fonts((53,59,42)[seq])
        for sentence in data['sentences']:
            offset=elapsed/24
            subtitles.append(str(len(subtitles)+1)+'\n'+timecode(offset+sentence['start'])+' --> '+
                             timecode(offset+sentence['end'])+'\n'+sentence['text'])
        n=data['frames']
        for i in ([(12,23,54)[seq]] if sample else range(n)):
            f=bg.copy()
            d=ImageDraw.Draw(f)
            pointer=0
            for j,s in enumerate(data['sentences']):
                if i/24>=s['start']-.04:pointer=j
            for j,(line,k) in enumerate(wordmap):
                assert d.textlength(line,font=style)<693
                d.text((108,385+j*83),line,font=style,anchor='ls',language='th',
                       fill=teal if pointer==k else '#5F7778')
            # A trace of the recorded syllables, indexed by the same sample clock.
            for j in range(52):
                pos=(n-1)*j/51
                value=bars[int(round(pos))]
                x=112+j*10
                v=2.8+value*24
                d.rounded_rectangle((x,697-v,x+5,697+v),radius=3,
                                    fill='#0CA995' if pos<=i else '#BEDFD9')
            p=get(form,action,i)
            size=724 if form=='Basic' else 836
            p=p.resize((size,size),Image.Resampling.LANCZOS)
            f.alpha_composite(p,(1168-size//2,452-size//2))
            if sample:f.convert('RGB').save(RAW/('Thai-'+str(seq)+'.jpg'),quality=95)
            else:deliver(video,f)
            if i%24==0:print(form,action,i,flush=True)
        elapsed+=n
    if sample:return
    close(video)
    mix=VOICE/'Thai.wav'
    with wave.open(str(mix),'wb') as w:
        w.setparams((1,2,48000,0,'NONE','not compressed'))
        w.writeframes(b''.join(audio))
    (VOICE/'Thai.srt').write_text('\n\n'.join(subtitles)+'\n')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(mix),'-c:a','libmp3lame','-q:a','2',str(VOICE/'Thai.mp3')],check=True)
    combine(simple,mix,ROOT/'Thai.mp4')

def reactions():
    counts=json.loads((ROOT/'Basic/actions.json').read_text())['loopFrames']
    bg=gradient(1600,900)
    label=outfit(25,550)
    frameFont=outfit(48)
    d=ImageDraw.Draw(bg)
    d.text((76,73),TITLE,font=frameFont,fill='#087c73',anchor='lm')
    d.line((80,124,1520,124),width=2,fill='#d3e5df')
    video=encoder(ROOT/'Guide'/'Expressions.mp4',*bg.size)
    positions=[('Basic',300,484),('Mini',800,532),('Full',1300,569)]
    for action in REACTIONS:
        base=bg.copy()
        d=ImageDraw.Draw(base)
        d.text((1520,73),action,font=outfit(34,600),fill='#087C73',anchor='rm')
        for k,x,_ in positions:
            d.text((x,830),k,font=label,fill='#315855',anchor='mm')
        for i in range(counts[action]):
            frame=base.copy()
            for form,cx,w in positions:
                p=get(form,action,i).resize((w,w),Image.Resampling.LANCZOS)
                frame.alpha_composite(p,(cx-w//2,458-w//2))
            deliver(video,frame)
        print('Expression',action,flush=True)
    close(video)

if __name__=='__main__':
    jobs=sys.argv[2:] or ['title','clips','reactions']
    for task in jobs:
        if task in ['title','preview']:title_cut(task=='preview')
        elif task=='reactions':reactions()
        elif task=='clips':
            for form in os.getenv('FORMS','Basic Mini Full').split():
                for action in os.getenv('CLIPS',' '.join(DIALOGUE)).split():single(form,action)
        else:raise ValueError('Unknown task '+task)
