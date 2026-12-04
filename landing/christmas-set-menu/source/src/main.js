import {WebGLRenderer,Scene,PerspectiveCamera,ShaderMaterial,MeshBasicMaterial,LineBasicMaterial,Color,Group,Mesh,Line,Points,BufferGeometry,BufferAttribute,SphereGeometry,ExtrudeGeometry,LatheGeometry,CylinderGeometry,TorusGeometry,Shape,Vector2,Vector3,DoubleSide,BackSide,AdditiveBlending,ColorManagement,LinearSRGBColorSpace} from 'three';
ColorManagement.enabled=false;
const cv=document.getElementById('gl');
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const MOBILE=Math.min(screen.width,innerWidth)<760||matchMedia('(pointer:coarse)').matches;
let R;
try{R=new WebGLRenderer({canvas:cv,antialias:true,alpha:true,powerPreference:'high-performance'})}catch(e){R=null}
if(R){
R.outputColorSpace=LinearSRGBColorSpace;
let DPR=Math.min(devicePixelRatio||1,MOBILE?1.5:1.75);R.setPixelRatio(DPR);R.setClearColor(0,0);
const scene=new Scene(),FOV=30,CZ=10,cam=new PerspectiveCamera(FOV,1,.1,60);cam.position.z=CZ;
let W=0,H=0,visH=1,visW=1,ppw=1;
const VS=`varying vec3 vN;varying vec3 vV;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);vN=normalize(normalMatrix*normal);vV=normalize(-mv.xyz);gl_Position=projectionMatrix*mv;}`;
const FS=`precision mediump float;uniform vec3 c0,c1,c2,c3,hl;uniform float dpr,flash;varying vec3 vN;varying vec3 vV;
float ht(vec2 p,float k){float s=4.2*dpr;vec2 q=mat2(.7071,-.7071,.7071,.7071)*p/s;vec2 f=fract(q)-.5;return step(length(f),k*.6);}
void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(vV);vec3 L=vec3(-.5108,.6965,.5572);
float l=dot(N,L)*.5+.5;vec3 col=c0;
if(l>.3)col=mix(c1,c0,ht(gl_FragCoord.xy,clamp((.55-l)/.25,0.,1.)));
if(l>.55)col=mix(c2,c1,ht(gl_FragCoord.xy+2.1*dpr,clamp((.78-l)/.23,0.,1.)*.75));
if(l>.78)col=c3;
float sp=pow(max(dot(N,normalize(L+V)),0.),70.);if(sp>.45)col=hl;
float fr=1.-max(dot(N,V),0.);float rl=dot(N,vec3(.9249,-.2312,-.3468));if(fr>.62&&rl>.1)col=mix(col,c3,.7);
col+=flash*hl*.4;gl_FragColor=vec4(col,1.);}`;
const hex=h=>new Color(h);
const PAL={gold:['#4f3214','#9a743d','#d6b474','#f3dfac','#fffaea'],red:['#26050b','#5e1120','#952033','#c8475b','#ffe3c8'],ivory:['#5e4c38','#ab9676','#e3d3b4','#fbf2df','#ffffff'],dark:['#3a250e','#6f5228','#a88650','#d8bc84','#fff1d0']};
const allMats=[];
function inkMat(p){const c=PAL[p].map(hex);const m=new ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:DoubleSide,uniforms:{c0:{value:c[0]},c1:{value:c[1]},c2:{value:c[2]},c3:{value:c[3]},hl:{value:c[4]},dpr:{value:DPR},flash:{value:0}}});allMats.push(m);return m}
const hullMat=new MeshBasicMaterial({color:0x1a0307,side:BackSide});
function withHull(geo,mat,k){const g=new Group(),m=new Mesh(geo,mat),h=new Mesh(geo,hullMat);h.scale.setScalar(k||1.045);g.add(h,m);g.userData.mat=mat;return g}
const SEG=MOBILE?[48,32]:[72,48];
function ribbedSphere(r,ribs,amp){const g=new SphereGeometry(r,SEG[0],SEG[1]),p=g.attributes.position,v=new Vector3();
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const ph=Math.atan2(v.z,v.x),s=Math.hypot(v.x,v.z)/r;v.multiplyScalar(1+amp*Math.cos(ribs*ph)*s*s);p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g}
function starGeo(s){const sh=new Shape(),k=.2,q=.08;sh.moveTo(0,s);
 sh.bezierCurveTo(q*s,k*s,k*s,q*s,s,0);sh.bezierCurveTo(k*s,-q*s,q*s,-k*s,0,-s);sh.bezierCurveTo(-q*s,-k*s,-k*s,-q*s,-s,0);sh.bezierCurveTo(-k*s,q*s,-q*s,k*s,0,s);
 const g=new ExtrudeGeometry(sh,{depth:s*.16,bevelEnabled:true,bevelThickness:s*.12,bevelSize:s*.07,bevelSegments:MOBILE?4:5,curveSegments:MOBILE?16:24});g.center();g.computeVertexNormals();return g}
