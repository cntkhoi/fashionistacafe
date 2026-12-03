import numpy as np, cv2
from PIL import Image
W,H=1819,2551; rng=np.random.default_rng(7)
def fbm(oct=5,base=6):
    acc=np.zeros((H,W),np.float32);amp=1;tot=0
    for o in range(oct):
        n=base*2**o;a=rng.random((max(2,n),max(2,int(n*W/H)))).astype(np.float32)
        acc+=amp*cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);tot+=amp;amp*=.5
    return acc/tot
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.sqrt(((xx-W*.5)/W)**2+((yy-H*.45)/H*1.15)**2)
glow=np.clip(1-r/0.66,0,1)**1.5
edge=np.array([100,22,36],np.float32)   # deep burgundy edge
cen=np.array([100,22,36],np.float32)  # burgundy centre (#681624)
img=edge+(cen-edge)*glow[...,None]
n=(fbm()-.5)*10+rng.normal(0,3.0,(H,W))
img+=n[...,None]*np.array([1,.35,.45])
Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save('menu/bgU.png')
