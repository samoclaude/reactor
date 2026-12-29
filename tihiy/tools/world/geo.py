# tiny geometry kit: every shape -> vertices / normals / metric uvs / tint / triangles grouped by material
import numpy as np, math
rng=np.random.default_rng(7)
TILE={}          # material -> metres per texture repeat
def tile(m): return TILE.get(m,1.0)
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
class G:
    def __init__(s): s.b=[]          # list of dict(p,n,t,c,i,m)
    def add(s,p,n,t,i,m,c=None):
        p=np.asarray(p,float).reshape(-1,3); n=np.asarray(n,float).reshape(-1,3); t=np.asarray(t,float).reshape(-1,2); i=np.asarray(i,int).reshape(-1,3)
        if c is None: c=np.ones((len(p),4))
        else:
            c=np.asarray(c,float)
            if c.ndim==1: c=np.tile(c if len(c)==4 else np.append(c,1),(len(p),1))
        s.b.append(dict(p=p,n=n,t=t,c=c,i=i,m=m)); return s
    def __iadd__(s,o):
        s.b+=[dict(x) for x in o.b]; return s
    def copy(s):
        o=G(); o.b=[{k:(v.copy() if hasattr(v,'copy') and not isinstance(v,str) else v) for k,v in x.items()} for x in s.b]; return o
    def xf(s,R=None,T=(0,0,0),S=1.0):
        S=np.asarray(S,float); R=np.eye(3) if R is None else R; o=s.copy()
        for x in o.b:
            x['p']=(x['p']*S)@R.T+np.asarray(T,float); x['n']=nz((x['n']/ (S if S.ndim else 1))@R.T)
        return o
    def at(s,x,y,z=0,rz=0,S=1.0,rx=0,ry=0):
        R=rotz(rz)
        if rx: R=R@rotx(rx)
        if ry: R=R@roty(ry)
        return s.xf(R,(x,y,z),S)
    def tint(s,c,only=None):
        o=s.copy(); c=np.append(np.asarray(c,float),1) if len(c)==3 else np.asarray(c,float)
        for x in o.b:
            if only is None or x['m'] in only: x['c']=x['c']*c
        return o
    def mat(s,m,frm=None):
        o=s.copy()
        for x in o.b:
            if frm is None or x['m']==frm: x['t']=x['t']*tile(x['m'])/tile(m); x['m']=m
        return o
    def jitter(s,a):
        o=s.copy()
        for x in o.b: x['p']=x['p']+rng.normal(0,a,x['p'].shape)
        return o
    def uvoff(s,u,v):
        o=s.copy()
        for x in o.b: x['t']=x['t']+[u,v]
        return o
    def bounds(s):
        P=np.concatenate([x['p'] for x in s.b]); return P.min(0),P.max(0)
    def ntri(s): return sum(len(x['i']) for x in s.b)
def grid(o,u,v,nu,nv,m,uv0=(0,0),c=None,flip=False,n=None,uvs=None):
    """parallelogram o + a*u + b*v subdivided"""
    o,u,v=(np.asarray(q,float) for q in(o,u,v)); nu=max(1,int(nu)); nv=max(1,int(nv))
    a=np.linspace(0,1,nu+1); b=np.linspace(0,1,nv+1); A,B=np.meshgrid(a,b,indexing='ij')
    p=o+A[...,None]*u+B[...,None]*v; N=nz(np.cross(u,v)) if n is None else nz(n)
    lu,lv=np.linalg.norm(u),np.linalg.norm(v); k=1/tile(m)
    t=np.stack([uv0[0]*k+A*lu*k,uv0[1]*k+B*lv*k],-1) if uvs is None else np.stack([uvs[0]+A*(uvs[2]-uvs[0]),uvs[1]+B*(uvs[3]-uvs[1])],-1)
    I=[]
    for i in range(nu):
        for j in range(nv):
            q=i*(nv+1)+j; I+=[[q,q+nv+1,q+nv+2],[q,q+nv+2,q+1]]
    I=np.array(I)
    if np.dot(np.cross(u,v),N)<0: I=I[:,::-1]
    g=G(); g.add(p,np.tile(N,(p.shape[0]*p.shape[1],1)),t,I,m,c); return g
