import * as T from 'three';
import {pack} from './pack.js';
import {U,material,depthMat,FLATN,flat,tex} from './mat.js';
import {W,probe,roomAt,fz} from './world.js';
let P=null; const G={};
export async function loadChars(){ P=await pack('chars.bin'); return P; }
const A=(a,n,z=false)=>new T.BufferAttribute(a,n,z);
function partGeo(ch,k,I){ const id=ch+'.'+k; if(G[id]) return G[id]; const g=new T.BufferGeometry(); g.setAttribute('position',A(P.get(id+'.p'),3)); g.setAttribute('normal',A(P.get(id+'.n'),4,true)); g.setAttribute('uv',A(P.get(id+'.t'),2)); g.setAttribute('aJ',A(P.get(id+'.j'),4)); g.setAttribute('aW',A(P.get(id+'.w'),4,true)); g.setIndex(A(P.get(id+'.i'),1));
  if(I.m){ const m=new T.InterleavedBuffer(P.get(id+'.m'),12),q=new T.InterleavedBuffer(P.get(id+'.g'),12); for(let i=0;i<4;i++){ g.setAttribute('m'+i,new T.InterleavedBufferAttribute(m,3,i*3,true)); g.setAttribute('g'+i,new T.InterleavedBufferAttribute(q,3,i*3,true)); } }
  g.boundingSphere=new T.Sphere(new T.Vector3(0,1,0),2.2); return G[id]=g; }
