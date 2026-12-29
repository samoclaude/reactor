import * as T from 'three';
import {W,fz,roomAt,collide,sd,ray2,los,path,setDoor} from './world.js';
import {Char} from './char.js'; import * as A from './audio.js'; import {P} from './player.js';
export const N={st:'off',x:0,y:0,f:2,yaw:0,path:null,pi:0,t:0,spd:0,tg:null,c:null,hear:1,hum:null,home:[],pt:0,alert:0,last:null,on:{},lt:0,step:0,sus:0,grace:0,room:''};
export async function make(){ N.c=await Char.make('nanny',{clip:'idle'}); N.c.vis=false; N.c.uGlow.value=1; return N.c; }
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export function put(f,x,y,yaw){ N.f=f; N.x=x; N.y=y; if(yaw!==undefined) N.yaw=yaw; N.path=null; N.c.f=f; sync(); }
export function sync(){ N.c.setPos(N.x,fz(N.f)+(N.yo||0),-N.y,Math.PI-N.yaw); N.c.f=N.f; N.room=roomAt(N.f,N.x,N.y)||N.room; N.c.room=N.room; }
export const pos=(h=1.45)=>()=>[N.x,fz(N.f)+h,-N.y];
export function show(on=true){ N.c.vis=on; N.c.g.visible=on; }
export function state(s,o={}){ if(N.st===s&&!o.force) return; const was=N.st; N.st=s; N.t=0; Object.assign(N,o.set||{}); if(s==='off'){ show(false); hum(0); N.path=null; } else if(s!=='script') show(true); N.on[s]?.(was); }
export function hum(v,t=.8){ if(v>0){ if(!N.humH||N.humH.end) N.humH=A.play('hum',{loop:true,v:0,pos:pos(1.5),ref:2.2,roll:.92,wet:.8,vary:0}); A.gain(N.humH,v*2.1,t); } else if(N.humH){ A.gain(N.humH,0,t); } }
function go(x,y,lock=true){ const p=path(N.f,N.x,N.y,x,y,lock); if(!p) return false; N.path=p; N.pi=1; N.goal=[x,y]; return true; }
export function hearAt(x,y,f,lv,kind){ // loudness is a radius in metres
  if(N.st==='off'||N.st==='script'||N.grace>0||f!==N.f) return; let d=Math.hypot(x-N.x,y-N.y); if(!los(f,x,y,N.x,N.y)) d*=1.55; const r=lv*N.hear; if(d>r) return; const s=1-d/r; N.last=[x+(Math.random()-.5)*(1-s)*2.2,y+(Math.random()-.5)*(1-s)*2.2]; N.lt=0; N.sus+=.35+s*.9; 
  if(N.st==='chase'){ N.t=0; go(...N.last)||0; return; } if(N.sus>1.55||(kind==='step'&&lv>12&&s>.25)||d<1.6&&lv>4){ chase(); return; } if(N.st!=='invest'||N.t>1.2) invest(...N.last); }