def box(sx,sy,sz,m,b=0.004,sub=None,c=None,o=(0,0,0),uvr=True,skip='',rot90=False):
    """bevelled box, origin = bottom centre unless o given"""
    g=G(); h=np.array([sx,sy,sz])/2; b=min(b,0.45*min(sx,sy,sz)); b=0 if min(sx,sy,sz)<.0125 or b<.0015 else b; k=1/tile(m); off=rng.random(2)*3 if uvr else np.zeros(2)
    C=np.array([0,0,sz/2])+np.asarray(o,float)
    faces={'x+':(0,1,1,2),'x-':(0,-1,1,2),'y+':(1,1,0,2),'y-':(1,-1,0,2),'z+':(2,1,0,1),'z-':(2,-1,0,1)}
    long=int(np.argmax([sx,sy,sz]))
    def uvof(p,ax):
        u,v=[a for a in(0,1,2) if a!=ax]
        if u==long and v!=long or (rot90 and v!=long): u,v=v,u     # wood grain (texture v) follows the long axis
        return np.stack([p[...,u]*k+off[0]+ax*.37,p[...,v]*k+off[1]],-1)
    for nme,(ax,sg,ua,va) in faces.items():
        if nme in skip: continue
        N=np.zeros(3); N[ax]=sg
        nu=1 if not sub else max(1,math.ceil(2*h[ua]/sub)); nv=1 if not sub else max(1,math.ceil(2*h[va]/sub))
        a=np.linspace(-h[ua]+b,h[ua]-b,nu+1); d=np.linspace(-h[va]+b,h[va]-b,nv+1); A,D=np.meshgrid(a,d,indexing='ij')
        P=np.zeros(A.shape+(3,)); P[...,ax]=sg*h[ax]; P[...,ua]=A; P[...,va]=D
        I=[]
        for i in range(nu):
            for j in range(nv):
                q=i*(nv+1)+j; I+=[[q,q+nv+1,q+nv+2],[q,q+nv+2,q+1]]
        I=np.array(I); e1=np.zeros(3); e1[ua]=1; e2=np.zeros(3); e2[va]=1
        if np.dot(np.cross(e1,e2),N)<0: I=I[:,::-1]
        P=P.reshape(-1,3); g.add(P+C,np.tile(N,(len(P),1)),uvof(P,ax),I,m,c)
    if b>0:
        # edge strips
        for ax in range(3):
            u,v=[a for a in range(3) if a!=ax]
            for su in(-1,1):
                for sv in(-1,1):
                    N1=np.zeros(3);N1[u]=su; N2=np.zeros(3);N2[v]=sv
                    p=np.zeros((4,3)); p[:2,ax]=[-h[ax]+b,h[ax]-b]; p[2:,ax]=[h[ax]-b,-h[ax]+b]
                    p[:2,u]=su*h[u]; p[:2,v]=sv*(h[v]-b); p[2:,u]=su*(h[u]-b); p[2:,v]=sv*h[v]
                    n=np.array([N1,N1,N2,N2]); I=np.array([[0,1,2],[0,2,3]])
                    if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),N1+N2)<0: I=I[:,::-1]
                    g.add(p+C,n,uvof(p,u),I,m,c)
        for sx_ in(-1,1):
            for sy_ in(-1,1):
                for sz_ in(-1,1):
                    S=np.array([sx_,sy_,sz_]); p=np.tile(S*(h-b),(3,1)).astype(float)
                    for q in range(3): p[q,q]=S[q]*h[q]
                    n=np.eye(3)*S; I=np.array([[0,1,2]])
                    if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),S)<0: I=I[:,::-1]
                    g.add(p+C,n,uvof(p,0),I,m,c)
    return g