function dropGeo(r){const pts=[];for(let i=0;i<=32;i++){const t=i/32,y=r*(1.1-2.9*t),w=r*.62*Math.sin(Math.PI*Math.pow(t,.62))*(1-.35*t);pts.push(new Vector2(Math.max(w,.0001),y))}pts.reverse();
 const g=new LatheGeometry(pts,SEG[0]),p=g.attributes.position,v=new Vector3();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const ph=Math.atan2(v.z,v.x),f=1+.07*Math.cos(8*ph);p.setXYZ(i,v.x*f,v.y,v.z*f)}g.computeVertexNormals();return g}
const capMat=inkMat('dark');
function cap(r){const g=new Group();const c=withHull(new CylinderGeometry(r*.2,r*.24,r*.24,20),capMat,1.08);c.position.y=r*.12;
 const ring=withHull(new TorusGeometry(r*.09,r*.025,8,20),capMat,1.12);ring.position.y=r*.3;g.add(c,ring);g.userData.top=r*.4;return g}
const ORN=[],hang=new Group();scene.add(hang);
function bauble(pal,r,ribs){const o=new Group(),body=withHull(ribbedSphere(r,ribs,.035),inkMat(pal));const cp=cap(r);cp.position.y=r*.93;o.add(body,cp);return{obj:o,mats:[body.userData.mat],hang:r*.93+cp.userData.top,r}}
function star(s){const o=new Group(),b=withHull(starGeo(s),inkMat('gold'),1.06);o.add(b);return{obj:o,mats:[b.userData.mat],hang:s*1.02,r:s*.8}}
function drop(pal,r){const o=new Group(),b=withHull(dropGeo(r),inkMat(pal));const cp=cap(r*.9);cp.position.y=r*1.05;o.add(b,cp);return{obj:o,mats:[b.userData.mat],hang:r*1.05+cp.userData.top,r:r*.8}}
const threadMat=new LineBasicMaterial({color:0xd9b878,transparent:true,opacity:.55});
function add(o,cfg){o.cfg=cfg;o.ax=(Math.random()-.5)*.25;o.az=0;o.vx=0;o.vz=0;o.spin=(Math.random()-.5)*.4;o.rot=Math.random()*6;o.flash=0;o.cx=o.cy=-99;
 const lg=new BufferGeometry();lg.setAttribute('position',new BufferAttribute(new Float32Array(6),3));o.line=new Line(lg,threadMat);hang.add(o.obj,o.line);ORN.push(o);return o}
const BASE=[{make:s=>bauble('gold',.42*s,14),dx:-.92,len:.30,ph:0},{make:s=>star(.36*s),dx:.12,len:.17,ph:1.3},{make:s=>bauble('red',.27*s,12),dx:.98,len:.36,ph:2.1}];
const WIDE=[{make:s=>drop('ivory',.3*s),dx:-2.25,len:.22,ph:.7},{make:s=>bauble('ivory',.22*s,10),dx:2.1,len:.15,ph:2.8},{make:s=>drop('gold',.24*s),dx:2.9,len:.31,ph:3.6},{make:s=>bauble('red',.2*s,10),dx:-3.0,len:.12,ph:4.4}];
let unit=1,wide=false,big=null;
function disposeObj(o){o.traverse(n=>{if(n.geometry)n.geometry.dispose()})}
function build(){ORN.forEach(o=>{hang.remove(o.obj,o.line);disposeObj(o.obj);o.line.geometry.dispose()});ORN.length=0;
 (wide?BASE.concat(WIDE):BASE).forEach(c=>add(c.make(unit),c));
 if(big){scene.remove(big.obj);disposeObj(big.obj)}big=star(.55*Math.min(unit,1.1));big.rot=0;big.spin=0;big.flash=0;scene.add(big.obj)}
