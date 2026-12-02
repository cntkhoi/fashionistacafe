import numpy as np, cv2, math
from PIL import Image
W,H=1819,2551; rng=np.random.default_rng(11)
def fbm(oct,base):
    acc=np.zeros((H,W),np.float32);amp=1;tot=0
    for o in range(oct):
        n=base*2**o;a=rng.random((max(2,n),max(2,int(n*W/H)))).astype(np.float32)
        acc+=amp*cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);tot+=amp;amp*=.5
    return acc/tot
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.sqrt(((xx-W*.5)/W)**2+((yy-H*.45)/H*1.15)**2)
glow=np.clip(1-r/0.7,0,1)**1.4
dark=np.array([38,5,9],np.float32); mid=np.array([96,14,22],np.float32)
base=dark+(mid-dark)*glow[...,None]
velvet=(fbm(6,8)-.5)*18+rng.normal(0,2.2,(H,W))
img=base+velvet[...,None]*np.array([1,.25,.3])
# tone-on-tone snowflakes
lay=np.zeros((H,W),np.float32)
def flake(cx,cy,R,th):
    for k in range(6):
        a=math.radians(60*k+rng.uniform(0,60)*0)+rng.uniform(-.0,.0)
        a=math.radians(60*k)+th
        x2,y2=cx+R*math.cos(a),cy+R*math.sin(a)
        cv2.line(lay,(int(cx),int(cy)),(int(x2),int(y2)),1,max(1,int(R/22)),cv2.LINE_AA)
        for f in (.45,.7):
            px,py=cx+R*f*math.cos(a),cy+R*f*math.sin(a)
            for s in (-1,1):
                b=a+s*math.radians(45); L=R*(.32 if f<.6 else .22)
                cv2.line(lay,(int(px),int(py)),(int(px+L*math.cos(b)),int(py+L*math.sin(b))),1,max(1,int(R/26)),cv2.LINE_AA)
pts=[]
while len(pts)<46:
    x,y=rng.uniform(0,W),rng.uniform(0,H)
    if all((x-a)**2+(y-b)**2>230**2 for a,b in pts): pts.append((x,y))
for x,y in pts: flake(x,y,rng.uniform(40,95),rng.uniform(0,1))
lay=cv2.GaussianBlur(lay,(0,0),1.2)
img+=lay[...,None]*np.array([34,10,12])*(0.6+0.6*(1-glow))[...,None]
# gold dust bokeh, denser at top corners and bottom
bok=np.zeros((H,W),np.float32)
for i in range(260):
    x,y=rng.uniform(0,W),rng.uniform(0,H)
    edge=min(x,W-x,y*1.6,(H-y))/W
    if rng.random()<edge*3.2: continue
    cv2.circle(bok,(int(x),int(y)),int(rng.uniform(4,22)),float(rng.uniform(.25,1)),-1,cv2.LINE_AA)
bok=cv2.GaussianBlur(bok,(0,0),5)
img+=bok[...,None]*np.array([150,110,55])*.55
sp=np.zeros((H,W),np.float32)
for i in range(900):
    x,y=rng.integers(0,W),rng.integers(0,H); sp[y,x]=rng.uniform(.3,1)
sp=cv2.GaussianBlur(sp,(0,0),1.1)*6
img+=sp[...,None]*np.array([255,215,140])*.5
# vignette
img*= (0.72+0.28*glow)[...,None]
Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save('menu/bgR.png')