def tube(pts,r,m,seg=8,c=None,closed=False,caps=True,round_=0.0,rs=4):
    """swept tube. round_ = corner radius"""
    P=[np.asarray(p,float) for p in pts]
    if round_>0 and len(P)>2:
        Q=[P[0]] if not closed else []
        rngi=range(1,len(P)-1) if not closed else range(len(P))
        for i in rngi:
            a,b,d=P[i-1],P[i],P[(i+1)%len(P)]; e1,e2=a-b,d-b; l=min(round_,.49*np.linalg.norm(e1),.49*np.linalg.norm(e2)); s,e=b+nz(e1)*l,b+nz(e2)*l
            for t in np.linspace(0,1,rs+1): Q.append((1-t)**2*s+2*t*(1-t)*b+t*t*e)
        if not closed: Q.append(P[-1])
        P=Q
    P=np.array(P); n=len(P); R=np.broadcast_to(r,(n,)) if np.ndim(r)==0 else np.asarray(r)
    T=np.zeros_like(P)
    for i in range(n):
        if closed: T[i]=P[(i+1)%n]-P[i-1]
        else: T[i]=P[min(i+1,n-1)]-P[max(i-1,0)]
    T=nz(T); up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); U=nz(np.cross(up,T[0])); fr=[]
    for i in range(n):
        U=nz(U-T[i]*np.dot(U,T[i])); fr.append((U,np.cross(T[i],U)))
    a=np.linspace(0,2*np.pi,seg+1); k=1/tile(m); L=0; vp=[];vn=[];vt=[]; off=rng.random()*3
    m_=n+1 if closed else n
    for j in range(m_):
        i=j%n; u,v=fr[i]
        if j>0: L+=np.linalg.norm(P[i]-P[(j-1)%n])
        d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v; vp.append(P[i]+d*R[i]); vn.append(d); vt.append(np.stack([a/(2*np.pi)*max(2*np.pi*R[i]*k,.05)+off,np.full(seg+1,L*k)],-1))
    I=[]
    for j in range(m_-1):
        for q in range(seg):
            x=j*(seg+1)+q; I+=[[x,x+1,x+seg+2],[x,x+seg+2,x+seg+1]]
    g=G(); g.add(np.concatenate(vp),np.concatenate(vn),np.concatenate(vt),I,m,c)
    if caps and not closed:
        for i,sg in((0,-1),(n-1,1)):
            u,v=fr[i]; d=np.cos(a[:-1])[:,None]*u+np.sin(a[:-1])[:,None]*v; p=np.vstack([P[i],P[i]+d*R[i]]); nn=T[i]*sg
            I=[[0,1+q,1+(q+1)%seg] for q in range(seg)]; I=np.array(I);
            if sg<0: I=I[:,::-1]
            g.add(p,np.tile(nn,(len(p),1)),np.vstack([[0,0],np.stack([np.cos(a[:-1]),np.sin(a[:-1])],-1)*R[i]*k])+off,I,m,c)
    return g
def lathe(prof,m,seg=16,c=None,smooth=True,o=(0,0,0),arc=2*np.pi):
    """profile [(r,z)...] around z"""
    P=np.array(prof,float); n=len(P); a=np.linspace(0,arc,seg+1); k=1/tile(m)
    d=np.diff(P,axis=0); ln=np.linalg.norm(d,axis=1)+1e-9; sn=np.stack([d[:,1],-d[:,0]],-1)/ln[:,None]
    g=G(); L=np.concatenate([[0],np.cumsum(ln)])
    if smooth:
        vn=np.zeros((n,2)); vn[:-1]+=sn; vn[1:]+=sn; vn=nz(vn)
        # split hard corners
        segs=[];s0=0
        for i in range(1,n-1):
            if np.dot(sn[i-1],sn[i])<.45: segs.append((s0,i)); s0=i
        segs.append((s0,n-1))
    else: segs=[(i,i+1) for i in range(n-1)]
    for s,e in segs:
        idx=np.arange(s,e+1); nn=np.zeros((len(idx),2))
        for q in range(len(idx)-1): nn[q]+=sn[s+q]; nn[q+1]+=sn[s+q]
        nn=nz(nn); r=P[idx,0]; z=P[idx,1]
        p=np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.repeat(z[:,None],seg+1,1)],-1)
        N=np.stack([nn[:,0:1]*np.cos(a),nn[:,0:1]*np.sin(a),np.repeat(nn[:,1:2],seg+1,1)],-1)
        t=np.stack([np.repeat((a/(2*np.pi)*max(2*np.pi*P[:,0].max()*k,.1))[None],len(idx),0),np.repeat((L[idx]*k)[:,None],seg+1,1)],-1)
        I=[]
        for i in range(len(idx)-1):
            for j in range(seg):
                q=i*(seg+1)+j; I+=[[q,q+1,q+seg+2],[q,q+seg+2,q+seg+1]]
        g.add(p+np.asarray(o,float),N,t,np.array(I),m,c)
    return g
