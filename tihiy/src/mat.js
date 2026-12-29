import * as T from 'three';
import {image} from './pack.js';
const V3=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), V4=()=>new T.Vector4();
export const Q={tex:1,nt:1,sh:2048,msaa:4,vol:1,lite:0,name:'high'};
// ---------------------------------------------------------------- shared uniforms
const black=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1); black.needsUpdate=true;
export const U={
  uTime:{value:0},uCam:{value:V3()},uFp:{value:V3()},uFd:{value:V3(0,0,-1)},uFc:{value:V3()},uFa:{value:new T.Vector2(.86,.80)},uFm:{value:new T.Matrix4()},tFs:{value:null},
  uBp:{value:V3()},uBc:{value:V3()},uIr:{value:0},uMoon:{value:V3(1,1,1)},uSph:{value:Array.from({length:12},V4)},uSn:{value:0},
  uLp:{value:Array.from({length:4},V4)},uLk:{value:Array.from({length:4},()=>V3())},uWd:{value:V3(0,0,1)},tGr:{value:black},uAmb:{value:V3(.0002,.00024,.0003)},uFog:{value:V3()},uShR:{value:1.4/2048}
};
export const FLR=[0,1,2].map(()=>({uLamp:{value:Array.from({length:6},()=>V3())},tL0:{value:black},tL1:{value:black},tL2:{value:black}}));
const VS=`
varying vec3 vW,vN; varying vec2 vUv;
#ifdef ARCH
attribute vec2 aL; varying vec2 vL;
#endif
#ifdef PROP
attribute vec4 aC,aE0,aE1; varying vec4 vC,vE0,vE1;
#endif
#ifdef DYN
attribute vec4 aC; varying vec4 vC;
#endif
#ifdef CHAR
attribute vec4 aJ,aW; uniform vec4 uB[168]; 
#ifdef MORPH
attribute vec3 m0,m1,m2,m3,g0,g1,g2,g3; uniform vec4 uMo; uniform float uMs;
#endif
#endif
void main(){
  vec3 p=position,n=normal; vUv=uv;
#ifdef ARCH
  vL=aL;
#endif
#ifdef PROP
  vC=vec4(aC.rgb*3.,aC.a*3.); vE0=aE0; vE1=aE1;
#endif
#ifdef DYN
  vC=vec4(aC.rgb*3.,aC.a*3.);
#endif
#ifdef CHAR
#ifdef MORPH
  p+=(m0*uMo.x+m1*uMo.y+m2*uMo.z+m3*uMo.w)*uMs; n=normalize(n+(g0*uMo.x+g1*uMo.y+g2*uMo.z+g3*uMo.w)*2.016);
#endif
  ivec4 j=ivec4(aJ+.5)*3; vec4 r0=uB[j.x]*aW.x+uB[j.y]*aW.y+uB[j.z]*aW.z+uB[j.w]*aW.w, r1=uB[j.x+1]*aW.x+uB[j.y+1]*aW.y+uB[j.z+1]*aW.z+uB[j.w+1]*aW.w, r2=uB[j.x+2]*aW.x+uB[j.y+2]*aW.y+uB[j.z+2]*aW.z+uB[j.w+2]*aW.w;
  vec4 q=vec4(p,1.); p=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); n=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
#endif
#ifdef STATIC
  vW=p; vN=n;
#else
  vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*n);
#endif
  gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);
}`;
const LIGHT=`
uniform float uTime; uniform vec3 uCam,uFp,uFd,uFc,uBp,uBc,uMoon,uAmb,uFog,uWd; uniform vec2 uFa; uniform mat4 uFm; uniform sampler2DShadow tFs; uniform float uIr,uShR; uniform vec4 uSph[12]; uniform int uSn; uniform vec4 uLp[4]; uniform vec3 uLk[4]; uniform sampler2D tGr;
#define ATT(d2) (1./(1.1+(d2)*.62))
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float cookie(float c,vec3 ld){ // brightness profile of a real torch: hot spot, spill, faint rings
  float a=acos(clamp(c,-1.,1.))/acos(uFa.y); float h=exp(-a*a*9.)*1.15+exp(-a*a*2.2)*.42+.12*smoothstep(1.,.80,a); h+=.035*smoothstep(.05,.0,abs(a-.52))+.03*smoothstep(.06,0.,abs(a-.80)); return h*smoothstep(1.02,.93,a); }
float shF(vec3 w,vec3 n,float nl){
  vec4 q=uFm*vec4(w+n*(.010+.022*(1.-nl)),1.); if(q.w<=0.) return 0.; vec3 s=q.xyz/q.w*.5+.5; if(s.x<0.||s.y<0.||s.x>1.||s.y>1.) return 0.; s.z-=.00004;
  float r=ign(gl_FragCoord.xy)*6.2832,k=0.; vec2 e=vec2(cos(r),sin(r))*uShR; 
#ifdef LITE
  e*=1.5; k=textureLod(tFs,vec3(s.xy+e,s.z),0.)+textureLod(tFs,vec3(s.xy-e,s.z),0.)+textureLod(tFs,vec3(s.xy+vec2(-e.y,e.x)*.6,s.z),0.); return k*.3333;
#else
  for(int i=0;i<8;i++){ float f=sqrt((float(i)+.5)/8.); k+=textureLod(tFs,vec3(s.xy+e*f*1.8,s.z),0.); e=mat2(-.7374,.6755,-.6755,-.7374)*e; } return k*.125;
#endif
}
float D_(float a,float h){ float q=h*h*(a*a-1.)+1.; return a*a/(3.14159*q*q); }
float V_(float a,float v,float l){ float k=a*.5; return .25/((v*(1.-k)+k)*(l*(1.-k)+k)); }
vec3 spec(vec3 N,vec3 V,vec3 L,float r,vec3 f0){ vec3 H=normalize(V+L); float a=max(r*r,.0036),nh=max(dot(N,H),0.),nv=max(dot(N,V),.03),nl=max(dot(N,L),0.),vh=max(dot(V,H),0.); return (f0+(1.-f0)*pow(1.-vh,5.))*D_(a,nh)*V_(a,nv,nl)*nl; }
`;
const FS=`
uniform sampler2D tC,tN,tR; uniform vec4 uK; // normal strength, roughness mul, tint strength, sheen
uniform vec3 uTint;
varying vec3 vW,vN; varying vec2 vUv;
`+LIGHT+`
#ifdef ARCH
varying vec2 vL; uniform sampler2D tL0,tL1,tL2; uniform vec3 uLamp[6];
#endif
#ifdef PROP
varying vec4 vC,vE0,vE1; uniform vec3 uLamp[6];
#endif
#ifdef DYN
varying vec4 vC;
#endif
#if defined(DYN)||defined(CHAR)
uniform vec3 uA[6];
#endif
#ifdef CHAR
uniform float uGlow;
#endif
void main(){
  vec3 Ng=normalize(vN); 
  vec3 V=uCam-vW; float dist=length(V); V/=dist;
#ifdef TWO
  if(dot(Ng,V)<0.) Ng=-Ng;
#endif
  vec4 tc=texture2D(tC,vUv);
#ifdef HAIR
  tc.a=clamp(tc.a*1.6,0.,1.); if(tc.a<.18) discard;
#endif
  vec3 alb=tc.rgb*uTint; float alpha=1.;
#if defined(PROP)||defined(DYN)
  alb*=vC.rgb;
#endif
#ifdef DECAL
  alpha=tc.a*uK.z; if(alpha<.01) discard;
#endif
  vec3 rm=texture2D(tR,vUv).rgb; float ao=rm.r, rough=clamp(rm.g*uK.y,.06,1.), metal=rm.b;
#ifdef NONRM
  vec3 N=Ng;
#else
  vec3 nm=texture2D(tN,vUv).xyz*2.-1.; nm.xy*=uK.x;
  vec3 dp1=dFdx(vW),dp2=dFdy(vW); vec2 du1=dFdx(vUv),du2=dFdy(vUv); vec3 b1=cross(dp2,Ng),b2=cross(Ng,dp1); vec3 Tn=b1*du1.x+b2*du2.x,Bn=b1*du1.y+b2*du2.y; float im=max(dot(Tn,Tn),dot(Bn,Bn)); vec3 N=Ng; if(im>1e-16){ im=inversesqrt(im); N=normalize(Tn*im*nm.x+Bn*im*nm.y+Ng*max(nm.z,.2)); }
#endif
#ifdef ARCH
  { vec3 g=texture2D(tGr,vec2(vW.x+vW.z*.71,vW.y*1.3+vW.z*.35)*.083).rgb; 
#ifdef LITE
  float k=mix(1.,.62+.76*g.r,.75);
#else
  float g2=texture2D(tGr,vec2(vW.x*.9-vW.z*.6,vW.y+vW.x*.21)*.31).g; float k=mix(1.,.62+.76*g.r,.75)*mix(1.,.80+.4*g2,.6);
#endif
   alb*=k; rough=clamp(rough*(1.12-.35*g.b),.05,1.); }
#endif
  // ---- baked light
  vec3 E;
#ifdef ARCH
  vec3 e0=texture2D(tL0,vL).rgb,e1=texture2D(tL1,vL).rgb,e2=texture2D(tL2,vL).rgb; e0*=e0*e0*4.; e1*=e1*e1*4.; e2*=e2*e2*4.;
  vec3 El=e1.x*uLamp[0]+e1.y*uLamp[1]+e1.z*uLamp[2]+e2.x*uLamp[3]+e2.y*uLamp[4]+e2.z*uLamp[5]; vec3 Em=e0*uMoon; 
#endif
#ifdef PROP
  vec4 f0_=vE0*vE0*vE0*4.,f1_=vE1*vE1*vE1*4.; vec3 El=f0_.y*uLamp[0]+f0_.z*uLamp[1]+f0_.w*uLamp[2]+f1_.x*uLamp[3]+f1_.y*uLamp[4]+f1_.z*uLamp[5]; vec3 Em=f0_.x*vec3(.782,.958,1.26)*uMoon;
#ifdef EMIS
  gl_FragColor=vec4(El*uK.x+Em*.3,1.); return;
#endif
#endif
#if defined(DYN)||defined(CHAR)
  vec3 n2=N*N; ivec3 ng=ivec3(N.x<0.?1:0,N.y<0.?1:0,N.z<0.?1:0); vec3 El=n2.x*uA[ng.x]+n2.y*uA[2+ng.y]+n2.z*uA[4+ng.z]; vec3 Em=vec3(0.);
#endif
#ifdef LITE
#define NSPH min(uSn,6)
#else
#define NSPH uSn
#endif
  float occ=1.; for(int i=0;i<NSPH;i++){ vec3 d=uSph[i].xyz-vW; float l2=dot(d,d)+1e-4,r=uSph[i].w; 
#ifdef CHAR
    if(l2<r*r*4.) continue;
#endif
    float h=clamp(dot(N,d)*inversesqrt(l2)*.8+.2,0.,1.); occ*=1.-min(h*r*r/l2,1.)*.78; }
  vec3 S=vec3(0.),f0=mix(vec3(.04),alb,metal); vec3 Ld=uWd*(Em.g*3.+1e-5);
  float lv=min(1.,dot(El,vec3(9.)));
#ifdef LITE
  for(int i=0;i<2;i++){ if(uLp[i].w>0.){ vec3 L=uLp[i].xyz-vW; float d2=dot(L,L); L*=inversesqrt(d2); float k=1./(d2+.25); Ld+=L*k*dot(uLk[i],vec3(.33)); if(i==0) S+=spec(N,V,L,max(rough,.16),f0)*uLk[i]*k*lv*occ; } }
#else
  for(int i=0;i<4;i++){ if(uLp[i].w<=0.) continue; vec3 L=uLp[i].xyz-vW; float d2=dot(L,L); L*=inversesqrt(d2); float k=1./(d2+.25); Ld+=L*k*dot(uLk[i],vec3(.33)); S+=spec(N,V,L,max(rough,.16),f0)*uLk[i]*k*lv*occ; }
#endif
#ifdef ARCH
  float ll=length(Ld); if(ll>1e-6){ Ld/=ll; float rt=clamp((.30+max(dot(N,Ld),0.))/(.30+max(dot(Ng,Ld),0.)),.35,2.); E=(El+Em)*mix(1.,rt,.85); } else E=El+Em;
#else
  E=El+Em;
#endif
  E=E*occ*ao+uAmb*ao;
  // ---- torch
  vec3 L=uFp-vW; float d2=dot(L,L),d=sqrt(d2); L/=d; float c=dot(-L,uFd); 
#ifdef SKIN
  float nr=dot(N,L); float nl=clamp((nr+.22)/1.22,0.,1.); nl*=nl;
#else
  float nl=max(dot(N,L),0.);
#endif
  if(c>uFa.y&&nl>0.&&uFc.r>0.){ float k=cookie(c,L)*ATT(d2); float s=shF(vW,Ng,max(dot(Ng,L),0.)); vec3 I=uFc*k; 
#ifdef SKIN
    vec3 dif=mix(vec3(nl),pow(vec3(nl),vec3(.62,1.,1.12)),.75); E+=I*s*dif*mix(1.,ao,.5);
#else
    E+=I*s*nl*mix(1.,ao,.35);
#endif
    S+=spec(N,V,L,rough,f0)*I*s*3.14159*.55; }
  { vec3 b=uBp-vW; float b2_=dot(b,b); E+=uBc*(.38+.62*max(dot(N,b)*inversesqrt(b2_+1e-4),0.))/(1.+b2_*1.1)*ao*occ; }
  if(uIr>0.){ float nv=max(dot(N,V),0.); float g=uIr*(.15+.85*nv)/(1.+dist*dist*.26);
#ifdef CHAR
    g*=.55+.45*smoothstep(.2,.6,dist);
#else
    g*=.10+.90*smoothstep(.22,.62,dist);
#endif
    E+=g*vec3(1.)*ao; S+=spec(N,V,V,max(rough,.2),f0)*uIr*1.6/(1.+dist*dist*.26); }
  vec3 col=alb*(1.-metal)*E+S*mix(1.,ao,.7)+f0*metal*E*.9;
#if defined(CHAR)||defined(DYN)
#ifdef SHEEN
  col+=alb*E*pow(1.-max(dot(N,V),0.),3.)*.8;
#endif
#endif
#ifdef EYE
  { float pv=max(dot(Ng,V),0.); col+=vec3(.8,1.,.85)*uIr*pow(pv,14.)*uGlow*3.; col+=uFc*pow(max(dot(-uFd,normalize(uFp-vW))*0.+dot(Ng,L),0.),20.)*uGlow*.05*step(uFa.y,c); }
#endif
  float fg=1.-exp(-dist*.016); col=mix(col,uFog,fg); if(!(col.r>=0.&&col.g>=0.&&col.b>=0.)) col=vec3(0.);
  col=min(col,vec3(60.));
#ifdef DECAL
  gl_FragColor=vec4(col,alpha);
#else
#ifdef HAIR
  gl_FragColor=vec4(col,tc.a);
#else
  gl_FragColor=vec4(col,1.);
#endif
#endif
}`;
const GLASS_FS=`
uniform sampler2D tC; uniform vec4 uK; varying vec3 vW,vN; varying vec2 vUv;
`+LIGHT+`
#ifdef PROP
varying vec4 vC,vE0,vE1; uniform vec3 uLamp[6];
#else
varying vec4 vC; uniform vec3 uA[6];
#endif
void main(){ vec3 N=normalize(vN); vec3 V=uCam-vW; float dist=length(V); V/=dist; if(dot(N,V)<0.) N=-N;
#ifdef PROP
  vec4 a=vE0*vE0*vE0*4.,b=vE1*vE1*vE1*4.; vec3 E=a.y*uLamp[0]+a.z*uLamp[1]+a.w*uLamp[2]+b.x*uLamp[3]+b.y*uLamp[4]+b.z*uLamp[5]+a.x*vec3(.782,.958,1.26)*uMoon;
#else
  vec3 E=(uA[0]+uA[1]+uA[2]+uA[3]+uA[4]+uA[5])/6.;
#endif
  vec3 g=texture2D(tGr,vUv*1.7+vW.xy*.31).rgb; float g2=texture2D(tGr,vUv*4.3).g; float sk=texture2D(tGr,vec2((vW.x+vW.z)*1.9,vW.y*.13)).b; float dirt=clamp(.05+smoothstep(.45,1.,g.r)*.16+smoothstep(.5,.95,sk)*.24+smoothstep(.58,.9,g2)*.14,0.,.8)*uK.x+uK.y*.6; N=normalize(N+(vec3(g.g,g2,g.b)-.5)*.05);
  vec3 L=uFp-vW; float d2=dot(L,L),d=sqrt(d2); L/=d; float c=dot(-L,uFd); vec3 S=vec3(0.); E+=uAmb;
  if(c>uFa.y&&uFc.r>0.){ float k=cookie(c,L)*ATT(d2)*shF(vW,N,abs(dot(N,L))); E+=uFc*k*(.25+.75*abs(dot(N,L))); S+=spec(N,V,L,.10+.25*g2*dirt,vec3(.05))*uFc*k*1.2; }
#ifdef LITE
#define NGL 1
#else
#define NGL 4
#endif
  for(int i=0;i<NGL;i++){ if(uLp[i].w<=0.) continue; vec3 l=uLp[i].xyz-vW; float q=dot(l,l); l*=inversesqrt(q); S+=spec(N,V,l,.16,vec3(.05))*uLk[i]/(q+.25); }
  if(uIr>0.){ E+=uIr*.8/(1.+dist*dist*.16); S+=spec(N,V,V,.12,vec3(.05))*uIr*1.5/(1.+dist*dist*.16); }
  float fr=.03+.6*pow(1.-max(dot(N,V),0.),4.); vec3 col=vC.rgb*vec3(.42,.43,.40)*E*dirt+S+fr*E*.35*vec3(.7,.8,1.); gl_FragColor=vec4(col,clamp(dirt+fr*.3+uK.z,0.,1.)); }`;