const FACE=['skin','eye','teeth','tongue'];
const LOOK={ // part -> material recipe
  skin:{name:'skin',o:{c:'skin',n:'skin',def:['SKIN'],k:[1.1,.82,1,0]}}, eye:{name:'porc',o:{c:'eye',def:['EYE'],k:[.1,.35,1,0]}}, teeth:{name:'porc',o:{c:'teeth',k:[.1,.5,1,0],tint:[.66,.55,.36]}}, tongue:{name:'leat',o:{c:'tongue',k:[.5,.5,1,0],two:1}},
  gown:{name:'gown',o:{c:'fabg',n:'fab',def:['SHEEN'],k:[.6,1.1,1,0],tint:[.42,.44,.46]}}, gown_sl:'gown', gown_sr:'gown', apron:{name:'gown',o:{c:'fab',n:'fab',def:['SHEEN'],k:[1,1.05,1,0],tint:[.62,.58,.50]}}, bib:'apron', scarf:{name:'gown',o:{c:'fab',n:'fab',def:['SHEEN'],k:[1,1,1,0],tint:[.62,.60,.54]}}, tail0:'scarf', tail1:'scarf', hair:{name:'hair',o:{c:'hair',def:['HAIR'],k:[.2,.8,1,0],two:1}},
  pskin:{name:'pskin',o:{c:'pskin',def:['SKIN'],k:[.2,.9,1,0]}}, suit:{name:'suit',o:{c:'suit',n:'suit',def:['SHEEN']}}, shoes:{name:'shoes',o:{c:'shoes',k:[.2,.8,1,0]}}, peye:{name:'porc',o:{c:'eyeb',def:['EYE'],k:[.1,.3,1,0]}}, bandH:{name:'band',o:{c:'band',n:'band',def:['SHEEN']}}, band_l:'bandH', band_r:'bandH', phair:{name:'hair',o:{def:['HAIR'],two:1}}
};
const _q=new T.Quaternion(),_q2=new T.Quaternion(),_v=new T.Vector3(),_v2=new T.Vector3(),_e=new T.Euler(),_m=new T.Matrix4();
export class Char{
  static async make(ch,opt={}){ const c=new Char(); c.ch=ch; const M=c.M=P.m.ch[ch]; c.n=M.names.length; c.ix={}; M.names.forEach((b,i)=>c.ix[b]=i); c.pi=M.par.map(b=>b===null?-1:c.ix[b]); c.hd=M.head.map(h=>new T.Vector3(...h)); c.off=c.hd.map((h,i)=>c.pi[i]<0?h.clone():h.clone().sub(c.hd[c.pi[i]]));
    c.lq=c.hd.map(()=>new T.Quaternion()); c.wq=c.hd.map(()=>new T.Quaternion()); c.wp=c.hd.map(()=>new T.Vector3()); c.root=new T.Vector3(); c.buf=new Float32Array(168*4); c.uB={value:c.buf}; c.uMo={value:new T.Vector4()}; c.uA=Array.from({length:6},()=>new T.Vector3()); c.uGlow={value:1}; c.g=new T.Group(); c.g.rotation.order='YXZ'; c.hand={l:'relax',r:'relax'}; c.add={}; c.lay=[]; c.speed=1; c.room=null; c.f=1; c.vis=true; c.scale=1; c.parts={};
    for(const k in M.parts){ if(opt.skip?.includes(k)) continue; let L=LOOK[k]; if(typeof L==='string') L=LOOK[L]; if(typeof L==='string') L=LOOK[L]; let geo=partGeo(ch,k,M.parts[k]); if(opt.keep?.[k]){ const g2=new T.BufferGeometry(); for(const a in geo.attributes) g2.setAttribute(a,geo.attributes[a]); const I=geo.index.array,p=geo.attributes.position.array,o=[]; for(let q=0;q<I.length;q+=3){ let ok=true; for(let e=0;e<3;e++){ const v=I[q+e]*3; if(!opt.keep[k](p[v],p[v+1],p[v+2])) ok=false; } if(ok) o.push(I[q],I[q+1],I[q+2]); } g2.setIndex(o); g2.boundingSphere=geo.boundingSphere; geo=g2; } const mo=M.parts[k].m; const uni={uB:c.uB,uA:{value:c.uA},uGlow:c.uGlow}; if(mo){ uni.uMo=c.uMo; uni.uMs={value:mo}; }
      const o={...L.o,uni:{...uni},def:[...(L.o.def||[]),...(mo?['MORPH']:[])]}; let nm=L.name; const R={gown:'fab',pskin:'fab',suit:'suit',shoes:'leat',band:'fab',hair:'fab',skin:'skin'}[nm]||nm; const rt=await tex(R+'_r.webp',{scale:.5}).catch(()=>flat(255,170,0)); o.r=nm==='hair'?flat(255,120,0):rt; o.c=opt.tex?.[k]||o.c||nm; o.n=(opt.tex?.[k]?'fab':o.n)||(['porc','leat','fab','fabw'].includes(nm)?nm:'fab'); if(opt.tint?.[k]) o.tint=opt.tint[k];
      const mt=await material(nm,'CHAR',0,o); if(nm==='hair'){ mt.alphaToCoverage=true; mt.transparent=false; }
      const me=new T.Mesh(geo,mt); me.frustumCulled=false; me.userData={cast:true}; me.dm=depthMat({CHAR:1,...(mo?{MORPH:1}:{}),...(nm==='hair'?{HAIR:1}:{})},{uB:c.uB,...(mo?{uMo:c.uMo,uMs:{value:mo}}:{}),tC:mt.uniforms.tC}); me.renderOrder=nm==='hair'?2:0; c.g.add(me); c.parts[k]=me; }
    c.play(opt.clip||'idle'); c.sph=[]; W.scene.add(c.g); Char.all.add(c); return c; }
  // --- clip layers with cross fading
  play(k,{fade=.25,rate=1,t=0,loop,hold=true,sync=false}={}){ const C=P.m.cl[k]; if(!C) throw Error('clip '+k); const cur=this.lay[this.lay.length-1]; if(cur&&cur.k===k&&loop===undefined&&t===0){ cur.rate=rate; return cur; } const L={k,C,q:P.get('q.'+k),r:P.get('r.'+k),t:sync&&cur?cur.t/cur.C.n*C.n:t*C.fps,rate,w:this.lay.length&&fade>0?0:1,fade,loop:loop??C.loop}; if(L.w===1) this.lay=[]; this.lay.push(L); return L; }
  get clip(){ return this.lay[this.lay.length-1]?.k; }
  pose(dt){ // evaluate
    const N=this.n,lq=this.lq; const L=this.lay; for(const l of L){ l.t+=dt*l.C.fps*l.rate; if(l.loop){ const n=l.C.n; l.t=((l.t%n)+n)%n; } else l.t=Math.max(0,Math.min(l.C.n-1,l.t)); if(l.w<1) l.w=Math.min(1,l.w+dt/Math.max(l.fade,.001)); }
    while(L.length>1&&L[L.length-1].w>=1) L.shift(); if(L.length>4) L.shift();
    for(let i=0;i<N;i++) lq[i].identity(); this.root.set(0,0,0); let first=true;
    for(const l of L){ const n=l.C.n,B=l.C.b.length,i0=Math.floor(l.t)%n,i1=l.loop?(i0+1)%n:Math.min(n-1,i0+1),a=l.t-Math.floor(l.t),w=first?1:l.w*l.w*(3-2*l.w),q=l.q; const done=first?null:this._d??=new Uint8Array(80); if(done) done.fill(0);
      for(let b=0;b<B;b++){ const bi=this.ix[l.C.b[b]]; if(bi===undefined) continue; const o0=(i0*B+b)*4,o1=(i1*B+b)*4; let s=q[o0]*q[o1]+q[o0+1]*q[o1+1]+q[o0+2]*q[o1+2]+q[o0+3]*q[o1+3]<0?-1:1; _q.set(q[o0]*(1-a)+s*q[o1]*a,q[o0+1]*(1-a)+s*q[o1+1]*a,q[o0+2]*(1-a)+s*q[o1+2]*a,q[o0+3]*(1-a)+s*q[o1+3]*a).normalize(); if(first) lq[bi].copy(_q); else { lq[bi].slerp(_q,w); done[bi]=1; } }
      if(!first){ _q2.identity(); for(let i=0;i<N;i++) if(!done[i]) lq[i].slerp(_q2,w); }
      const r=l.r; _v.set(r[i0*3]*(1-a)+r[i1*3]*a,r[i0*3+1]*(1-a)+r[i1*3+1]*a,r[i0*3+2]*(1-a)+r[i1*3+2]*a); this.root.lerp(_v,w); first=false; }
    for(const s of 'lr'){ const h=this.hand[s]&&P.m.hand[this.hand[s]]; if(h&&!(L[L.length-1].C.n===1&&P.m.cl[L[L.length-1].k].b.includes('index_01_'+s))) for(const b in h) if(b.endsWith(s)&&this.ix[b]!==undefined){ _q.set(...h[b]); lq[this.ix[b]].copy(_q); } }
    for(const b in this.add){ const i=this.ix[b]; if(i!==undefined) lq[i].premultiply(this.add[b]); }
    if(this.on) this.on(this); this.fk(); }
  fk(){ const {n,pi,lq,wq,wp,off,hd,buf}=this; for(let i=0;i<n;i++){ const p=pi[i]; if(p<0){ wq[i].copy(lq[i]); wp[i].copy(hd[i]).add(this.root); } else { wq[i].multiplyQuaternions(wq[p],lq[i]); wp[i].copy(off[i]).applyQuaternion(wq[p]).add(wp[p]); }
      const q=wq[i],x=q.x,y=q.y,z=q.z,w=q.w,h=hd[i]; const a=1-2*(y*y+z*z),b=2*(x*y-z*w),c=2*(x*z+y*w),d=2*(x*y+z*w),e=1-2*(x*x+z*z),f=2*(y*z-x*w),g=2*(x*z-y*w),k=2*(y*z+x*w),l=1-2*(x*x+y*y),o=i*12; buf[o]=a; buf[o+1]=b; buf[o+2]=c; buf[o+3]=wp[i].x-(a*h.x+b*h.y+c*h.z); buf[o+4]=d; buf[o+5]=e; buf[o+6]=f; buf[o+7]=wp[i].y-(d*h.x+e*h.y+f*h.z)-this.M.floor; buf[o+8]=g; buf[o+9]=k; buf[o+10]=l; buf[o+11]=wp[i].z-(g*h.x+k*h.y+l*h.z); } }
  bone(b,out,local){ const i=this.ix[b]; out.copy(local||_v2.set(0,0,0)); if(local) out.sub(this.hd[i]).applyQuaternion(this.wq[i]); out.add(this.wp[i]); out.y-=this.M.floor; return out.applyMatrix4(this.g.matrixWorld); }
  eyes(out){ return this.bone('head',out,_v2.set(0,this.M.el[1],this.M.el[2]+.02)); }
  // extra rotation helpers; axes in model space (y up, facing +z)
  bend(b,x,y=0,z=0){ (this.add[b]??=new T.Quaternion()).setFromEuler(_e.set(x,y,z,'YXZ')); }
  setPos(x,y,z,yaw){ this.g.position.set(x,y,z); if(yaw!==undefined) this.g.rotation.y=yaw; }
  look(tx,ty,tz,k=1,max=1.2){ // additive head aim towards a world point
    this.g.updateWorldMatrix(true,false); this.eyes(_v); const dx=tx-_v.x,dy=ty-_v.y,dz=tz-_v.z; let yaw=Math.atan2(dx,dz)-this.g.rotation.y; yaw=Math.atan2(Math.sin(yaw),Math.cos(yaw)); const pit=-Math.atan2(dy,Math.hypot(dx,dz)); yaw=Math.max(-max,Math.min(max,yaw))*k; const p=Math.max(-.9,Math.min(.9,pit))*k; this._ly=yaw; this._lp=p; this.bend('neck_01',p*.4,yaw*.4,0); this.bend('head',p*.6,yaw*.6,this.tilt||0); }
  update(dt){ this.g.visible=this.vis; if(!this.vis) return; this.pose(dt); this.g.updateMatrixWorld(true); const x=this.g.position.x,y=-this.g.position.z; if(!this.fixRoom){ const r=roomAt(this.f,x,y); if(r) this.room=r; } { _v.copy(this.g.position); _v.y+=1.1; probe(this.room,_v,this.uA,this); if(this.amb) for(const a of this.uA) a.addScalar(this.amb); } }
  spheres(){ const o=[]; const add=(b,r)=>{ const i=this.ix[b]; const v=this.wp[i].clone(); v.y-=this.M.floor; v.applyMatrix4(this.g.matrixWorld); o.push([v,r]); }; add('pelvis',.17); add('spine_03',.17); add('foot_l',.085); add('foot_r',.085); add('calf_l',.08); add('calf_r',.08); return o; }
  dispose(){ W.scene.remove(this.g); Char.all.delete(this); }
}
Char.all=new Set();
