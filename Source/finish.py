from PIL import Image
from pathlib import Path
import oidn,numpy as np,sys
dev=oidn.NewDevice()
oidn.CommitDevice(dev)
def filterpic(path,target,blend=.03):
 im=Image.open(path).convert('RGBA')
 h,w=im.height,im.width
 pix=np.asarray(im).astype('float32')/255
 alpha=pix[:,:,3:]
 rgb=np.ascontiguousarray((pix[:,:,:3]*alpha+.94*(1-alpha))**2.2)
 buf=np.zeros_like(rgb)
 f=oidn.NewFilter(dev,'RT')
 oidn.SetSharedFilterImage(f,'color',rgb,oidn.FORMAT_FLOAT3,w,h)
 oidn.SetSharedFilterImage(f,'output',buf,oidn.FORMAT_FLOAT3,w,h)
 oidn.CommitFilter(f);oidn.ExecuteFilter(f)
 err=oidn.GetDeviceError(dev)
 if err:raise Exception(err)
 oidn.ReleaseFilter(f)
 out=np.clip(buf,0,1)**(1/2.2)
 mask=np.clip((alpha-.93)*15,0,1)*(1-blend)
 pix[:,:,:3]=out*mask+pix[:,:,:3]*(1-mask)
 Image.fromarray((pix*255+.5).astype('uint8')).save(target)
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 raw=Path(sys.argv[1])
 import os
 for form in os.getenv('FORMS','Basic Mini Full').split():
    for p in sorted((raw/form/'Family').glob('*.png')):
        out=root/'Cast'/p.stem/(form+'.png')
        if os.getenv('REDO') or not out.exists():
            print(out,flush=True)
            filterpic(p,out)
    for cat in ['Views','Poses','Details','']:
        if not (raw/form/cat).is_dir():continue
        dest=root/form/cat
        dest.mkdir(exist_ok=True)
        for p in sorted((raw/form/cat).glob('*.png')):
            if cat=='' and p.name not in ('Hero.png','Lit.png'): continue
            out=dest/(form+'.png' if not cat and p.name=='Hero.png' else p.name)
            if os.getenv("REDO") or not out.exists():
                print(out,flush=True)
                filterpic(p,out,.047 if cat else .03)