// depth only
const DVS=`
#ifdef CHAR
attribute vec4 aJ,aW; uniform vec4 uB[168];
#ifdef MORPH
attribute vec3 m0,m1,m2,m3; uniform vec4 uMo; uniform float uMs;
#endif
#endif
varying vec2 vUv;
void main(){ vec3 p=position; vUv=uv;
#ifdef CHAR
#ifdef MORPH
  p+=(m0*uMo.x+m1*uMo.y+m2*uMo.z+m3*uMo.w)*uMs;
#endif
  ivec4 j=ivec4(aJ+.5)*3; vec4 r0=uB[j.x]*aW.x+uB[j.y]*aW.y+uB[j.z]*aW.z+uB[j.w]*aW.w, r1=uB[j.x+1]*aW.x+uB[j.y+1]*aW.y+uB[j.z+1]*aW.z+uB[j.w+1]*aW.w, r2=uB[j.x+2]*aW.x+uB[j.y+2]*aW.y+uB[j.z+2]*aW.z+uB[j.w+2]*aW.w; vec4 q=vec4(p,1.); p=vec3(dot(r0,q),dot(r1,q),dot(r2,q));
#endif
  gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(p,1.); }`;
const DFS=`varying vec2 vUv; uniform sampler2D tC; void main(){
#ifdef HAIR
 if(texture2D(tC,vUv).a<.4) discard;
#endif
 gl_FragColor=vec4(1.); }`;
