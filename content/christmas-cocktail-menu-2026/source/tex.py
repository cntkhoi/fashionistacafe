import numpy as np, cv2
from PIL import Image
W,H=1819,2551; rng=np.random.default_rng(7)
def fbm(oct=6,base=4,aniso=(1,1)):
    acc=np.zeros((H,W),np.float32); amp=1; tot=0
    for o in range(oct):
        n=base*2**o; a=rng.random((max(2,int(n*aniso[1])),max(2,int(n*aniso[0]*W/H)))).astype(np.float32)
        acc+=amp*cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); tot+=amp; amp*=.5
    return acc/tot
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.sqrt(((xx-W*.5)/W)**2+((yy-H*.45)/H*1.15)**2)
glow=np.clip(1-r/0.62,0,1)**1.6
grain=rng.normal(0,1,(H,W)).astype(np.float32)
def save(v,name,tint=(1.0,0.97,0.92)):
    img=np.stack([v*tint[0],v*tint[1],v*tint[2]],-1)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(name)
# A: spotlight + fine grain (charcoal paper)
v=6+22*glow+3.0*grain+6*(fbm(5,6)-.5); save(v,'bgA.png')
# B: black velvet/linen weave
f=fbm(6,8); weave=(np.sin(xx*0.9)*np.sin(yy*0.9))*1.6
v=5+20*glow+10*(f-.5)+weave+2*grain; save(v,'bgB.png')
# C: dark Nero Marquina marble
t=fbm(7,3); veins=np.abs(np.sin((xx/W*3+yy/H*5+t*7)*np.pi))
veins=(1-veins)**18; t2=fbm(7,5); veins2=(1-np.abs(np.sin((xx/W*-2+yy/H*3+t2*6)*np.pi)))**30
v=6+18*glow+4*(fbm(5,10)-.5)+26*veins+14*veins2+1.5*grain; save(v,'bgC.png',(1,1,1))
