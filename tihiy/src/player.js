import * as T from 'three';
import {W,fz,roomAt,collide,ground,sd,ray2,los} from './world.js';
import {U} from './mat.js';
import * as A from './audio.js';
export const K={}; // keys
export const P={x:17,y:1.1,z:0,f:1,yaw:0,pit:0,ty:0,tp:0,vx:0,vy:0,eye:1.62,crouch:false,run:false,stam:1,hold:false,air:1,still:0,noise:0,step:0,foot:0,bat:78,nb:1,torch:true,hasTorch:true,night:false,lock:0,look:1,hide:null,room:'hall',rx:0,ry:0,rz:0,shake:0,kick:[0,0,0],fov:62,tfov:62,bob:0,breathT:0,dead:false,tf:1,fl:{yaw:0,pit:0,vy:0,vp:0},cam:null,swap:0,floorEye:null,sit:false,scripted:null,breathLoud:0};
const tmp=new T.Vector3(),d=new T.Vector3(),r=new T.Vector3(),up=new T.Vector3();
const R2=Math.PI/180;
export const fwd=(yaw=P.yaw)=>[Math.sin(yaw),Math.cos(yaw)];
let mx=0,my=0; export function mouse(x,y){ mx+=x; my+=y; }
const n1=t=>Math.sin(t*1.7)+.55*Math.sin(t*2.9+1.3)+.3*Math.sin(t*5.3+.7);
export const FLOORSND={fchk:'tile',ftile:'tile',fconc:'conc',flino:'lino',fparq:'wood',fplank:'wood'};
export const glass=[]; // {f,x,y,r}
export function update(dt,on){ // on.step(kind,loud)  on.noise(level)
  const p=P; p.time=(p.time||0)+dt;
  if(p.lock<=0&&p.look>0){ const s=.0021*(on.sens||1)*(p.fov/62); p.ty+=mx*s*p.look; p.tp-=my*s*p.look; } mx=my=0;
  p.tp=Math.max(-1.42,Math.min(1.42,p.tp)); if(p.hide){ const h=p.hide,c=h.yaw; let e=p.ty-c; e=Math.atan2(Math.sin(e),Math.cos(e)); e=Math.max(-.62,Math.min(.62,e)); p.ty=c+e; p.tp=Math.max(-.35,Math.min(.35,p.tp)); }
  const k=1-Math.exp(-dt*26); p.yaw+=(p.ty-p.yaw)*k; p.pit+=(p.tp-p.pit)*k;
  let ix=0,iy=0; if(p.lock<=0&&!p.hide&&!p.sit){ ix=(K.KeyD||K.ArrowRight?1:0)-(K.KeyA||K.ArrowLeft?1:0); iy=(K.KeyW||K.ArrowUp?1:0)-(K.KeyS||K.ArrowDown?1:0); if(p.auto){ ix=p.auto[0]; iy=p.auto[1]; } }
  const mv=ix||iy; const l=Math.hypot(ix,iy)||1; p.crouch=(p.forceCrouch||K.KeyC||K.ControlLeft)&&p.lock<=0||p.keepCrouch; const wantRun=(K.ShiftLeft||K.ShiftRight||p.autoRun)&&iy>0&&!p.crouch&&!p.noRun; p.run=wantRun&&p.stam>.02&&mv; p.stam=Math.max(0,Math.min(1,p.stam+(p.run?-dt/7.5*(p.stamK??1):dt/(mv?9:5.5)))); if(p.stam<=.02) p.tired=1.6; if(p.tired>0){ p.tired-=dt; p.run=false; }
  const v=(p.crouch?.92:p.run?3.9:1.9)*(p.slow??1); const [fx,fy]=fwd(); const wx=(fx*iy+fy*ix)/l*v*(mv?1:0),wy=(fy*iy-fx*ix)/l*v*(mv?1:0); const a=1-Math.exp(-dt*(mv?9:12)); p.vx+=(wx-p.vx)*a; p.vy+=(wy-p.vy)*a;
  const sp=Math.hypot(p.vx,p.vy); if(!p.hide&&!p.scripted){ let nx=p.x+p.vx*dt,ny=p.y+p.vy*dt; const st=W.rooms[p.room]?.stair; const q=collide(p.f,nx,ny,.25,{push:true}); nx=q[0]; ny=q[1]; if(sd(p.f,nx,ny)<-.05&&!st){ nx=p.x; ny=p.y; } const od=Math.hypot(nx-p.x,ny-p.y); p.x=nx; p.y=ny; const g=ground(p.f,p.x,p.y,p.z); p.f=g[1]; const dz=g[0]-p.z; p.z+=dz*(1-Math.exp(-dt*(Math.abs(dz)>.5?20:14))); if(Math.abs(dz)<.001) p.z=g[0];
    p.step+=od; const sl=p.crouch?.62:p.run?1.12:.76; if(p.step>sl&&sp>.3){ p.step=0; p.foot^=1; const R=W.rooms[p.room]; let kind=FLOORSND[R?.fl]||'conc',lv=p.crouch?1.3:p.run?15:5.2; for(const z of glass) if(z.f===p.f&&Math.hypot(z.x-p.x,z.y-p.y)<z.r){ kind='glass'; lv=p.crouch?3.2:p.run?17:9.5; } if(kind==='wood') lv*=1.12; on.step(kind,p.crouch?.28:p.run?1:.55); on.noise(lv,'step'); p.kick[0]+=(p.run?.012:.004)*(p.foot?1:-1); }
    p.still=sp<.12?p.still+dt:0; }
  const nr=roomAt(p.f,p.x,p.y); if(nr) p.room=nr;
  // breath
  p.hold=!!K.Space&&p.lock<=0&&p.air>0&&!(p.gasp>0); if(p.hold){ p.air=Math.max(0,p.air-dt/9); if(p.air<=0){ p.gasp=2.2; on.gasp(); } } else p.air=Math.min(1,p.air+dt/7); if(p.gasp>0) p.gasp-=dt; const ex=1-p.stam; p.breathLoud=p.hold?0:Math.max(p.gasp>0?1:0,ex>.35?ex:.12);
  // eye
  const te=p.floorEye??(p.hide?1.52:p.sit?1.12:p.crouch?1.02:1.62); p.eye+=(te-p.eye)*(1-Math.exp(-dt*(p.eyeK||9))); const w=sp/1.9; p.bobA=(p.bobA||0)+((Math.min(1.5,w))-(p.bobA||0))*(1-Math.exp(-dt*7)); const ph=(p.step/(p.crouch?.62:p.run?1.12:.76)+p.foot)*Math.PI; const by=-Math.abs(Math.sin(ph))*.026*p.bobA,bx=Math.sin(ph)*.013*p.bobA;
  const t=p.time,h=(p.sway??1)*(.0030+.0035*ex+.002*w); p.rx=n1(t*.83)*h+by*.25; p.ry=n1(t*.71+9)*h*1.1+bx*.35; p.rz=n1(t*.47+4)*h*.8+bx*.55+(-ix)*.006*Math.min(1,w);
  p.shake=Math.max(0,p.shake-dt*(p.shakeD??1.6)); const s=p.shake*p.shake; const q=()=>(Math.random()*2-1)*s; p.rx+=q()*.055; p.ry+=q()*.055; p.rz+=q()*.07; for(let i=0;i<3;i++) p.kick[i]*=Math.exp(-dt*8);
  p.fov+=(p.tfov+(p.run?3.5:0)-p.fov)*(1-Math.exp(-dt*5));
  p.swap=Math.max(0,p.swap-dt);
  const c=p.cam; if(p.camOver){ p.camOver(c,dt,p); c.fov=p.fov; c.updateProjectionMatrix(); } else { c.position.set(p.x+fy*bx,p.z+p.eye+by+(p.hold?0:Math.sin(t*(1.5+ex*3.4))*.0035*(1+ex*2.5)),-(p.y-fx*bx)); c.rotation.set(p.pit+p.rx+p.kick[0],-(p.yaw+p.ry+p.kick[1]),p.rz+p.kick[2],'YXZ'); if(p.roll) c.rotation.z+=p.roll; if(Math.abs(c.fov-p.fov)>.02){ c.fov=p.fov; } c.updateProjectionMatrix(); } c.updateMatrixWorld(true);
  // torch follows the hand with a little lag
  const F=p.fl; const kk=130,dm=17; const ey=p.yaw+n1(t*.61+2)*.010*(1+w)+bx*1.1,ep=p.pit+n1(t*.53+7)*.008*(1+w)-.02+by*.6; F.vy+=((ey-F.yaw)*kk-F.vy*dm)*Math.min(dt,.03); F.vp+=((ep-F.pit)*kk-F.vp*dm)*Math.min(dt,.03); F.yaw+=F.vy*Math.min(dt,.03); F.pit+=F.vp*Math.min(dt,.03); if(Math.abs(F.yaw-p.yaw)>1.2) F.yaw=p.yaw; }