export function invest(x,y){ state('invest',{force:true}); hum(0,.25); N.wait=.9+Math.random()*.7; N.tg=[x,y]; }
export function chase(){ if(N.st==='chase') return; state('chase'); hum(0,.1); N.on.scream?.(); }
export function patrol(pts){ if(pts) N.home=pts; state('patrol',{force:true}); N.path=null; N.pt=nearest(); }
function nearest(){ let b=0,bd=1e9; N.home.forEach((q,i)=>{ const d=Math.hypot(q[0]-N.x,q[1]-N.y)*(i===N.pt?1.5:1); if(d<bd){ bd=d; b=i; } }); return b; }
const seg=[0,0,0,0];
function walk(dt,sp,cl){ // follow the path, open doors on the way
  if(!N.path||N.pi>=N.path.length){ N.spd*=Math.exp(-dt*8); return true; } const [tx,ty]=N.path[N.pi]; let dx=tx-N.x,dy=ty-N.y,l=Math.hypot(dx,dy); if(l<.22){ N.pi++; return N.pi>=N.path.length; } dx/=l; dy/=l;
  for(const k in W.doors){ const D=W.doors[k]; if(D.f!==N.f) continue; const ex=D.cx-N.x,ey=D.cy-N.y,e=Math.hypot(ex,ey); if(e<1.15&&ex*dx+ey*dy>-.1&&D.ta<.9&&!D.locked){ const inPath=N.path.slice(Math.max(0,N.pi-1),N.pi+2).some(q=>{ return true; }); const along=D.o.ax==='y'?Math.abs(ex)<.75&&Math.abs(dy)>.35:Math.abs(ey)<.75&&Math.abs(dx)>.35; if(along){ setDoor(D,D.max*.93,N.st==='chase'?5.5:1.5); N.on.door?.(D,N.st==='chase'); N.hold=N.st==='chase'?.12:.75; } } }
  if(N.hold>0){ N.hold-=dt; sp*=.05; }
  const ty_=Math.atan2(dx,dy); const e=wrap(ty_-N.yaw); N.yaw+=e*Math.min(1,dt*(N.st==='chase'?9:3.6)); const k=Math.max(.15,Math.cos(Math.min(1.5,Math.abs(e)))); N.spd+=(sp*k-N.spd)*Math.min(1,dt*5); N.x+=dx*N.spd*dt; N.y+=dy*N.spd*dt; if(sd(N.f,N.x,N.y)<.12){ const q=collide(N.f,N.x,N.y,.16,{nodoor:true}); N.x=q[0]; N.y=q[1]; }
  N.step+=N.spd*dt; const sl=N.st==='chase'?1.0:.52; if(N.step>sl){ N.step=0; N.on.step?.(N.st==='chase'); }
  if(cl){ const c=N.c; const C=c.lay[c.lay.length-1]; const base=C?.C.sp||.5; c.play(cl,{fade:.3}).rate=Math.max(.35,N.spd/Math.max(.2,(cl===C?.k?base:.5))); }
  return false; }
