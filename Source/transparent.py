"""Encode shadow-free Cycles clips for transparent overlays, with optional speech."""
from pathlib import Path
import sys, subprocess, os, json
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from shots import DIALOGUE

root = Path(__file__).resolve().parents[1]
post = Path(sys.argv[1])/'post'
size = 768


def frame(folder, i):
    path = folder/('%04d.png'%i)
    if not path.exists() and folder.parent.name=='Basic' and folder.name=='Dance':
        path = folder/('%04d.png'%(i%48))
    data=np.array(Image.open(path).convert('RGBA'))
    assert data.shape == (size,size,4)
    # Extend color just outside the silhouette to keep 4:2:0 chroma sampling
    # from drawing a dark fringe on a light web page. Keep alpha untouched.
    clear = data[:,:,3] == 0
    dist,idx=distance_transform_edt(clear,return_indices=True)
    edge=clear & (dist<=4)
    data[edge,:3]=data[idx[0,edge],idx[1,edge],:3]
    return data


def encode(form, clip, length):
    dest=root/form/'Movies'/'Transparent'
    dest.mkdir(exist_ok=True,parents=True)
    folder=post/form/clip
    name='Turntable' if clip=='Spin' else clip
    path=dest/(name+'.webm')
    ff=['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1']
    audio=['-an']
    if clip in DIALOGUE:
        wav=root/'Voice'/('Intro-'+DIALOGUE[clip]+'.wav')
        assert json.loads(wav.with_suffix('.json').read_text())['frames']==length
        audio=['-i',str(wav),'-c:a','libopus','-b:a','96k','-metadata:s:a:0',
               'language='+('eng' if DIALOGUE[clip]=='EN' else 'tha')]
    job=subprocess.Popen(ff+['-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{size}x{size}',
                             '-r','24','-i','pipe:0',*audio,'-c:v','libvpx-vp9','-threads','1',
                             '-deadline','good','-cpu-used','4','-b:v','0','-crf','20',
                             '-auto-alt-ref','0','-pix_fmt','yuva420p',str(path)],stdin=subprocess.PIPE)
    for i in range(length):job.stdin.write(frame(folder,i).tobytes())
    job.stdin.close()
    if job.wait():raise RuntimeError('VP9 encoding failed')
    # Force libvpx for decoding. The built-in vp9 decoder can ignore alpha.
    read=subprocess.Popen(ff+['-c:v','libvpx-vp9','-i',str(path),'-vf','alphaextract',
                              '-f','rawvideo','-pix_fmt','gray','pipe:1'],stdout=subprocess.PIPE)
    worst=0
    for i in range(length):
        a=np.frombuffer(read.stdout.read(size*size),dtype=np.uint8).reshape(size,size)
        assert a[:5,:].max()<=8 and a[-5:,:].max()<=8 and a.max()>249
        k=i%48 if form=='Basic' and clip=='Dance' else i
        ref=np.array(Image.open(folder/('%04d.png'%k)).getchannel('A'))
        worst=max(worst,np.abs(a.astype(float)-ref).mean())
    assert read.stdout.read()==b'' and read.wait()==0 and worst<1.5
    print(path.name,form,length,'alpha max frame MAE / 255',round(worst,4),flush=True)


if __name__=='__main__':
    for form in os.getenv('FORMS','Basic Mini Full').split():
        actions=json.loads((root/form/'actions.json').read_text())['loopFrames']
        clips=['Bounce','Dance','Spin']+(['Wave'] if form!='Basic' else [])+list(DIALOGUE)
        for name in os.getenv('CLIPS',' '.join(clips)).split():
            if name not in clips: raise ValueError(f'Unknown {form} clip {name}')
            encode(form,name,96 if name=='Spin' else actions[name])