def cyl(r,h,m,seg=16,b=0.003,c=None,o=(0,0,0)):
    return lathe([(0,0),(r-b,0),(r,b),(r,h-b),(r-b,h),(0,h)],m,seg,c,True,o)
def sphere(r,m,seg=14,c=None,o=(0,0,0),z0=-1,z1=1):
    a=np.linspace(math.asin(z0),math.asin(z1),max(4,seg//2)); return lathe([(max(r*math.cos(x),0),r*math.sin(x)) for x in a],m,seg,c,True,o)
def softbox(sx,sy,sz,m,r=.05,n=10,noise=0.0,c=None,seed=0,sag=0.0):
    """mattress / cushion: rounded, slightly uneven"""
    R=np.random.default_rng(seed); g=G(); h=np.array([sx,sy,sz])/2; k=1/tile(m)
    ph=R.random((6,3))*6.28; fr=R.uniform(2,7,(6,3))
    def disp(p): return sum(np.sin(p@fr[i]+ph[i,0]) for i in range(6))*noise/3
    for ax in range(3):
        u,v=[a for a in range(3) if a!=ax]
        nu=max(2,int(n*h[u]/h.max())+2); nv=max(2,int(n*h[v]/h.max())+2)
        for sg in(-1,1):
            a=np.linspace(-1,1,nu+1); d=np.linspace(-1,1,nv+1); A,D=np.meshgrid(a,d,indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,ax]=sg*h[ax]; P[...,u]=A*h[u]; P[...,v]=D*h[v]
            Q=np.clip(P,-(h-r),(h-r)); N=P-Q; N[...,ax]+=np.where(np.linalg.norm(N,axis=-1)<1e-9,sg,0); N=nz(N); S=Q+N*r
            S=S+N*disp(S)[...,None]
            if sag: S[...,2]-=sag*np.clip(1-(S[...,0]/h[0])**2,0,1)*np.clip(1-(S[...,1]/h[1])**2,0,1)
            I=[]
            for i in range(nu):
                for j in range(nv):
                    q=i*(nv+1)+j; I+=[[q,q+nv+1,q+nv+2],[q,q+nv+2,q+1]]
            I=np.array(I); e1=np.zeros(3); e1[u]=1; e2=np.zeros(3); e2[v]=1; nn=np.zeros(3); nn[ax]=sg
            if np.dot(np.cross(e1,e2),nn)<0: I=I[:,::-1]
            t=np.stack([S[...,u]*k,S[...,v]*k],-1); g.add(S+[0,0,sz/2],N,t,I,m,c)
    return g
def smooth_normals(g):
    """recompute vertex normals by position (for displaced shapes)"""
    for x in g.b:
        p=x['p']; i=x['i']; fn=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]); key=np.round(p,5); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.reshape(-1)
        a=np.zeros((inv.max()+1,3))
        for q in range(3): np.add.at(a,inv[i[:,q]],fn)
        x['n']=nz(a[inv])
    return g
def merge(g):
    """-> {mat: dict(p,n,t,c,i)}"""
    out={}
    for x in g.b: out.setdefault(x['m'],[]).append(x)
    r={}
    for m,l in out.items():
        k=0;I=[]
        for x in l: I.append(x['i']+k); k+=len(x['p'])
        r[m]=dict(p=np.concatenate([x['p'] for x in l]),n=np.concatenate([x['n'] for x in l]),t=np.concatenate([x['t'] for x in l]),c=np.concatenate([x['c'] for x in l]),i=np.concatenate(I))
    return r