// stable viewport: phone URL bars change innerHeight while scrolling; only width changes rebuild
const slot=document.getElementById('slot'),heroEl=document.getElementById('hero');
let slotY=0,heroH=0,fitK=1;const lockEl=heroEl.querySelector('.lock');
function measure(){const r=slot.getBoundingClientRect();slotY=r.top+scrollY+r.height/2;heroH=heroEl.offsetHeight;
 const avail=(lockEl.getBoundingClientRect().top+scrollY-24)/ppw;let k=1;for(const o of ORN){const L=o.cfg.len*visH;k=Math.min(k,(avail-o.hang-o.r*2.1)/L)}fitK=Math.max(.3,k)}
function resize(force){const nw=innerWidth,nh=Math.max(innerHeight,document.documentElement.clientHeight);
 if(!force&&nw===W&&Math.abs(nh-H)<160){measure();return}
 W=nw;H=nh;cv.style.height=H+'px';R.setSize(W,H,false);cam.aspect=W/H;cam.updateProjectionMatrix();
 visH=2*CZ*Math.tan(FOV*Math.PI/360);visW=visH*cam.aspect;ppw=H/visH;
 const nu=Math.min(visW/3.1,visH/4.6),nwide=cam.aspect>1.15;
 if(force||Math.abs(nu-unit)>.05||nwide!==wide){unit=nu;wide=nwide;build()}measure()}
let rzT=0;addEventListener('resize',()=>{clearTimeout(rzT);rzT=setTimeout(()=>resize(false),150)});
resize(true);if(document.fonts)document.fonts.ready.then(measure);addEventListener('load',measure);
// gold dust
const NP=MOBILE?110:260,pg=new BufferGeometry(),pp=new Float32Array(NP*3),ps=new Float32Array(NP),pph=new Float32Array(NP),pv=[];
for(let i=0;i<NP;i++){pp[i*3]=(Math.random()-.5)*visW*1.6;pp[i*3+1]=(Math.random()-.5)*visH*1.3;pp[i*3+2]=-4+Math.random()*7;ps[i]=1.5+Math.random()*3.2;pph[i]=Math.random()*6.28;pv.push({vy:.08+Math.random()*.22,vx:0,vy2:0,sw:.1+Math.random()*.3})}
pg.setAttribute('position',new BufferAttribute(pp,3));pg.setAttribute('aS',new BufferAttribute(ps,1));pg.setAttribute('aP',new BufferAttribute(pph,1));
const dustMat=new ShaderMaterial({transparent:true,depthWrite:false,blending:AdditiveBlending,uniforms:{t:{value:0},dpr:{value:DPR},col:{value:hex('#f3d9a0')}},
 vertexShader:`attribute float aS;attribute float aP;uniform float t,dpr;varying float vA;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);gl_PointSize=aS*dpr*(11./-mv.z);vA=.35+.65*pow(.5+.5*sin(t*1.3+aP*3.),3.);vA*=smoothstep(16.,9.,-mv.z);gl_Position=projectionMatrix*mv;}`,
 fragmentShader:`precision mediump float;uniform vec3 col;varying float vA;void main(){float d=length(gl_PointCoord-.5);float a=smoothstep(.5,.0,d);gl_FragColor=vec4(col,a*a*vA*.85);}`});
