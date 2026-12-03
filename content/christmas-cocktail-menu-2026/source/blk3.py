import numpy as np, cv2, json
from rembg import remove, new_session
from PIL import Image
P='/mnt/project-files/design/christmas-cocktail-menu-2026/source/photos/'
s=new_session('isnet-general-use'); info={}
for src,name in [('the-present','present'),('gingy','gingy')]:
    im=Image.open(P+src+'.png').convert('RGB'); A=np.array(im).astype(np.float32)
    a=np.array(remove(im,session=s))[:,:,3]
    m=(a>25).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((15,15),np.uint8)))
    big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m=(lab==big)&(a>25)
    ys,xs=np.where(m); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    hole=cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))
    small=cv2.resize(A,None,fx=.25,fy=.25); hs=cv2.resize(hole,None,fx=.25,fy=.25,interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(small.astype(np.uint8),hs,15,cv2.INPAINT_TELEA).astype(np.float32)
    bg=cv2.GaussianBlur(bg,(0,0),8); bg=cv2.resize(bg,(A.shape[1],A.shape[0]))
    out=np.clip((A-bg*1.04)/(1-bg/255*1.04+1e-3),0,255)
    far=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8)*255,np.ones((61,61),np.uint8)).astype(np.float32),(0,0),25)/255
    out=out*far[...,None]
    pad=int(0.12*(y1-y0)); X0,Y0,X1,Y1=max(0,x0-pad),max(0,y0-pad),min(A.shape[1],x1+pad),min(A.shape[0],y1+pad)
    B=out[Y0:Y1,X0:X1]
    Image.fromarray(B.astype(np.uint8)).save(f'menu/b_{name}.png')
    occ=cv2.erode(m.astype(np.uint8)*255,np.ones((9,9),np.uint8)); occ=cv2.GaussianBlur(occ,(0,0),3)[Y0:Y1,X0:X1]
    o=np.zeros((Y1-Y0,X1-X0,4),np.uint8); o[...,3]=occ
    Image.fromarray(o).save(f'menu/o_{name}.png')
    lum=B.mean(2); t=np.clip((lum-25)/70,0,1); t=t*t*(3-2*t)
    c=np.dstack([B,occ*t]).astype(np.uint8); Image.fromarray(c).save(f'menu/c_{name}.png')
    info[name]=dict(bx=int(x0-X0),by=int(y0-Y0),bw=int(x1-x0),bh=int(y1-y0),W=int(X1-X0),H=int(Y1-Y0))
    print(name,info[name], bg[5,5].round())
json.dump(info,open('menu/back_info.json','w'))