export function depthMat(def={},uni={},side=T.DoubleSide){ const m=new T.ShaderMaterial({vertexShader:DVS,fragmentShader:DFS,defines:def,uniforms:uni,side,colorWrite:false}); m.polygonOffset=true; m.polygonOffsetFactor=1.6; m.polygonOffsetUnits=2; return m; }
export const DEPTH=depthMat();
// ---------------------------------------------------------------- textures
const TX={}; let RD=null; export function setRenderer(r){ RD=r }
export async function tex(name,{srgb=false,scale=1,wrap=true,flip=true}={}){
  if(TX[name]) return TX[name];
  return TX[name]=(async()=>{ let im=await image(name,{imageOrientation:flip?'flipY':'none',premultiplyAlpha:'none',colorSpaceConversion:'none'}); const s=(name.endsWith('_n.webp')?Q.nt:Q.tex)*scale; if(s<1&&im.width>256){ const j=await createImageBitmap(im,{resizeWidth:Math.max(128,im.width*s|0),resizeHeight:Math.max(128,im.height*s|0),resizeQuality:'high',premultiplyAlpha:'none',colorSpaceConversion:'none'}); im.close(); im=j; }
    const t=new T.Texture(im); t.flipY=false; t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; t.wrapS=t.wrapT=wrap?T.RepeatWrapping:T.ClampToEdgeWrapping; t.anisotropy=Q.lite?2:Q.tex<1?4:8; t.generateMipmaps=true; t.minFilter=T.LinearMipmapLinearFilter; t.needsUpdate=true; if(RD) RD.initTexture(t); im.close?.(); return t; })();
}
export function canvasTex(c,srgb=true,wrap=false){ const t=new T.CanvasTexture(c); t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; t.anisotropy=8; t.wrapS=t.wrapT=wrap?T.RepeatWrapping:T.ClampToEdgeWrapping; return t; }
export const flat=(r,g,b)=>{ const t=new T.DataTexture(new Uint8Array([r,g,b,255]),1,1); t.needsUpdate=true; return t };
export const FLATN=flat(128,128,255);
// name -> [colour, normal, orm, {options}]
const TWO=new Set(['fab','fabg','fabs','fabw','fabc','fabr','pap','leat','snow','shard','props','wvar','mwhite','suit','shoes','band','gown','hair','clock','msteel','plas','dwoodb','dwood','mrust','mgreen','wcab','porc','mgrey']);
const SPEC={ // k: normal strength, roughness multiplier
  wcor1:[1,.95],wcor2:[1,.95],wroom:[1,1],wbase:[1.1,1],wtile:[1,.9],ceil:[1,1],ceilb:[1.1,1],fchk:[1,.85],ftile:[1,.85],fconc:[1,.95],flino:[1,.9],fparq:[1,.9],fplank:[1,1],msteel:[.8,.9],pap:[.7,1],props:[1,1],fab:[1,1]};
