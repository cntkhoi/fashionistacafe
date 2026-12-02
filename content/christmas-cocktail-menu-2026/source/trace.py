import numpy as np, cv2, json
from PIL import Image
from scipy.interpolate import splprep, splev
m=(np.array(Image.open('line_mask.png'))>0).astype(np.uint8)
k,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
order=[24,31,74,86,75,163,188,196,198,202]
start_hint=(585,350)
allpts=[]; prev=np.array(start_hint,float)
for c in order:
    ys,xs=np.where(lab==c); P=np.stack([xs,ys],1).astype(float)
    if c==75: P=P[(P[:,0]>822)&(P[:,1]>792)]
    if c==86: P=P[P[:,0]<788]
    vis=np.zeros(len(P),bool); cur=P[np.argmin(((P-prev)**2).sum(1))]
    seq=[]
    while True:
        dd=((P-cur)**2).sum(1)
        near=(dd<=25)&~vis
        if near.any():
            seq.append(P[near].mean(0)); vis|=near
        cand=np.where(~vis)[0]
        if len(cand)==0: break
        d2=dd[cand]; j=cand[np.argmin(d2)]
        if d2.min()>15**2: break
        cur=P[j]
    seq=np.array(seq); print(c,len(seq),seq[0].round(),seq[-1].round())
    allpts.append(seq); prev=seq[-1]
A=np.concatenate(allpts)
d=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]
tck,u=splprep([A[:,0],A[:,1]],u=d/d[-1],s=len(A)*10.0,k=3)
uu=np.linspace(0,1,1400); x,y=splev(uu,tck)
json.dump({'x':list(map(float,x)),'y':list(map(float,y))},open('trace.json','w'))
# preview overlay
im=Image.open('/root/.claude/uploads/b992a979-1d8e-57d0-8e8d-f3e69d912607/94480e06-image.png').convert('RGB').crop((49,497,49+1194,497+1690))
a=np.array(im); 
for X,Y in zip(x,y): cv2.circle(a,(int(X),int(Y)),2,(0,255,0),-1)
for X,Y in A: cv2.circle(a,(int(X),int(Y)),1,(255,0,255),-1)
Image.fromarray(a).resize((597,845)).save('trace_prev.png')
