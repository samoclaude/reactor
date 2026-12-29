import * as T from 'three';
import {pack,image} from './pack.js';
import {U,FLR,Q,material,DEPTH,depthMat,setRenderer} from './mat.js';
export const W={rooms:{},doors:{},hides:{},scene:new T.Scene(),mats:new Set(),vis:new Set(),lamps:[],ready:false};
const HZ=3.7, rad=Math.PI/180;
export const fz=f=>(f-1)*HZ;
// ---------------------------------------------------------------- loading
function geo(p){ const g=new T.BufferGeometry(); for(const k in p) if(k==='index') g.setIndex(new T.BufferAttribute(p.index,1)); else g.setAttribute(k,p[k]); return g; }
const A=(a,n,z=false)=>new T.BufferAttribute(a,n,z);
export async function loadCore(){
  const c=await pack('col.bin'); W.c=c; Object.assign(W,c.m); W.O.forEach((o,i)=>o.i=i);
  for(const r in W.R){ const q=W.R[r]; W.rooms[r]={id:r,f:q.f,r:q.r,h:q.h,meshes:[],doors:[],port:[],fl:q.fl,stair:/^(stA|stB|bsA)/.test(r)}; }
  W.sdf=[0,1,2].map(f=>c.get('s'+f)); W.rid=[0,1,2].map(f=>c.get('r'+f)); W.g=[0,1,2].map(f=>W['g'+f]);
  W.pb=c.get('pb'); W.pe=c.get('pe'); W.pf=c.get('pf'); W.pr={}; for(let i=0;i<W.pf.length;i++) (W.pr[W.RL[W.pf[i]]]??=[]).push(i);
  W.lamps=W.L.map((l,i)=>({...l,i,pos:new T.Vector3(l.x,fz(l.f)+l.bz,-l.y),k:0}));
  // room adjacency
  const T2=.0; for(const o of W.O){ if(o.ext&&!o.id){} const y=o.ax==='y', lo=o.u-o.w/2, hi=o.u+o.w/2; const eps=.4, a=y?[o.u,o.c-eps]:[o.c-eps,o.u], b=y?[o.u,o.c+eps]:[o.c+eps,o.u];
    const ra=roomAt(o.f,a[0],a[1]), rb=roomAt(o.f,b[0],b[1]); o.ra=ra; o.rb=rb; const z=fz(o.f), P=(u,h)=>y?new T.Vector3(u,z+h,-o.c):new T.Vector3(o.c,z+h,-u); o.q=[P(lo,o.z0),P(hi,o.z0),P(hi,o.z1),P(lo,o.z1)];
    if(ra&&rb){ W.rooms[ra].port.push({o,to:rb}); W.rooms[rb].port.push({o,to:ra}); } else if(ra||rb) (W.rooms[ra||rb].ext??=[]).push(o); }
  const link=(a,b)=>{ W.rooms[a].port.push({to:b}); W.rooms[b].port.push({to:a}) }; link('stA1','stA2'); link('stB1','stB2'); link('stA1','bsA');
}
export function roomAt(f,x,y){ const g=W.g[f]; const i=(x-g.x0)/g.cs|0,j=(y-g.y0)/g.cs|0; if(i<0||j<0||i>=g.w||j>=g.h) return null; const k=W.rid[f][j*g.w+i]; return k===255?null:g.rooms[k]; }
export async function loadFloor(f,rend){
  const p=await pack(`w${f}.bin`); const lm=await Promise.all(['m','a','b'].map(k=>image(`lm${f}${k}.webp`,{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'})));
  lm.forEach((im,i)=>{ const t=new T.Texture(im); t.flipY=false; t.generateMipmaps=false; t.minFilter=t.magFilter=T.LinearFilter; t.colorSpace=T.NoColorSpace; t.needsUpdate=true; FLR[f]['tL'+i].value=t; });
  for(const r in p.m.rooms){ const R=W.rooms[r],I=p.m.rooms[r]; const lo=new T.Vector3(...I.lo),hi=new T.Vector3(...I.hi); R.box=new T.Box3(new T.Vector3(Math.min(lo.x,hi.x),lo.y,Math.min(lo.z,hi.z)),new T.Vector3(Math.max(lo.x,hi.x),hi.y,Math.max(lo.z,hi.z))); const sp=R.box.getBoundingSphere(new T.Sphere());
    for(const [m,k] of I.m){ const n=`${r}.${k}.${m}`; let g;
      if(k==='a') g=geo({position:A(p.get(n+'.p'),3),normal:A(p.get(n+'.n'),4,true),uv:A(p.get(n+'.t'),2),aL:A(p.get(n+'.l'),2),index:p.get(n+'.i')});
      else { const q=p.m.q[n],a=p.get(n+'.p'),N=a.length/3,P=new Float32Array(N*3),t=p.get(n+'.t'),V=new Float32Array(N*2),e=p.get(n+'.e'); const [ox,oy,oz,sx,sy,sz,tu,tv,ts]=q; for(let i=0;i<N;i++){ P[i*3]=ox+a[i*3]/65535*sx; P[i*3+1]=oy+a[i*3+1]/65535*sy; P[i*3+2]=oz+a[i*3+2]/65535*sz; V[i*2]=tu+t[i*2]/65535*ts; V[i*2+1]=tv+t[i*2+1]/65535*ts; }
        const ib=new T.InterleavedBuffer(e,8); g=geo({position:A(P,3),normal:A(p.get(n+'.n'),4,true),uv:A(V,2),aC:A(p.get(n+'.c'),4,true),aE0:new T.InterleavedBufferAttribute(ib,4,0,true),aE1:new T.InterleavedBufferAttribute(ib,4,4,true),index:p.get(n+'.i')}); }
      g.computeBoundingSphere(); const mt=await material(m,k==='a'?'ARCH':'PROP',f); const me=new T.Mesh(g,mt); me.matrixAutoUpdate=false; me.name=n; me.userData={r,m,cast:!['decal','glass','lampglass','water','shard','screen','mirror'].includes(m)}; me.renderOrder=m==='decal'?1:mt.transparent?3:0; me.visible=false; R.meshes.push(me); W.scene.add(me); } }
}
// ---------------------------------------------------------------- probes for moving things
const _pv=new T.Vector3();
const DEC=new Float32Array(65536); for(let i=0;i<65536;i++){ const v=i/65535; DEC[i]=v*v*v*4; }
export function nearest(room,pos){ const L=W.pr[room]; if(!L) return null; let a=[[9e9,0],[9e9,0],[9e9,0],[9e9,0]]; for(const i of L){ const dx=W.pb[i*3]-pos.x,dy=(W.pb[i*3+1]-pos.y)*1.2,dz=W.pb[i*3+2]-pos.z,d=dx*dx+dy*dy+dz*dz; if(d<a[3][0]){ a[3]=[d,i]; for(let k=3;k>0&&a[k][0]<a[k-1][0];k--){ const t=a[k]; a[k]=a[k-1]; a[k-1]=t; } } } a=a.filter(q=>q[0]<9e8); let tw=0; for(const q of a){ q[2]=1/(q[0]+.05); tw+=q[2]; } for(const q of a) q[2]/=tw; return a; }
const RM=[0,1,4,5,3,2]; // baked +x -x +y -y +z -z  ->  three +x -x +y -y +z -z slots
export function probe(room,pos,out,o){ for(let i=0;i<6;i++) out[i].set(0,0,0); if(!room) return out; let b; if(o){ if(o._pr!==room||!o._pp||o._pp.distanceToSquared(pos)>.0025){ o._nn=nearest(room,pos); o._pr=room; (o._pp??=new T.Vector3()).copy(pos); } b=o._nn; } else b=nearest(room,pos); if(!b) return out; const la=FLR[W.rooms[room].f].uLamp.value,M=U.uMoon.value,E=W.pe;
  for(const q of b){ const i=q[1],w=q[2]; for(let d=0;d<6;d++){ const k=(i*6+d)*9,t=out[d===0?0:d===1?1:d===2?5:d===3?4:d===4?2:3]; let x=DEC[E[k]]*M.x,y=DEC[E[k+1]]*M.y,z=DEC[E[k+2]]*M.z; for(let g=0;g<6;g++){ const e=DEC[E[k+3+g]]; if(e>0){ const l=la[g]; x+=e*l.x; y+=e*l.y; z+=e*l.z; } } t.x+=x*w; t.y+=y*w; t.z+=z*w; } }
  return out; }
// ---------------------------------------------------------------- prefabs
const PF={};
export async function loadPrefabs(){ const p=await pack('prefab.bin'); W.pf_=p; for(const n in p.m.P){ PF[n]={...p.m.P[n],parts:p.m.P[n].m.map(m=>{ const k=n+'.'+m; const g=geo({position:A(p.get(k+'.p'),3),normal:A(p.get(k+'.n'),4,true),uv:A(p.get(k+'.t'),2),aC:A(p.get(k+'.c'),4,true),index:p.get(k+'.i')}); g.computeBoundingSphere(); return {m,g}; })}; } }
export async function spawn(name,opt={}){ // moving / removable object lit by probes
  const o=new T.Group(); o.uA=Array.from({length:6},()=>new T.Vector3()); o.pf=PF[name]; o.dirty=true; o.name=name;
  for(const {m,g} of PF[name].parts){ const mt=await material(m,'DYN',0,{uA:{value:o.uA},...(opt.mat?.[m]||{})}); const me=new T.Mesh(g,mt); me.userData={cast:!mt.transparent&&opt.cast!==false,m}; me.renderOrder=mt.transparent?3:0; o.add(me); }
  return o; }
export const place=(o,s)=>{ o.position.set(s.x,fz(s.f)+(s.z||0),-s.y); o.rotation.y=s.rz||0; o.room=s.r; o.f=s.f; o.dirty=true; W.dyn.add(o); W.scene.add(o); return o; };
W.dyn=new Set();
export function removeDyn(o){ W.dyn.delete(o); W.scene.remove(o); }
// ---------------------------------------------------------------- doors
export async function loadDoors(){
  const D=W.pf_.m.doors; for(const o of W.O){ if(!o.id) continue; const d=D[o.id],y=o.ax==='y'; const dbl=o.kind==='dbl',L=[]; const lw=(o.w-.07); 
    for(let k=0;k<(dbl?2:1);k++){ const g=await spawn(d.p); const pv=new T.Group(); const off=o.side*(.12-.028); const u=k?o.u+lw/2-.002:o.u-lw/2+.002; pv.position.set(y?u:o.c+off,fz(o.f)+.008,y?-(o.c+off):-u); g.rotation.y=(y?0:Math.PI/2)+(k?Math.PI:0); pv.add(g); pv.g=g; pv.base=g.rotation.y; pv.sgn=(y?1:-1)*o.side*(k?-1:1); L.push(pv); W.scene.add(pv); g.room=o.ra||o.rb; g.f=o.f; W.dyn.add(g); g.pv=pv; }
    W.doors[o.id]={id:o.id,o,L,a:0,ta:0,v:0,w:d.w,locked:false,see:o.leaf==='glass'||o.leaf==='dbl'&&o.mat==='dwood'||o.leaf==='grid',max:o.leaf==='grid'?1.45:1.75,cx:y?o.u:o.c,cy:y?o.c:o.u,f:o.f,metal:o.leaf==='metal',grid:o.leaf==='grid',dbl}; o.door=W.doors[o.id]; }
  for(const h of W.HIDE){ const L=[],c=Math.cos(h.rz),s=Math.sin(h.rz),z=fz(h.f); const mk=async(p,u,sg)=>{ const g=await spawn(p),v=-(h.kind==='locker'?.25:.31)-.012; const x=h.x+c*u-s*v,y=h.y+s*u+c*v; const pv=new T.Group(); pv.position.set(x,z+(h.kind==='locker'?.105:.11),-y); g.rotation.y=h.rz; pv.add(g); pv.g=g; pv.base=h.rz; pv.sgn=-sg; W.scene.add(pv); g.room=h.r; g.f=h.f; W.dyn.add(g); g.pv=pv; L.push(pv); };
    if(h.kind==='locker') await mk('lk_d',-.202,1); else { await mk('wd_l',-.521,1); await mk('wd_r',.521,-1); }
    const dx=s,dy=-c; W.hides[h.id]={...h,L,a:0,ta:0,fx:h.x+dx*(h.kind==='locker'?.80:.92),fy:h.y+dy*(h.kind==='locker'?.80:.92),dx,dy,hide:true}; }
}
export function doorStep(dt){
  for(const set of [W.doors,W.hides]) for(const k in set){ const d=set[k]; if(d.a===d.ta&&!d.v) continue; const sp=d.sp||2.2; const e=d.ta-d.a; const st=Math.sign(e)*Math.min(Math.abs(e),sp*dt*(.35+Math.min(1,Math.abs(e)*2.2))); d.a+=st; if(Math.abs(d.ta-d.a)<.002){ d.a=d.ta; if(d.onend){ const f=d.onend; d.onend=null; f(d); } }
    for(const pv of d.L){ pv.g.rotation.y=pv.base+pv.sgn*d.a; pv.g.dirty=true; } }
}
export function setDoor(d,a,sp=2.2){ if(typeof d==='string') d=W.doors[d]||W.hides[d]; d.ta=a; d.sp=sp; return d; }
export function snapDoor(d,a){ if(typeof d==='string') d=W.doors[d]||W.hides[d]; d.a=d.ta=a; for(const pv of d.L){ pv.g.rotation.y=pv.base+pv.sgn*a; pv.g.dirty=true; } }
export function leafSeg(d,k,out){ const pv=d.L[k],a=pv.g.rotation.y,w=d.w; out[0]=pv.position.x; out[1]=-pv.position.z; out[2]=pv.position.x+Math.cos(a)*w; out[3]=-(pv.position.z-Math.sin(a)*w); return out; }
// ---------------------------------------------------------------- collision
export function sd(f,x,y){ const g=W.g[f],S=W.sdf[f]; let u=(x-g.x0)/g.cs-.5,v=(y-g.y0)/g.cs-.5; if(u<0||v<0||u>=g.w-1||v>=g.h-1) return -1; const i=u|0,j=v|0; u-=i; v-=j; const k=j*g.w+i; return ((S[k]*(1-u)+S[k+1]*u)*(1-v)+(S[k+g.w]*(1-u)+S[k+g.w+1]*u)*v-100)/50; }
export function sdg(f,x,y){ const e=.06; const a=sd(f,x+e,y)-sd(f,x-e,y),b=sd(f,x,y+e)-sd(f,x,y-e),l=Math.hypot(a,b)||1; return [a/l,b/l]; }
const seg=[0,0,0,0];
export function collide(f,x,y,r,opt={}){ // push a circle out of walls and door leaves
  for(let it=0;it<4;it++){ let hit=false; const d=sd(f,x,y); if(d<r){ const n=sdg(f,x,y); x+=n[0]*(r-d); y+=n[1]*(r-d); hit=true; }
    if(!opt.nodoor) for(const k in W.doors){ const D=W.doors[k]; if(D.f!==f||Math.abs(D.cx-x)>2.2||Math.abs(D.cy-y)>2.2||opt.push&&D.a>.28) continue; for(let i=0;i<D.L.length;i++){ leafSeg(D,i,seg); const [x0,y0,x1,y1]=seg,vx=x1-x0,vy=y1-y0,t=Math.max(0,Math.min(1,((x-x0)*vx+(y-y0)*vy)/(vx*vx+vy*vy))),px=x-x0-vx*t,py=y-y0-vy*t,l=Math.hypot(px,py),q=r+.022; if(l<q&&l>1e-5){  x+=px/l*(q-l); y+=py/l*(q-l); hit=true; } } }
    for(const s of W.blocks) if(s.f===f&&s.on!==false){ const vx=s.x1-s.x0,vy=s.y1-s.y0,t=Math.max(0,Math.min(1,((x-s.x0)*vx+(y-s.y0)*vy)/(vx*vx+vy*vy||1))),px=x-s.x0-vx*t,py=y-s.y0-vy*t,l=Math.hypot(px,py),q=r+(s.r||.03); if(l<q&&l>1e-5){ x+=px/l*(q-l); y+=py/l*(q-l); hit=true; } }
    if(!hit) break; }
  return [x,y]; }
W.blocks=[];
export function ray2(f,x,y,dx,dy,max,doors=true){ // sphere trace in the plan; returns distance to first solid
  let t=0; while(t<max){ const d=sd(f,x+dx*t,y+dy*t); if(d<.02) return t; t+=Math.max(.04,d*.9); } t=max; if(doors) for(const k in W.doors){ const D=W.doors[k]; if(D.f!==f) continue; for(let i=0;i<D.L.length;i++){ leafSeg(D,i,seg); const [x0,y0,x1,y1]=seg,ex=x1-x0,ey=y1-y0,den=dx*ey-dy*ex; if(Math.abs(den)<1e-7) continue; const a=((x0-x)*ey-(y0-y)*ex)/den,b=((x0-x)*dy-(y0-y)*dx)/den; if(a>0&&a<t&&b>=0&&b<=1) t=a; } } return t; }
export function los(f,x0,y0,x1,y1,glassOk=true){ const l=Math.hypot(x1-x0,y1-y0); if(l<.01) return true; const dx=(x1-x0)/l,dy=(y1-y0)/l; let t=0; while(t<l){ const d=sd(f,x0+dx*t,y0+dy*t); if(d<.01&&t>.3&&t<l-.3){ return false; } t+=Math.max(.06,d*.9); } for(const k in W.doors){ const D=W.doors[k]; if(D.f!==f||(glassOk&&D.see)) continue; for(let i=0;i<D.L.length;i++){ leafSeg(D,i,seg); const [a0,b0,a1,b1]=seg,ex=a1-a0,ey=b1-b0,den=dx*ey-dy*ex; if(Math.abs(den)<1e-7) continue; const a=((a0-x0)*ey-(b0-y0)*ex)/den,b=((a0-x0)*dy-(b0-y0)*dx)/den; if(a>0&&a<l&&b>=0&&b<=1) return false; } } return true; }
// stairs: height under a point, given the current level and height
export const STAIR={stA:{x0:0},stB:{x0:41}};
export function ground(f,x,y,z){ // returns [height, floor]
  const s=x<5&&y<9.0?STAIR.stA:x>41&&y<9.0&&f>0?STAIR.stB:null; if(!s) return [fz(f),f]; const left=x<s.x0+2.5; const c=[]; const lo=s===STAIR.stA?0:1;
  if(y>6.6) for(let k=lo;k<3;k++) c.push([fz(k),k]);
  for(let k=lo;k<2;k++){ const z0=fz(k),q=Math.max(0,Math.min(1,(6.6-y)/3.3)); if(y<=6.6){ if(left) c.push([z0+1.85*q,k]); else c.push([z0+3.7-1.85*q,q<.5?k+1:k]); if(y<3.3) c.push([z0+1.85,z>z0+1.85?k+1:k]); } }
  let b=null; for(const q of c) if(!b||Math.abs(q[0]-z)<Math.abs(b[0]-z)) b=q; return b||[fz(f),f]; }
for(const [x0,fs] of [[0,[0,1,2]],[41,[1,2]]]) for(const f of fs) W.blocks.push({f,x0:x0+2.5,y0:3.35,x1:x0+2.5,y1:6.6,r:.10,stair:1});
W.blocks.push({f:2,x0:.1,y0:6.62,x1:2.4,y1:6.62,r:.04},{f:2,x0:41.1,y0:6.62,x1:43.4,y1:6.62,r:.04},{f:0,x0:2.6,y0:6.5,x1:4.9,y1:6.5,r:.04},{f:1,x0:43.6,y0:6.5,x1:45.9,y1:6.5,r:.04});
// ---------------------------------------------------------------- navigation grid (0.25 m)
const NC=.25; let NV=[];
export function buildNav(){ NV=[0,1,2].map(f=>{ const g=W.g[f],w=Math.floor(g.w*g.cs/NC),h=Math.floor(g.h*g.cs/NC),c=new Uint8Array(w*h); for(let j=0;j<h;j++) for(let i=0;i<w;i++){ const x=g.x0+(i+.5)*NC,y=g.y0+(j+.5)*NC; let d=sd(f,x,y); if((x<5||x>41&&f>0)&&y<6.7) d=-1; c[j*w+i]=d<.24?0:d<.40?3:1; }
    // keep door ways passable even if the grid straddles the jambs
    for(const k in W.doors){ const D=W.doors[k]; if(D.f!==f) continue; for(let q=-3;q<=3;q++){ const x=D.o.ax==='y'?D.cx:D.cx+q*NC*.7,y=D.o.ax==='y'?D.cy+q*NC*.7:D.cy; const i=(x-g.x0)/NC|0,j=(y-g.y0)/NC|0; if(sd(f,x,y)>.05&&!c[j*w+i]) c[j*w+i]=2; } } return {w,h,c,x0:g.x0,y0:g.y0}; }); }
export function path(f,x0,y0,x1,y1,lock=true){
  const N=NV[f],{w,h}=N; const near=(x,y)=>{ let i=(x-N.x0)/NC|0,j=(y-N.y0)/NC|0,b=null,bd=1e9; for(let r=0;r<9;r++){ for(let a=-r;a<=r;a++) for(let e=-r;e<=r;e++){ if(Math.max(Math.abs(a),Math.abs(e))!==r) continue; const p=i+a,q=j+e; if(p<0||q<0||p>=w||q>=h||!N.c[q*w+p]) continue; const d=a*a+e*e; if(d<bd){ bd=d; b=q*w+p; } } if(b!==null) break; } return b; };
  const s=near(x0,y0),t=near(x1,y1); if(s===null||t===null) return null; const bad=new Set(); if(lock) for(const k in W.doors){ const D=W.doors[k]; if(D.f===f&&D.locked){ const i=(D.cx-N.x0)/NC|0,j=(D.cy-N.y0)/NC|0; for(let a=-3;a<=3;a++) for(let e=-3;e<=3;e++) if(Math.abs((D.o.ax==='y'?e:a))<1) bad.add((j+e)*w+i+a); } }
  const g=new Float32Array(w*h).fill(1e9),pr=new Int32Array(w*h).fill(-1),tx=t%w,ty=t/w|0; const hp=[[0,s]]; g[s]=0; const push=(k,v)=>{ hp.push([k,v]); let i=hp.length-1; while(i){ const p=i-1>>1; if(hp[p][0]<=hp[i][0]) break; [hp[p],hp[i]]=[hp[i],hp[p]]; i=p; } }, pop=()=>{ const r=hp[0],l=hp.pop(); if(hp.length){ hp[0]=l; let i=0; for(;;){ let a=i*2+1; if(a>=hp.length) break; if(a+1<hp.length&&hp[a+1][0]<hp[a][0]) a++; if(hp[a][0]>=hp[i][0]) break; [hp[a],hp[i]]=[hp[i],hp[a]]; i=a; } } return r; };
  const cl=new Uint8Array(w*h); while(hp.length){ const [,c]=pop(); if(c===t) break; if(cl[c]) continue; cl[c]=1; const cx=c%w,cy=c/w|0; for(let a=-1;a<=1;a++) for(let e=-1;e<=1;e++){ if(!a&&!e) continue; const x=cx+a,y=cy+e; if(x<0||y<0||x>=w||y>=h) continue; const k=y*w+x,m=N.c[k]; if(!m||bad.has(k)) continue; if(a&&e&&(!N.c[cy*w+x]||!N.c[y*w+cx])) continue; const q=g[c]+(a&&e?1.414:1)*(m===3?2.2:1); if(q<g[k]){ g[k]=q; pr[k]=c; push(q+Math.hypot(x-tx,y-ty),k); } } }
  if(pr[t]<0&&s!==t) return null; const P=[]; let c=t; while(c>=0){ P.push([N.x0+(c%w+.5)*NC,N.y0+((c/w|0)+.5)*NC]); c=pr[c]; } P.reverse(); 
  const O=[P[0]]; let i=0; while(i<P.length-1){ let j=Math.min(P.length-1,i+22); while(j>i+1&&!clear(f,P[i],P[j])) j--; O.push(P[j]); i=j; } return O; }
function clear(f,a,b){ const l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(l/.12); for(let i=1;i<n;i++){ const t=i/n; if(sd(f,a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)<.25) return false; } return true; }
// ---------------------------------------------------------------- portal visibility
const _c=new T.Vector4(),_vp=new T.Matrix4();
export function visibility(cam,room){ // returns set of rooms; W.ext true when outside can be seen
  _vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse); const vis=new Set(); let ext=false; const cp=cam.position;
  const e=_vp.elements,EP=.03; const clip=(q)=>{ let x0=9,x1=-9,y0=9,y1=-9,n=0; const X=[],Y=[],Z=[]; for(const p of q){ X.push(e[0]*p.x+e[4]*p.y+e[8]*p.z+e[12]); Y.push(e[1]*p.x+e[5]*p.y+e[9]*p.z+e[13]); Z.push(e[3]*p.x+e[7]*p.y+e[11]*p.z+e[15]); } const add=(x,y,w)=>{ x/=w; y/=w; if(x<x0) x0=x; if(x>x1) x1=x; if(y<y0) y0=y; if(y>y1) y1=y; n++; };
    for(let i=0;i<4;i++){ const j=(i+1)&3,a=Z[i],c=Z[j]; if(a>=EP) add(X[i],Y[i],a); if((a>=EP)!==(c>=EP)){ const t=(EP-a)/(c-a); add(X[i]+(X[j]-X[i])*t,Y[i]+(Y[j]-Y[i])*t,EP); } } return n?[x0,y0,x1,y1]:null; };
  const seen={}; let calls=0; const go=(r,b,dep,from)=>{ vis.add(r); if(dep>9||calls++>400) return; const s=seen[r]; if(s){ if(b[0]>=s[0]-.001&&b[1]>=s[1]-.001&&b[2]<=s[2]+.001&&b[3]<=s[3]+.001) return; s[0]=Math.min(s[0],b[0]); s[1]=Math.min(s[1],b[1]); s[2]=Math.max(s[2],b[2]); s[3]=Math.max(s[3],b[3]); } else seen[r]=[...b]; const R=W.rooms[r]; if(R.ext&&!ext) for(const o of R.ext){ const c=clip(o.q); if(c&&Math.max(c[0],b[0])<Math.min(c[2],b[2])&&Math.max(c[1],b[1])<Math.min(c[3],b[3])){ ext=true; break; } }
    for(const p of R.port){ if(p.to===from) continue; if(!p.o){ go(p.to,b,dep+1,r); continue; } const d=p.o.door; const shut=d&&!d.see&&d.a<.012; 
      // very close to the opening: always pass
      const q=p.o.q,yy=p.o.ax==='y',du=(yy?cp.x:-cp.z)-p.o.u,dn=(yy?-cp.z:cp.x)-p.o.c; let nb; if(Math.abs(du)<p.o.w/2+.25&&Math.abs(dn)<.42&&cp.y>q[0].y-.4&&cp.y<q[0].y+3) nb=b; else { const c=clip(q); if(!c) continue; nb=[Math.max(c[0],b[0]),Math.max(c[1],b[1]),Math.min(c[2],b[2]),Math.min(c[3],b[3])]; if(nb[0]>=nb[2]||nb[1]>=nb[3]) continue; } if(shut){ vis.add(p.to); continue; } go(p.to,nb,dep+1,r); } };
  if(room) go(room,[-1,-1,1,1],0,null); W.ext=ext; return vis; }
export function showRooms(vis){ for(const r in W.rooms){ const v=vis.has(r); for(const m of W.rooms[r].meshes) m.visible=v&&!m.userData.off; } for(const o of W.dyn){ if(o.pv&&o.pv.o===undefined) o.pv.o=W.O.find(q=>q.door&&q.door.L.includes(o.pv))||null; const p=o.pv?.o; o.visible=!o.hidden&&(p?(vis.has(p.ra)||vis.has(p.rb)):vis.has(o.room)); } W.vis=vis; }
const _tp=new T.Vector3();
export function lightDyn(force){ for(const o of W.dyn){ if(!o.visible||(!o.dirty&&!force)) continue; o.updateWorldMatrix(true,false); _tp.setFromMatrixPosition(o.matrixWorld); if(o.pv){ _tp.y+=1.1; const a=o.rotation.y; _tp.x+=Math.cos(a)*.4; _tp.z-=Math.sin(a)*.4; } else _tp.y+=.05; let r=o.room; const p=o.pv?.o; if(p){ const s=roomAt(o.f,_tp.x,-_tp.z); if(s) r=s; } probe(r,_tp,o.uA,o); if(o.amb) for(const a of o.uA) a.addScalar(o.amb); o.dirty=false; } }
