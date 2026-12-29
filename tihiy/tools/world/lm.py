# fast global-illumination baker: Embree (open3d) + numpy. direct light at full res, bounces on a coarse map
import sys,time,pickle,math; sys.path.insert(0,'/home/claude/th/world')
import numpy as np, cv2, os, open3d as o3d, open3d.core as o3c
from collections import defaultdict
OUT='/home/claude/th/world/out/'; src=sys.argv[1] if len(sys.argv)>1 else 'geo.pkl'
Z=pickle.load(open(OUT+src,'rb')); R,FL,L,O,ARCH,PROP,PG,PB,D=[Z[k] for k in('R','FL','L','O','ARCH','PROP','PG','PB','D')]
import gc
TRANS={'glass','glassy','shard','water','lampglass','mirror','screen'}; NCH=9    # moon rgb + 6 lamp groups
MOON=np.array((.46,-.70,-.55)); MOON/=np.linalg.norm(MOON); MC=np.array((.62,.76,1.))*2.2; SKY=np.array((.50,.66,1.)); rng=np.random.default_rng(1)
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def alb(m,_c={}):
    if m not in _c:
        p=f'/home/claude/th/tex/out/{m}_c.webp'; _c[m]=lin(cv2.resize(cv2.imread(p)[:,:,::-1].astype(np.float32)/255,(64,64),interpolation=cv2.INTER_AREA)).mean((0,1)) if os.path.exists(p) else np.array({'snow':(.8,.82,.85),'poster':(.30,.24,.18),'clock':(.5,.48,.42)}.get(m,(.3,.3,.3)))
        _c[m]=np.clip(_c[m]*1.25,.02,.85)
    return _c[m]
t0=time.time(); log=lambda *a: print(f'[{time.time()-t0:6.1f}]',*a,flush=True)
# ---------- scene
V=[];F=[];FM=[]; k=0; TR=[]      # per triangle: kind(0 arch,1 prop), ref
archq=[]                            # arch quads list for receiver generation
for r in R:
    for m,d in ARCH[r].items():
        n=len(d['p'])//4; V.append(d['p']); F.append(d['i']+k); TR.append(np.stack([np.zeros(2*n,int),np.repeat(np.arange(n),2)+len(archq)],1)); FM+= [m]*(2*n)
        for q in range(n): archq.append((r,m,d['p'][q*4:q*4+4],d['n'][q*4],d['l'][q*4:q*4+4]))
        k+=4*n
pv=0; PVI={}; NV=0
for r in R:
    for m in sorted(PROP[r]):
        d=PROP[r][m]; PVI[r,m]=(NV,len(d['p'])); 
        if m not in TRANS and m!='decal': V.append(d['p']); F.append(d['i']+k); TR.append(np.stack([np.ones(len(d['i']),int),np.arange(len(d['i']))],1)); FM+=[m]*len(d['i']); k+=len(d['p'])
        NV+=len(d['p'])
for m,d in Z['FAC'].items(): V.append(d['p']); F.append(d['i']+k); TR.append(np.stack([np.full(len(d['i']),2),np.zeros(len(d['i']),int)],1)); FM+=[m]*len(d['i']); k+=len(d['p'])
V=np.concatenate(V).astype(np.float32); F=np.concatenate(F).astype(np.uint32); TR=np.concatenate(TR); um=sorted(set(FM)); mi={m:i for i,m in enumerate(um)}; FMi=np.array([mi[m] for m in FM]); AL=np.array([alb(m) for m in um]); AL9=np.concatenate([AL,np.repeat((AL@[.2126,.7152,.0722])[:,None],6,1)],1).astype(np.float32)
sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3c.Tensor(V),o3c.Tensor(F)); log('scene',len(F),'tris',len(V),'verts'); del V,FM; gc.collect()
def occl(o,d,tf):
    out=np.empty(len(o),bool); B=1000000
    for a in range(0,len(o),B): out[a:a+B]=sc.test_occlusions(o3c.Tensor(np.concatenate([o[a:a+B],d[a:a+B]],1).astype(np.float32)),tnear=0.0,tfar=float(tf)).numpy()
    return out
