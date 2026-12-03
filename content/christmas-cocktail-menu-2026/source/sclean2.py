import re,numpy as np,json,sys
s=open('menu_burgundy.html').read()
d=re.search(r"const d='([^']*)'",s).group(1)
P=np.array([[float(a),float(b)] for a,b in re.findall(r'([\d.]+),([\d.]+)',d)])
x,y=P[:,0],P[:,1]
def cfit(m):
    Q=P[m]; A=np.c_[2*Q,np.ones(len(Q))]; b=(Q**2).sum(1); cx,cy,c=np.linalg.lstsq(A,b,rcond=None)[0]
    return np.array([cx,cy]),np.sqrt(c+cx*cx+cy*cy)
C=[cfit((x<47)&(y>66)&(y<88)),cfit((x>100)&(y>100)&(y<124)),cfit((x<50)&(y>137)&(y<157)),cfit((x>100)&(y>172)&(y<188))]
S=[-1,1,-1,1]
R=9.6
C=[(np.array([c[0]+(-(R-r) if sg>0 else (R-r)),c[1]]),R) for (c,r),sg in zip(C,S)]
for c,r in C: print('circle',c.round(2),round(r,2))
perp=lambda v:np.array([-v[1],v[0]])
def tang(c1,r1,s1,c2,r2,s2):
    D=c2-c1; dist=np.linalg.norm(D); Dh=D/dist; k=(s2*r2-s1*r1)/dist
    for q in (1,-1):
        m=k*Dh+q*np.sqrt(1-k*k)*perp(Dh); w=-perp(m)
        if w@D>0: return c1-s1*r1*m, c2-s2*r2*m
start=np.array([74.67,59.01]); end=np.array([86.91,189.67])
nodes=[(start,0,1)]+[(c,r,sg) for (c,r),sg in zip(C,S)]+[(end,0,1)]
T=[tang(*nodes[i],*nodes[i+1]) for i in range(5)]
out=f'M{start[0]:.2f},{start[1]:.2f}'
for i in range(4):
    a=T[i][1]; b=T[i+1][0]; c,r=C[i]
    a1=np.arctan2(*(a-c)[::-1]); a2=np.arctan2(*(b-c)[::-1])
    sweep=1 if S[i]>0 else 0
    ang=(a2-a1)%(2*np.pi) if sweep else (a1-a2)%(2*np.pi)
    out+=f' L{a[0]:.2f},{a[1]:.2f} A{r:.2f},{r:.2f} 0 {1 if ang>np.pi else 0} {sweep} {b[0]:.2f},{b[1]:.2f}'
    print('arc',i,round(np.degrees(ang)))
out+=f' L{end[0]:.2f},{end[1]:.2f}'
print(out)
pts=[]
seq=[start]
for i in range(4):
    a=T[i][1]; b=T[i+1][0]; c,r=C[i]
    pts+=list(np.linspace(T[i][0],a,200))
    a1=np.arctan2(*(a-c)[::-1]); a2=np.arctan2(*(b-c)[::-1])
    if S[i]>0: a2=a1+((a2-a1)%(2*np.pi))
    else: a2=a1-((a1-a2)%(2*np.pi))
    th=np.linspace(a1,a2,300); pts+=list(c+r*np.c_[np.cos(th),np.sin(th)])
pts+=list(np.linspace(T[4][0],end,100)); pts=np.array(pts)
stars=[(71.2,60,1.8),(102.2,103.6,1.4),(86.8,126.6,1.4),(45.4,150.6,1.5),(87.1,190.5,1.6)]
st=[]
for sx,sy,sz in stars:
    q=pts[np.argmin(((pts-[sx,sy])**2).sum(1))]; st.append(f'star({q[0]:.2f},{q[1]:.2f},{sz})')
print('+'.join(st))
json.dump({'d':out,'stars':'+'.join(st)},open('sclean.json','w'))
# preview overlay
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 40 110 160" width="880" height="1280"><rect x="0" y="0" width="200" height="300" fill="#111"/><path d="{d}" fill="none" stroke="#f44" stroke-width=".3"/><path d="{out}" fill="none" stroke="#fd8" stroke-width=".3"/></svg>'
open('sprev.svg','w').write(svg)