const dust=new Points(pg,dustMat);dust.frustumCulled=false;scene.add(dust);
const NB=80,bg=new BufferGeometry(),bp=new Float32Array(NB*3),bs=new Float32Array(NB),bph=new Float32Array(NB),bd=[];
for(let i=0;i<NB;i++){bp[i*3+1]=999;bph[i]=Math.random()*6;bd.push({vx:0,vy:0,life:0})}
bg.setAttribute('position',new BufferAttribute(bp,3));bg.setAttribute('aS',new BufferAttribute(bs,1));bg.setAttribute('aP',new BufferAttribute(bph,1));
const sparks=new Points(bg,dustMat);sparks.frustumCulled=false;scene.add(sparks);let bi=0,live=0;
function burst(x,y,n){for(let k=0;k<n;k++){const i=bi++%NB,a=Math.random()*6.283,sp=.6+Math.random()*1.8;bp[i*3]=x;bp[i*3+1]=y;bp[i*3+2]=.5;bd[i].vx=Math.cos(a)*sp;bd[i].vy=Math.sin(a)*sp+.6;bd[i].life=1;bs[i]=2.5+Math.random()*3.5}live=2;kick()}
const toWorld=(cx,cy)=>({x:(cx/W-.5)*visW,y:(.5-cy/H)*visH});
window.FC=window.FC||{};window.FC.burstAt=(cx,cy,n)=>{const p=toWorld(cx,cy);burst(p.x,p.y,n)};
let px=-99,py=-99,pvx=0,pvy=0,lt=0;
addEventListener('pointermove',e=>{const p=toWorld(e.clientX,e.clientY),now=performance.now(),dt=Math.max(16,now-lt)/1000;if(lt&&px>-90){pvx=(p.x-px)/dt;pvy=(p.y-py)/dt}px=p.x;py=p.y;lt=now;kick()},{passive:true});
addEventListener('pointerdown',e=>{const p=toWorld(e.clientX,e.clientY);px=p.x;py=p.y;pvx=pvy=0;lt=performance.now();tap(p.x,p.y)},{passive:true});
addEventListener('pointerup',e=>{if(e.pointerType!=='mouse'){px=py=-99}},{passive:true});
document.addEventListener('pointerleave',()=>{px=py=-99});
function tap(x,y){let hit=false;if(hang.visible)for(const o of ORN){const dx=x-o.cx,dy=y-o.cy;if(Math.hypot(dx,dy)<o.r*1.5){o.vx+=(dx>0?-1:1)*(1.4+Math.random())/Math.sqrt(o.L);o.vz+=(Math.random()-.5)*1.2;o.spin+=(Math.random()>.5?1:-1)*(5+Math.random()*3);o.flash=1;burst(o.cx,o.cy,22);hit=true}}
 if(big&&big.obj.visible&&Math.hypot(x-big.cx,y-big.cy)<big.r*1.6){big.spin+=9;big.flash=1;burst(big.cx,big.cy,30);hit=true}
 if(hit)heroEl.classList.add('touched')}