const TC=new T.Color(1,.91,.78);
export function light(v){ // torch + its first bounce
  const p=P,F=p.fl; const on=p.torch&&p.hasTorch&&p.tf>0&&!p.night; const c=p.cam; r.set(1,0,0).applyQuaternion(c.quaternion); up.set(0,1,0).applyQuaternion(c.quaternion); tmp.copy(c.position).addScaledVector(r,.15).addScaledVector(up,-.13); if(p.torchOver){ p.torchOver(tmp,d); } else { const cp=Math.cos(F.pit); d.set(Math.sin(F.yaw)*cp,Math.sin(F.pit),-Math.cos(F.yaw)*cp); }
  const k=on?3.5*p.tf:0; v.torch(tmp,d,TC,k); if(on){ const h2=Math.hypot(d.x,d.z); let L=h2>.02?ray2(p.f,tmp.x,-tmp.z,d.x/h2,-d.z/h2,14)/h2:99; const R=W.rooms[p.room]; const fl=p.z,ce=fz(p.f)+(R?.h||3); if(d.y<-.02) L=Math.min(L,(tmp.y-fl)/-d.y); if(d.y>.02) L=Math.min(L,(ce-tmp.y)/d.y); if(p.hitChar!==undefined) L=Math.min(L,p.hitChar); L=Math.max(.1,L-.18); U.uBp.value.copy(tmp).addScaledVector(d,L); const b=k*.047/(1+L*.42); U.uBc.value.set(b,b*.86,b*.70); } else U.uBc.value.set(0,0,0);
  const ir=p.night?.42:0; U.uIr.value+=(ir-U.uIr.value)*.35; if(!p.night&&U.uIr.value<.01) U.uIr.value=0; v.night=p.night?1:0; }
export function face(x,y,h,t=.0){ // aim the view at a point
  const dx=x-P.x,dy=y-P.y; const a=Math.atan2(dx,dy); let e=a-P.ty; e=Math.atan2(Math.sin(e),Math.cos(e)); P.ty+=e; P.tp=Math.atan2(h-(P.z+P.eye),Math.hypot(dx,dy)); if(!t){ P.yaw=P.ty; P.pit=P.tp; P.fl.yaw=P.ty; P.fl.pit=P.tp; } }