# ---------- receivers
def texels(f,step):
    """texel centres for floor f on a grid subsampled by step -> pos,normal,(y,x)"""
    Wd,H=PG[f][0]//step,PG[f][1]//step; P=[];N=[];X=[]
    for r,m,p,n,l in archq:
        if R[r]['f']!=f: continue
        a=l*[Wd,H]; x0,y0=a.min(0); x1,y1=a.max(0); xs=np.arange(max(0,math.floor(x0-.5)),min(Wd,math.ceil(x1+.5))); ys=np.arange(max(0,math.floor(y0-.5)),min(H,math.ceil(y1+.5)))
        if len(xs)==0 or len(ys)==0: continue
        s=np.clip((xs+.5-a[0,0])/(a[1,0]-a[0,0]+1e-9),.004,.996); t=np.clip((ys+.5-a[0,1])/(a[3,1]-a[0,1]+1e-9),.004,.996); S_,T_=np.meshgrid(s,t); q=p[0]+S_[...,None]*(p[1]-p[0])+T_[...,None]*(p[3]-p[0]); P.append(q.reshape(-1,3)); N.append(np.tile(n,(q.shape[0]*q.shape[1],1))); yy,xx=np.meshgrid(ys,xs,indexing='ij'); X.append(np.stack([yy.ravel(),xx.ravel()],1))
    P=np.concatenate(P); N=np.concatenate(N); X=np.concatenate(X); key=X[:,0]*Wd+X[:,1]; _,ix=np.unique(key,return_index=True); return P[ix].astype(np.float32),N[ix].astype(np.float32),X[ix],(H,Wd)
def basis(n):
    s=np.where(n[:,2]>=0,1.,-1.); a=-1/(s+n[:,2]); b=n[:,0]*n[:,1]*a; return np.stack([1+s*n[:,0]**2*a,s*b,-s*n[:,0]],1),np.stack([b,s+n[:,1]**2*a,-n[:,1]],1)
# lights
WIN=[]
for o in O:
    if (o['kind']=='win') or (o.get('ext') and o['kind']!='dbl'):
        c=o['c']; n=(-1 if c<5 else 1); z=FL[o['f']]['z']+o.get('dz',0)+(o['z0']+o['z1'])/2; w,h=o['w']*.98,(o['z1']-o['z0'])*.98; k_=.33 if c!=64 else 2.6
        if o['ax']=='y': WIN.append((np.array([o['u'],c+n*.24,z]),np.array([w,0,0]),np.array([0,0,h]),np.array([0,-n,0.]),k_*(1.2 if c>5 else 1.),o['f'],SKY if c!=64 else np.array([.75,.82,1.])))
        else: WIN.append((np.array([c+n*.24,o['u'],z]),np.array([0,w,0]),np.array([0,0,h]),np.array([-n,0,0.]),k_,o['f'],SKY if c!=64 else np.array([.75,.82,1.])))
LMP=[]
for l in L:
    k_=l['kind']; z=FL[l['f']]['z']+l['bz']; p=l['p']; x,y=l['x'],l['y']; g=l['g']
    if k_=='pend': LMP+=[(np.array([x,y,z+.03]),np.array([0,0,-1.]),6.2*p,'cone',.10,g,l['f'],.34),(np.array([x,y,z-.10]),None,.30*p,'pt',.05,g,l['f'],.34)]
    elif k_=='globe': LMP.append((np.array([x,y,z]),None,2.6*p,'pt',.10,g,l['f'],.17))
    elif k_=='cage': LMP.append((np.array([x,y,z-.03]),None,2.4*p,'pt',.05,g,l['f'],.13))
    elif k_=='desk': LMP+=[(np.array([x,y,z+.0]),np.array([0,0,-1.]),2.4*p,'cone',.07,g,l['f'],.20),(np.array([x,y,z+.14]),None,.30*p,'pt',.06,g,l['f'],.20)]
    elif k_=='red': LMP.append((np.array([x,y+.10,z]),None,.9*p,'pt',.05,g,l['f'],.09))
    elif k_=='tvglow': LMP.append((np.array([x,y-.05,z]),np.array([0,-1.,0]),2.0*p,'cos',.18,g,l['f'],.09))
    elif k_=='crt': LMP.append((np.array([x-.28,y,z]),np.array([-1.,0,0]),1.4*p,'cos',.12,g,l['f'],.09))