export function update(dt){
  const c=N.c; if(N.st==='off') return; N.t+=dt; N.lt+=dt; N.grace=Math.max(0,N.grace-dt); N.sus=Math.max(0,N.sus-dt*.16); const pd=P.f===N.f?Math.hypot(P.x-N.x,P.y-N.y):99; N.pd=pd;
  if(N.st==='script'){ if(N.fn) N.fn(dt); if(N.spath){ if(walk(dt,N.sspd||.7,N.sclip||'walk')){ N.spath=false; const f=N.arrive; N.arrive=null; f?.(); } } }
  else {
    // the breathing of a hidden player is audible up close
    if(pd<2.3&&N.grace<=0&&N.st!=='chase'){ const b=P.breathLoud; if(b>0&&pd<.55+b*1.9&&los(N.f,N.x,N.y,P.x,P.y)){ N.br=(N.br||0)+dt*(b*1.5+.35); if(N.br>1.7){ N.br=0; P.hide?N.on.found?.():chase(); } } } else N.br=Math.max(0,(N.br||0)-dt*.6);
    if(N.st==='patrol'){ if(!N.path){ N.pw=(N.pw??0)-dt; if(N.pw<=0&&N.home.length){ N.pt=(N.pt+(Math.random()<.86?1:N.home.length-1))%N.home.length; const h=N.home[N.pt]; if(!go(h[0],h[1])) N.pw=1; N.lst=4+Math.random()*7; } else c.play('idle',{fade:.5}); }
      else { N.lst-=dt; if(N.lst<0){ hum(0,.35); N.spd*=Math.exp(-dt*6); c.play('idle',{fade:.5}); c.tilt=.5*Math.min(1,-N.lst); if(N.lst<-2.6-Math.random()*.4){ N.lst=6+Math.random()*9; c.tilt=0; } } else { hum(.55,1.2); c.tilt=0; if(walk(dt,.62*(N.pspd||1),'walk')){ N.path=null; N.pw=1.5+Math.random()*3; } } } if(N.path===null&&N.pw>0) hum(.4,1); }
    else if(N.st==='invest'){ if(N.t<N.wait){ N.spd*=Math.exp(-dt*7); c.play('idle',{fade:.35}); c.tilt=.42; const a=Math.atan2(N.tg[0]-N.x,N.tg[1]-N.y); N.yaw+=wrap(a-N.yaw)*Math.min(1,dt*2.4); } else { c.tilt=.18; if(!N.path&&!N.arr){ if(!go(...N.tg)){ N.arr=0; } } if(N.path){ if(walk(dt,.98,'stag')){ N.path=null; N.arr=.01; } } else { N.arr=(N.arr||0)+dt; c.play('idle',{fade:.4}); c.tilt=.5*Math.sin(N.arr*1.2); if(N.arr>3.6){ N.arr=0; c.tilt=0; search(); } } } }
    else if(N.st==='search'){ if(!N.path){ N.sw=(N.sw||0)-dt; c.play('idle',{fade:.4}); c.tilt=.35; if(N.sw<=0){ if(N.sn--<=0){ c.tilt=0; patrol(); } else { for(let i=0;i<6;i++){ const a=Math.random()*6.28,r=1.5+Math.random()*3.5; const x=N.last[0]+Math.sin(a)*r,y=N.last[1]+Math.cos(a)*r; if(sd(N.f,x,y)>.3&&go(x,y)) break; } } } } else if(walk(dt,.85,'stag')){ N.path=null; N.sw=1.4+Math.random()*1.4; } }
    else if(N.st==='chase'){ c.tilt=0; N.rp=(N.rp||0)-dt; const known=N.lt<1.0||pd<1.9&&(P.still<.6||P.breathLoud>.3); if(known&&P.f===N.f){ N.last=[P.x,P.y]; } if(N.rp<=0){ N.rp=.22; if(!go(...N.last)&&N.pd>3){ N.t=9; } } const end=walk(dt,N.cspd||3.45,pd<2.6?'zom8':'run'); if(N.c.clip==='zom8') N.c.lay[N.c.lay.length-1].rate=2.6; if(end||!N.path){ if(N.lt>1.2&&pd>1.0){ N.path=null; N.sn=3; N.sw=1.2; state('search'); N.on.lost?.(); } } if(N.t>.45&&pd<.95&&!P.hide&&(P.still<.45||P.breathLoud>.1||pd<.5)) N.on.catch?.(); if(P.f!==N.f&&N.t>1.5){ N.on.floor?.(); } }
    if((N.st==='patrol'||N.st==='invest'||N.st==='search')&&pd<.52&&!P.hide&&N.grace<=0){ N.on.touch?.(); }
  }
  // head: she turns towards what she hears
  if(!N.nolook){ if(N.lookAt){ const [x,y,z]=typeof N.lookAt==='function'?N.lookAt():N.lookAt; c.look(x,y,z,N.lookK??1,1.35); } else if((N.st==='invest'||N.st==='chase')&&N.last){ c.look(N.last[0],fz(N.f)+1.4,-N.last[1],.8,1.2); } else { c.bend('neck_01',.05,0,0); c.bend('head',-.12,Math.sin(N.t*.4)*.10,c.tilt||0); } }
  const m=c.uMo.value,g=N.mo||(N.st==='chase'?[0,1,.75,0]:[0,.15,0,.12]); const k=1-Math.exp(-dt*(N.moK||9)); m.x+=(g[0]-m.x)*k; m.y+=(g[1]-m.y)*k; m.z+=(g[2]-m.z)*k; m.w+=(g[3]-m.w)*k; if(!N.mo){ N.bl=(N.bl??3)-dt; if(N.bl<.12) m.x=1; if(N.bl<0) N.bl=2+Math.random()*5; }
  if(!N.free) sync(); }
export function search(n=3){ N.sn=n; N.sw=.4; if(!N.last) N.last=[N.x,N.y]; state('search',{force:true}); N.path=null; }
export function goTo(x,y,sp=.7,clip='walk',lock=false){ return new Promise(r=>{ if(!go(x,y,lock)){ r(false); return; } N.spath=true; N.sspd=sp; N.sclip=clip; N.arrive=()=>r(true); }); }