// loop with adaptive resolution
let last=performance.now(),t=0,running=false,acc=0,fr=0,slowRuns=0;
function kick(){if(!running&&!document.hidden){running=true;last=performance.now();requestAnimationFrame(loop)}}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)kick()});
addEventListener('scroll',kick,{passive:true});
function setDPR(d){DPR=d;R.setPixelRatio(d);R.setSize(W,H,false);allMats.forEach(m=>m.uniforms.dpr.value=d);dustMat.uniforms.dpr.value=d}
function loop(now){if(document.hidden){running=false;return}
 const raw=(now-last)/1000,dt=Math.min(.05,raw);last=now;t+=dt;
 if(raw<.2){acc+=raw;fr++;if(fr===45){const avg=acc/fr;acc=0;fr=0;if(avg>.026&&DPR>1){if(++slowRuns>=2){setDPR(Math.max(1,DPR-.25));slowRuns=0}}else slowRuns=0}}
 const sy=scrollY;
 hang.visible=sy<heroH*1.05;
 if(hang.visible){const top=visH/2+.05+sy/ppw;
 for(const o of ORN){const c=o.cfg,L=c.len*visH*fitK;o.L=L;const g=3.2/L;
  const brz=reduce?0:.06*Math.sin(t*.7+c.ph)+.03*Math.sin(t*1.9+c.ph*2);
  o.vx+=(-g*Math.sin(o.ax)+brz*.5)*dt;o.vz+=(-g*Math.sin(o.az))*dt;o.vx*=1-.9*dt;o.vz*=1-.9*dt;
  const dx=px-o.cx,dy=py-o.cy,d=Math.hypot(dx,dy);if(d<o.r*1.7&&Math.abs(pvx)>.05){o.vx+=pvx*.35*dt*(1-d/(o.r*1.7))/Math.sqrt(L)*6;o.vz+=pvy*.15*dt;heroEl.classList.add('touched')}
  o.ax+=o.vx*dt*1.6;o.az+=o.vz*dt*1.6;o.ax=Math.max(-1.1,Math.min(1.1,o.ax));o.az=Math.max(-.8,Math.min(.8,o.az));
  const axX=c.dx*unit,ay=top,sx=Math.sin(o.ax),cx=Math.cos(o.ax);
  const hx=axX+sx*L,hy=ay-cx*Math.cos(o.az)*L,hz=Math.sin(o.az)*L*.6;
  o.obj.position.set(hx-sx*o.hang,hy-cx*o.hang,hz);o.obj.rotation.set(o.az*.6,0,o.ax);
  o.spin+=(Math.sign(o.spin||1)*.25-o.spin)*dt*.8;o.rot+=o.spin*dt;o.obj.children[0].rotation.y=o.rot;if(o.obj.children[1])o.obj.children[1].rotation.y=o.rot;
  o.cx=o.obj.position.x;o.cy=o.obj.position.y;
  if(o.flash>.001){o.flash*=1-3*dt;o.mats.forEach(m=>m.uniforms.flash.value=o.flash)}
  const a=o.line.geometry.attributes.position.array;a[0]=axX;a[1]=ay;a[2]=0;a[3]=hx;a[4]=hy;a[5]=hz;o.line.geometry.attributes.position.needsUpdate=true}}
 // big star tracks the slot from cached document offset (no layout reads per frame)
 const scy=slotY-sy,vis=scy>-150&&scy<H+150;big.obj.visible=vis;
 if(vis){const p=toWorld(W/2,scy);big.obj.position.set(p.x,p.y,0);big.cx=p.x;big.cy=p.y;
  big.spin*=1-1.5*dt;big.rot+=(reduce?0:.5+big.spin)*dt;big.obj.rotation.set(Math.sin(t*.6)*.12,big.rot+sy*.002,Math.sin(t*.4)*.06);
  if(big.flash>.001){big.flash*=1-3*dt;big.mats[0].uniforms.flash.value=big.flash}}
 if(!reduce){for(let i=0;i<NP;i++){const v=pv[i];let x=pp[i*3],y=pp[i*3+1];const ddx=x-px,ddy=y-py,dd=ddx*ddx+ddy*ddy;
  if(dd<.6){const f=(.6-dd)*3;v.vx+=ddx*f*dt*4;v.vy2+=ddy*f*dt*4}
  v.vx*=1-2*dt;v.vy2*=1-2*dt;x+=(Math.sin(t*v.sw+pph[i])*.08+v.vx)*dt;y+=(-v.vy+v.vy2)*dt;
  if(y<-visH*.7){y=visH*.7;x=(Math.random()-.5)*visW*1.6}if(x>visW*.85)x=-visW*.85;if(x<-visW*.85)x=visW*.85;pp[i*3]=x;pp[i*3+1]=y}
  pg.attributes.position.needsUpdate=true}
 if(live>0){let any=false;for(let i=0;i<NB;i++){const b=bd[i];if(b.life<=0)continue;any=true;b.life-=dt*.8;b.vy-=1.2*dt;b.vx*=1-1.2*dt;bp[i*3]+=b.vx*dt;bp[i*3+1]+=b.vy*dt;bs[i]=b.life>0?bs[i]*(1-.4*dt):0;if(b.life<=0)bp[i*3+1]=999}
  bg.attributes.position.needsUpdate=true;bg.attributes.aS.needsUpdate=true;if(!any)live--}
 dustMat.uniforms.t.value=t;R.render(scene,cam);
 // reduced motion: draw only while something moves
 if(reduce&&!ORN.some(o=>Math.abs(o.vx)>.002||o.flash>.01)&&live<=0&&Math.abs(big.spin)<.01){running=false;return}
 requestAnimationFrame(loop)}
kick();
}