def direct(P,N,nm=2,nw=4,nl=2,fl=None):
    """irradiance / pi convention: returns E*(1/pi)*pi -> plain diffuse factor (radiosity w/o albedo)"""
    n=len(P); E=np.zeros((n,NCH),np.float32); o=P+N*.004
    c=-(N@MOON); s=np.where(c>.001)[0]
    for q in range(nm):
        d=-MOON+rng.normal(0,.010,(len(s),3)); 
        # two nudged origins for soft window frames
        v=~occl(o[s]-d*0,d,60.); E[s,:3]+=(v*c[s])[:,None]*MC/nm/math.pi
    for wc,wu,wv,wn,kk,f,col in WIN:
        dv=wc-P; dist=np.linalg.norm(dv,axis=1); m=(np.abs(dv[:,2])<3.4)&(dist<26)&((dv@wn)<-.02)&(((N*dv).sum(1)>-1.2))
        if fl is not None: m&=(fl==f)|(np.abs(fl-f)<=1)
        s=np.where(m)[0]
        if not len(s): continue
        A=np.linalg.norm(wu)*np.linalg.norm(wv); near=dist[s]<7; 
        for q in range(nw):
            u=((q%2)+rng.random(len(s)))/2-.5; w=((q//2)+rng.random(len(s)))/max(1,nw//2)-.5; t=wc+u[:,None]*wu+w[:,None]*wv; d=t-o[s]; r2=(d*d).sum(1); r=np.sqrt(r2); d/=r[:,None]; cl=-(d@wn); cs=(N[s]*d).sum(1); g=cs*cl; ok=(cs>0)&(cl>0)&(g*A/r2>2e-5); i=np.where(ok)[0]
            if not len(i): continue
            v=~occl(o[s[i]],d[i]*(r[i,None]*.995),1.); E[s[i],:3]+=((v*g[i]*A/np.maximum(r2[i],.05))[:,None]*kk*col/nw/math.pi).astype(np.float32)
    for lc,ld,pw,kind,rad,g,f,mg in LMP:
        dv=lc-P; r2=(dv*dv).sum(1); m=(r2<18**2)&(np.abs(dv[:,2])<3.6)&((N*dv).sum(1)>-.2)
        if ld is not None: m&=((dv@ld)<.05)
        s=np.where(m)[0]
        if not len(s): continue
        for q in range(nl):
            t=lc+rng.normal(0,rad*.6,(len(s),3)); d=t-o[s]; rr=(d*d).sum(1); r=np.sqrt(rr); d/=r[:,None]; cs=(N[s]*d).sum(1); a=np.ones(len(s))
            if ld is not None: ca=-(d@ld); a=(np.clip((ca-.22)/.30,0,1)**1.5 if kind=='cone' else np.clip(ca,0,1))
            e=pw*a*np.clip(cs,0,1)/np.maximum(rr,.02); i=np.where(e>4e-4)[0]
            if not len(i): continue
            v=~occl(o[s[i]],d[i]*(r[i,None]-mg).clip(.02),1.); E[s[i],3+g]+=(v*e[i]/nl/math.pi).astype(np.float32)
    return E
STEP=3; NG=int(os.environ.get('NG','56'))
# coarse receivers (all floors), prop vertices, probes
CP=[];CN=[];CX=[];CS={};CO={}; base=0
for f in range(3):
    p,n,x,sh=texels(f,STEP); CP.append(p); CN.append(n); CX.append(x); CS[f]=sh; CO[f]=(base,len(p)); base+=len(p)
log('coarse texels',base)
VP=np.concatenate([PROP[r][m]['p'] for r in R for m in sorted(PROP[r])]).astype(np.float32); VN=np.concatenate([PROP[r][m]['n'] for r in R for m in sorted(PROP[r])]).astype(np.float32); Vf=np.concatenate([np.full(len(PROP[r][m]['p']),R[r]['f']) for r in R for m in sorted(PROP[r])]); two=np.concatenate([np.full(len(PROP[r][m]['p']),m in('fab','fabg','fabr','fabc','fabw','decal')) for r in R for m in sorted(PROP[r])])
DIR=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],np.float32); BP=np.repeat(np.array([p[2:5] for p in PB],np.float32),6,0); BN=np.tile(DIR,(len(PB),1)); Bf=np.repeat([p[0] for p in PB],6)
VPo=VP+VN*np.where(two,.012,.005)[:,None]
Pa=np.concatenate(CP+[VPo,BP]); Na=np.concatenate(CN+[VN,BN]); fa=np.concatenate([np.full(CO[f][1],f) for f in range(3)]+[Vf,Bf]); nC=base; nV=len(VP); nB=len(BP); log('receivers',len(Pa),'verts',nV,'probes',nB)
Ed=direct(Pa,Na,3,6,2,fa); log('direct coarse')
# map prop triangle -> receiver indices of its vertices ; arch quad -> coarse texel lookup
trip=np.full((len(F),3),-1,np.int64); ti=0
for r in R:
    for m,d in ARCH[r].items(): ti+=len(d['i'])