let texInfo={};
const cache={};
export async function material(name,kind,floor,opt={}){ // kind: ARCH | PROP | DYN | CHAR
  const key=name+kind+(kind==='CHAR'?Math.random():kind==='DYN'?(opt.key||'')+Math.random():floor); if(cache[key]) return cache[key];
  const def={[kind]:1}; if(kind==='ARCH'||kind==='PROP') def.STATIC=1; if(Q.lite) def.LITE=1; const uni={...U}; const s=SPEC[name]||[1,1]; let side=T.FrontSide; const o={};
  if(kind==='ARCH'||kind==='PROP') Object.assign(uni,FLR[floor]); if(opt.uA) uni.uA=opt.uA;
  uni.uK={value:new T.Vector4(s[0],s[1],1,0)}; uni.uTint={value:V3(1,1,1)};
  if(['glass','glassy','shard','water'].includes(name)){ uni.tC=uni.tGr; const g=name==='glass'?[1.,.10,0]:name==='shard'?[.5,.12,.05]:name==='water'?[.2,.5,.3]:[.4,.10,.10]; uni.uK.value.set(g[0],g[1],g[2],0);
    const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:GLASS_FS,defines:def,uniforms:uni,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor}); m.name=name; if(kind!=='DYN') cache[key]=m; return m; }
  let c=name,n=name,r=name,png='';
  if(name==='lampglass'){ def.EMIS=1; uni.uK.value.x=1.6; uni.tC={value:black}; uni.tN={value:FLATN}; uni.tR={value:flat(255,90,0)}; }
  else if(name==='decal'){ def.DECAL=1; def.NONRM=1; uni.tC={value:await tex('decals.webp',{srgb:true})}; uni.tN={value:FLATN}; uni.tR={value:flat(255,205,0)}; o.transparent=true; o.depthWrite=false; o.polygonOffset=true; o.polygonOffsetFactor=-1; o.polygonOffsetUnits=-2; }
  else if(name==='poster'){ uni.tC={value:await tex('atlas.webp',{srgb:true})}; uni.tN={value:await tex('pap_n.webp')}; uni.tR={value:flat(255,190,0)}; def.NONRM=1; }
  else if(name==='clock'){ uni.tC={value:opt.clock||clockTex()}; uni.tN={value:FLATN}; uni.tR={value:flat(255,150,0)}; def.NONRM=1; }
  else if(name==='snow'){ uni.tC={value:flat(186,192,200)}; uni.tN={value:await tex('fabw_n.webp')}; uni.tR={value:flat(255,230,0)}; }
  else if(name==='mirror'){ uni.tC={value:flat(150,155,160)}; uni.tN={value:FLATN}; uni.tR={value:flat(255,20,250)}; def.NONRM=1; }
  else if(name==='screen'){ uni.tC={value:flat(8,9,10)}; uni.tN={value:FLATN}; uni.tR={value:flat(255,40,0)}; def.NONRM=1; }
  else { uni.tC={value:await tex((opt.c||c)+'_c.webp',{srgb:true})}; uni.tN={value:await tex((opt.n||n)+'_n.webp')}; uni.tR={value:opt.r?opt.r:await tex(r+'_r.webp',{scale:.5})}; }
  if(TWO.has(name)||opt.two){ def.TWO=1; side=T.DoubleSide; }
  for(const k of opt.def||[]) def[k]=1; if(opt.uni) Object.assign(uni,opt.uni); if(opt.k) uni.uK.value.set(...opt.k); if(opt.tint) uni.uTint.value.set(...opt.tint);
  const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,defines:def,uniforms:uni,side,...o}); m.name=name; if(kind!=='DYN'&&kind!=='CHAR') cache[key]=m; return m;
}
function clockTex(){ const c=document.createElement('canvas'); c.width=c.height=256; const g=c.getContext('2d'); g.fillStyle='#cfc9b4'; g.fillRect(0,0,256,256); g.translate(128,128); g.fillStyle='#1c1a17'; g.font='600 30px Oswald,sans-serif'; g.textAlign='center'; g.textBaseline='middle'; for(let i=1;i<=12;i++){ const a=i*Math.PI/6; g.fillText(i,Math.sin(a)*96,-Math.cos(a)*96); } for(let i=0;i<60;i++){ g.save(); g.rotate(i*Math.PI/30); g.fillRect(-1,-122,2,i%5?6:11); g.restore(); } const h=(a,l,w)=>{ g.save(); g.rotate(a); g.fillRect(-w/2,-l,w,l+14); g.restore() }; h(Math.PI*2*(2+50/60)/12,58,8); h(Math.PI*2*50/60,92,5); return canvasTex(c); }
export function grunge(n=512){ // tileable value noise, 3 octave sets in rgb
  const d=new Uint8Array(n*n*4), rnd=(s=>()=>(s=Math.imul(s^s>>>15,2246822519)+1|0,((s^s>>>13)>>>0)/4294967296))(12345);
  for(let ch=0;ch<3;ch++){ const a=new Float32Array(n*n); let amp=1,tot=0; for(let o=0;o<6;o++){ const f=[3,8,5][ch]<<o; if(f>n) break; const g=new Float32Array(f*f); for(let i=0;i<g.length;i++) g[i]=rnd(); const s=n/f; for(let y=0;y<n;y++){ const v=y/s,y0=v|0,ty=v-y0,wy=ty*ty*(3-2*ty),y1=(y0+1)%f; for(let x=0;x<n;x++){ const u=x/s,x0=u|0,tx=u-x0,wx=tx*tx*(3-2*tx),x1=(x0+1)%f; a[y*n+x]+=amp*((g[y0*f+x0]*(1-wx)+g[y0*f+x1]*wx)*(1-wy)+(g[y1*f+x0]*(1-wx)+g[y1*f+x1]*wx)*wy); } } tot+=amp; amp*=.55; }
    for(let i=0;i<a.length;i++) d[i*4+ch]=Math.max(0,Math.min(255,((a[i]/tot-.5)*1.9+.5)*255)); }
  for(let i=0;i<n*n;i++) d[i*4+3]=rnd()*255; const t=new T.DataTexture(d,n,n); t.wrapS=t.wrapT=T.RepeatWrapping; t.minFilter=T.LinearMipmapLinearFilter; t.magFilter=T.LinearFilter; t.generateMipmaps=true; t.anisotropy=4; t.needsUpdate=true; U.tGr.value=t; return t; }
