# FK / linear blend skinning for MakeHuman bodies with the 53-bone game rig (+ jaw)
import sys; sys.path.insert(0,'/home/claude/th/nanny')
from mh import *
import numpy as np, math
def q2m(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def axang(a,t): a=np.asarray(a,float); a=a/np.linalg.norm(a); return q2m((math.cos(t/2),*(a*math.sin(t/2))))
def align(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=float(np.dot(a,b))
    if np.linalg.norm(v)<1e-8: return np.eye(3) if c>0 else axang([1,0,0] if abs(a[0])<.9 else [0,1,0],math.pi)
    return axang(v,math.atan2(np.linalg.norm(v),c))
RIG=rig('game_engine'); WG=weights('game_engine'); WD=weights('default')
PAR={b:RIG[b]['parent'] or None for b in RIG}
ORDER=[]
def _o(b):
    if b in ORDER: return
    if PAR[b]: _o(PAR[b])
    ORDER.append(b)
for b in RIG: _o(b)
class Body:
    def __init__(s,H,jaw=True):
        s.H=H; V=bl(H.v); s.V=V; s.names=list(ORDER); s.par=dict(PAR)
        J=lambda n: V[H.gv[n]].mean(0)
        def pt(e,k):
            st=e.get('strategy'); 
            if st=='CUBE': return J(e['cube_name'])
            if st=='VERTEX': return V[e['vertex_index']]
            if st=='MEAN': return V[e['vertex_indices']].mean(0)
            return np.array(e['default_position'])
        s.head={b:pt(RIG[b]['head'],0) for b in s.names}; s.tail={b:pt(RIG[b]['tail'],0) for b in s.names}
        n=len(H.v); s.W=np.zeros((n,len(s.names)+3),np.float32)
        for bi,b in enumerate(s.names):
            for i,w in WG.get(b,[]): s.W[i,bi]=w
        if jaw:
            s.names=s.names+['jaw','eye_l','eye_r']; s.par.update(jaw='head',eye_l='head',eye_r='head')
            d=rig('default'); s.head['jaw']=J(d['jaw']['head']['cube_name']) if d['jaw']['head'].get('strategy')=='CUBE' else np.array(d['jaw']['head']['default_position']); s.tail['jaw']=J(d['jaw']['tail']['cube_name']) if d['jaw']['tail'].get('strategy')=='CUBE' else np.array(d['jaw']['tail']['default_position'])
            for a,bn in(('eye_l','joint-l-eye'),('eye_r','joint-r-eye')): s.head[a]=J(bn); s.tail[a]=J(bn)+np.array([0,-.03,0])
            jw=np.zeros(n,np.float32); hi=s.names.index('head'); ji=s.names.index('jaw')
            LOW=[bn for bn in WD if bn in('jaw','oris01','oris02','oris06.L','oris06.R','oris07.L','oris07.R','special04') or bn.startswith('tongue')]
            for bn in LOW:
                for i,w in WD[bn]: jw[i]+=w
            jw=np.clip(jw,0,1); tot=s.W[:,hi].copy(); s.W[:,ji]=jw; s.W[:,hi]=np.clip(tot-jw,0,1)
        else: s.W=s.W[:,:len(s.names)]
        sm=s.W.sum(1,keepdims=True); s.W=np.where(sm>1e-6,s.W/np.maximum(sm,1e-6),0); z=(sm[:,0]<=1e-6); s.W[z,s.names.index('pelvis')]=1
    def fk(s,rot,root=(0,0,0),rootR=None):
        """rot: bone -> world-space rotation applied on top of parents (about the bone head). returns 4x4 skin matrices"""
        M={}; out=np.zeros((len(s.names),3,4))
        for i,b in enumerate(s.names):
            p=s.par[b]; R=rot.get(b,np.eye(3))
            if p is None: A=(rootR if rootR is not None else np.eye(3))@R; t=np.asarray(root,float)+s.head[b]-A@s.head[b]+0
            else: PA,Pt=M[p]; A=PA@R; t=PA@s.head[b]+Pt-A@s.head[b]
            M[b]=(A,t); out[i,:,:3]=A; out[i,:,3]=t
        return out
    def skin(s,mats,V=None,W=None):
        V=s.V if V is None else V; W=s.W if W is None else W; M=np.einsum('vb,bij->vij',W,mats); return np.einsum('vij,vj->vi',M[:,:,:3],V)+M[:,:,3]
def uvpaint(H,val,size,faces=None):
    """rasterise per-vertex values into the uv square (row 0 = top)"""
    val=np.asarray(val,np.float32); val=val[:,None] if val.ndim==1 else val; o=np.zeros((size,size,val.shape[1]),np.float32); m=np.zeros((size,size),np.float32)
    for (fv,ft) in (faces or body_faces(H)):
        for k in range(1,len(fv)-1):
            t=H.vt[[ft[0],ft[k],ft[k+1]]]*size; t=np.stack([t[:,0],size-t[:,1]],1); v=val[[fv[0],fv[k],fv[k+1]]]; x0,y0=np.floor(t.min(0)-1).astype(int); x1,y1=np.ceil(t.max(0)+1).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,size),min(y1,size)
            if x1<=x0 or y1<=y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(t[1,1]-t[2,1])*(t[0,0]-t[2,0])+(t[2,0]-t[1,0])*(t[0,1]-t[2,1])
            if abs(d)<1e-9: continue
            a=((t[1,1]-t[2,1])*(X-t[2,0])+(t[2,0]-t[1,0])*(Y-t[2,1]))/d; b=((t[2,1]-t[0,1])*(X-t[2,0])+(t[0,0]-t[2,0])*(Y-t[2,1]))/d; c=1-a-b; k_=(a>-.02)&(b>-.02)&(c>-.02); o[y0:y1,x0:x1][k_]=(a[...,None]*v[0]+b[...,None]*v[1]+c[...,None]*v[2])[k_]; m[y0:y1,x0:x1][k_]=1
    return o,m
def neighbours(H,n):
    nb=[set() for _ in range(n)]
    for fv,_ in body_faces(H):
        L=len(fv)
        for i in range(L): nb[fv[i]].add(fv[(i+1)%L]); nb[fv[i]].add(fv[i-1])
    m=max(len(x) for x in nb); I=np.zeros((n,m),int); W=np.zeros((n,m),np.float32)
    for i,x in enumerate(nb):
        if x: q=list(x); I[i,:len(q)]=q; W[i,:len(q)]=1/len(q)
        else: I[i]=i; W[i,0]=1
    return I,W
def body_faces(H,groups=('body',)): return [x for x,g in zip(H.f,H.fg) if g in groups]
def tri(f):
    o=[]
    for fv,ft in f:
        for k in range(1,len(fv)-1): o.append((fv[0],fv[k],fv[k+1]))
    return np.array(o)
def human(kind='male',age='young',mus='averagemuscle',wt='averageweight',height=.5,extra={}):
    H=Human(); H.add(f'macrodetails/caucasian-{kind}-{age}',1.); H.add(f'macrodetails/universal-{kind}-{age}-{mus}-{wt}',1.)
    H.add(f'macrodetails/height/{kind}-{age}-{mus}-{wt}-{"maxheight" if height>.5 else "minheight"}',abs(height-.5)*2)
    for k,v in extra.items(): (H.lr if '@' in k else H.add)(k,v)
    return H
def supine_pose(kind=0):
    """arms from A-pose to the sides or folded over the belly; world axes: +x left arm side, z up, face -y"""
    r={}
    for sd,s in(('l',1),('r',-1)):
        if kind==0: r['upperarm_'+sd]=axang([0,1,0],s*math.radians(32)); r['lowerarm_'+sd]=axang([0,1,0],s*math.radians(6))
        else: r['upperarm_'+sd]=axang([0,1,0],s*math.radians(26))@axang([1,0,0],math.radians(-14)); r['lowerarm_'+sd]=axang([0,0,1],s*math.radians(-62))@axang([1,0,0],math.radians(-38))
        r['thigh_'+sd]=axang([0,1,0],s*math.radians(3))
    return r