for r in R:
    for m in sorted(PROP[r]):
        if m in TRANS or m=='decal': continue
        d=PROP[r][m]; a=PVI[r,m][0]+nC; trip[ti:ti+len(d['i'])]=d['i']+a; ti+=len(d['i'])
AQo=np.array([q[2][0] for q in archq],np.float32); AQu=np.array([q[2][1]-q[2][0] for q in archq],np.float32); AQv=np.array([q[2][3]-q[2][0] for q in archq],np.float32); AQl0=np.array([q[4][0] for q in archq],np.float32); AQlu=np.array([q[4][1]-q[4][0] for q in archq],np.float32); AQlv=np.array([q[4][3]-q[4][0] for q in archq],np.float32); AQf=np.array([R[q[0]]['f'] for q in archq]); AQn=np.array([q[3] for q in archq],np.float32)
LUT={}
for f in range(3):
    H,Wd=CS[f]; g=np.full((H,Wd),-1,np.int64); g[CX[f][:,0],CX[f][:,1]]=np.arange(CO[f][1])+CO[f][0]; LUT[f]=g
def gather(P,N,ng,seed):
    """trace once, keep hit receiver ids -> arrays idx[n,ng] (‑1 = none) and albedo id"""
    n=len(P); b1,b2=basis(N); r=np.random.default_rng(seed); ju=r.random(n)[:,None]; jv=r.random(n)[:,None]; i=np.arange(ng)[None]; idx=np.lib.format.open_memmap('/tmp/idx.npy','w+',np.int32,(n,ng)); ma=np.lib.format.open_memmap('/tmp/ma.npy','w+',np.uint8,(n,ng))
    B=max(1,900000//ng)
    for a in range(0,n,B):
        s=slice(a,a+B); u=((i+.5)/ng+ju[s]/ng)%1; ph=2*np.pi*((i*.61803398875+jv[s])%1); rad=np.sqrt(u); d=(rad*np.cos(ph))[...,None]*b1[s,None]+(rad*np.sin(ph))[...,None]*b2[s,None]+np.sqrt(np.maximum(0,1-u))[...,None]*N[s,None]; m=d.shape[0]; o=np.repeat((P[s]+N[s]*.004)[:,None],ng,1)
        ray=np.concatenate([o,d],-1).reshape(-1,6).astype(np.float32); h=sc.cast_rays(o3c.Tensor(ray)); t=h['t_hit'].numpy(); pid=h['primitive_ids'].numpy().astype(np.int64); hit=np.isfinite(t); q=np.full(len(t),-1,np.int64); hp=ray[:,:3]+ray[:,3:]*np.where(hit,t,0)[:,None]
        kd=np.where(hit,TR[np.where(hit,pid,0),0],9)
        w=np.where(kd==0)[0]; aq=TR[pid[w],1]; front=(ray[w,3:]*AQn[aq]).sum(1)<0; w=w[front]; aq=aq[front]; dp=hp[w]-AQo[aq]; s_=np.clip((dp*AQu[aq]).sum(1)/(AQu[aq]**2).sum(1),0,1); t_=np.clip((dp*AQv[aq]).sum(1)/(AQv[aq]**2).sum(1),0,1); lm=AQl0[aq]+s_[:,None]*AQlu[aq]+t_[:,None]*AQlv[aq]
        for f in range(3):
            k_=AQf[aq]==f; H,Wd=CS[f]; q[w[k_]]=LUT[f][np.clip((lm[k_,1]*H).astype(int),0,H-1),np.clip((lm[k_,0]*Wd).astype(int),0,Wd-1)]
        w=np.where(kd==1)[0]; uv=h['primitive_uvs'].numpy()[w]; c=np.where(uv[:,0]+uv[:,1]<.5,0,np.where(uv[:,0]>uv[:,1],1,2)); q[w]=trip[pid[w],c]
        idx[s]=q.reshape(m,ng); ma[s]=np.where(hit,FMi[np.where(hit,pid,0)],0).reshape(m,ng).astype(np.uint8)
    return idx,ma
idx,ma=gather(Pa,Na,NG,7); log('gather',idx.size/1e6,'M rays')
E=Ed.copy()
for b in range(4):
    J=np.zeros_like(E); B=60000; Eo=E*1.0
    for a in range(0,len(E),B):
        ii=idx[a:a+B]; v=Eo[np.maximum(ii,0)]*(ii>=0)[...,None]*AL9[ma[a:a+B]]; J[a:a+B]=v.sum(1)/NG*1.0
    E=Ed+J*math.pi/math.pi if False else Ed+J; log('bounce',b,float(E[:nC,:3].mean()),float(E[:nC,3:].mean()))
J=E-Ed
np.save(OUT+'v_E.npy',E[nC:nC+nV].astype(np.float32)); np.save(OUT+'b_E.npy',E[nC+nV:].astype(np.float32)); np.save(OUT+'v_two.npy',two)
# ---------- full resolution
def fillgap(a,m,it=6):
    m=m.astype(np.float32)
    for _ in range(it):
        k=np.ones((3,3),np.float32); s=cv2.filter2D(a*m[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); c=cv2.filter2D(m,-1,k,borderType=cv2.BORDER_CONSTANT); new=(m==0)&(c>0); a[new]=s[new]/c[new][:,None]; m[new]=1
    return a
def fblur(a,m,sig,gN):
    """blur inside a chart only (guide = chart id image)"""
    out=np.zeros_like(a); w=np.zeros(m.shape,np.float32); r=int(sig*2)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            g=math.exp(-(dx*dx+dy*dy)/(2*sig*sig)); sh=np.roll(np.roll(gN,dy,0),dx,1); k_=((sh==gN)&(gN>=0)).astype(np.float32)*g; out+=np.roll(np.roll(a,dy,0),dx,1)*k_[...,None]; w+=k_
    return out/np.maximum(w,1e-6)[...,None]
CHID={}
for f in range(3):
    H,Wd=CS[f]; g=np.full((H,Wd),-1,int); qi=0
    a,n=CO[f]; g[CX[f][:,0],CX[f][:,1]]=1; nn=np.zeros((H,Wd,3),np.float32); nn[CX[f][:,0],CX[f][:,1]]=CN[f]; pp=np.zeros((H,Wd),np.float32); pp[CX[f][:,0],CX[f][:,1]]=(CP[f]*CN[f]).sum(1); key=np.where(g>0,np.round(pp*50)*1000+np.round(nn[...,0]*3+nn[...,1]*9+nn[...,2]*27)+10000000,-1).astype(np.int64); key[g<0]=-1
    im=np.zeros((H,Wd,NCH),np.float32); im[CX[f][:,0],CX[f][:,1]]=J[a:a+n]; im=fblur(im,g>0,1.6,key); im=fillgap(im,(g>0).astype(np.float32),4)
    p,nr,x,(HF,WF)=texels(f,1); e=direct(p,nr,4,4,3,np.full(len(p),f)); full=np.zeros((HF,WF,NCH),np.float32); mk=np.zeros((HF,WF),np.float32); full[x[:,0],x[:,1]]=e; mk[x[:,0],x[:,1]]=1
    # light smoothing of the direct term inside charts (area-light noise)
    nn=np.zeros((HF,WF,3),np.float32); nn[x[:,0],x[:,1]]=nr; pp=np.zeros((HF,WF),np.float32); pp[x[:,0],x[:,1]]=(p*nr).sum(1); key=np.where(mk>0,np.round(pp*50)*1000+np.round(nn[...,0]*3+nn[...,1]*9+nn[...,2]*27)+10000000,-1).astype(np.int64)
    full=fblur(full,mk>0,.8,key); up=np.stack([cv2.resize(im[...,c],(WF,HF),interpolation=cv2.INTER_LINEAR) for c in range(NCH)],-1); full+=up; full=fillgap(full,mk,5); np.save(OUT+f'lm{f}.npy',full.astype(np.float16)); log('floor',f,full.shape,'max',[round(float(v),3) for v in full.max((0,1))])
