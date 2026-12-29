"""Tileable tangent-space nap for renderers without Blender nodes."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
dest=Path(__file__).resolve().parents[1]/'Materials'
dest.mkdir(exist_ok=True)
n=512
rng=np.random.default_rng(1331)
def band(a,b):
    x=gaussian_filter(rng.normal(size=(n,n)),(a,b),mode='wrap')
    return x/np.std(x)
def save(name,data):
    a=np.uint8(np.clip(np.rint(data*255),0,255))
    Image.fromarray(a).save(dest/(name+'.png'))
mid=band(3,1.1)
micro=band(1.3,.47)
low=band(6,5)
height=.5+.075*micro+.075*mid+.024*low+.042*band(.45,1.17)
x=(np.roll(height,1,1)-np.roll(height,-1,1))*.92
y=(np.roll(height,-1,0)-np.roll(height,1,0))*.92
N=np.stack([x,y,np.ones_like(y)],axis=2);N/=np.linalg.norm(N,axis=2)[:,:,None]
save('Nap-normal-GL',N*.5+.5)
save('Nap-height',height)
save('Nap-roughness',.74+.035*mid+.028*micro)
save('Nap-base-teal',np.maximum(0,np.array([17,186,166])/255+(.006*micro+.007*mid+.002*low)[:,:,None]))
save('Nap-base-white',np.maximum(0,np.array([249,249,247])/255+(.004*micro+.006*mid+.001*low)[:,:,None]))
