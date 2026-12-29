import numpy as np, cv2, os, glob
U='/home/claude/th/tex/up/'; RW='/home/claude/th/tex/raw/'; OUT='/home/claude/th/tex/out/'
def find(n,kind):
    k={'c':('albedo','Color','BaseColor','color'),'n':('normal','NormalGL','Normal'),'r':('roughness','Roughness'),'h':('height','Displacement','Height'),'a':('ao','AmbientOcclusion','AO')}[kind]
    for d in(U,RW):
        for s in k:
            for f in glob.glob(d+n+'*'+s+'.png'):
                b=os.path.basename(f)
                if b.startswith(n+'_'): return f
    return None
def load(n,kind='c',size=2048,g=False):
    f=find(n,kind)
    if f is None: return None
    im=cv2.imread(f,cv2.IMREAD_COLOR)[:,:,::-1].astype(np.float32)/255
    if im.shape[0]!=size or im.shape[1]!=size: im=cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA if im.shape[0]>size else cv2.INTER_CUBIC)
    im=np.clip(im,0,1); return im.mean(2) if g else im
def rep(im,rx,ry,W,H):
    """tile a square texture rx * ry times into W x H"""
    w=int(round(W/rx)); h=int(round(H/ry)); t=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if w<im.shape[1] else cv2.INTER_CUBIC)
    n=np.tile(t,(int(np.ceil(H/h)),int(np.ceil(W/w)))+(() if im.ndim==2 else (1,)))[:H,:W]; return n
def shift(im,x,y): return np.roll(np.roll(im,int(x*im.shape[1]),1),int(y*im.shape[0]),0)
def noise(W,H,f,oct=5,seed=0,gain=.5,ax=1.0):
    """tileable fractal noise 0..1, f = base cells across W. ax>1 = stretched vertically"""
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32); a=1;s=0
    for i in range(oct):
        fx=max(1,int(f*2**i)); fy=max(1,int(f*2**i*H/W/ax)); g=r.random((fy,fx)).astype(np.float32)
        g=np.pad(g,2,mode='wrap'); sx=W/fx; sy=H/fy
        X=(np.arange(W)+.5)/sx-.5+2; Y=(np.arange(H)+.5)/sy-.5+2
        mx,my=np.meshgrid(X.astype(np.float32),Y.astype(np.float32)); o+=a*cv2.remap(g,mx,my,cv2.INTER_CUBIC); s+=a; a*=gain
    o/=s; lo,hi=np.percentile(o,1),np.percentile(o,99); return np.clip((o-lo)/(hi-lo),0,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,m):
    if a.ndim==3 and np.ndim(m)==2: m=m[...,None]
    return a*(1-m)+b*m
def lum(c): return c@np.array([.2126,.7152,.0722],np.float32)
def recolor(im,rgb,keep=.0,con=1.0):
    """keep luminance structure, new hue"""
    l=lum(im); m=l.mean(); x=np.clip(1+(l/m-1)*con,0,3)[...,None]*np.array(rgb,np.float32)
    return np.clip(mix(x,im,keep),0,1)
def h2n(h,strength,W_m=None):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    n=np.stack([-dx,dy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def dec(n): v=n*2-1; return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-5)
def enc(v): v=v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-5); return v*.5+.5
def ncomb(a,b,s=1.0):
    o=np.stack([a[...,0]+b[...,0]*s,a[...,1]+b[...,1]*s,a[...,2]],-1); return o/np.linalg.norm(o,axis=-1,keepdims=True)
def save(name,c,n,r,m=None,ao=None,size=None,q=90):
    H,W=c.shape[:2]; m=np.zeros((H,W),np.float32) if m is None else np.broadcast_to(np.float32(m),(H,W)); ao=np.ones((H,W),np.float32) if ao is None else ao
    orm=np.stack([ao,np.clip(r,0.04,1),m],-1); n=enc(n)
    for k,im,qq in(('c',c,q),('n',n,q+2),('r',orm,q-6)):
        if size: im=cv2.resize(im.astype(np.float32),size,interpolation=cv2.INTER_AREA)
        cv2.imwrite(OUT+f'{name}_{k}.webp',(np.clip(im,0,1)*255+.5).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,qq])
def drips(W,H,seed,n=40,top=0.0,maxlen=.6,w=(4,30)):
    """vertical leak stains hanging from random heights"""
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32); wob=noise(W,H,10,4,seed+5,.6,ax=6)
    for _ in range(n):
        x=r.integers(0,W); y0=int((top+r.random()**3*.5)*H); L=int(r.uniform(.1,maxlen)*H); ww=r.uniform(*w); a=r.uniform(.25,1)
        ys=np.arange(y0,min(H,y0+L)); t=(ys-y0)/L; cw=ww*(1-.55*t)*(.6+.4*np.sin(t*9+x)); xs=np.arange(-int(ww*2),int(ww*2)+1)
        prof=np.exp(-(xs[None]/np.maximum(cw[:,None],1))**2)*((1-t)**.8*np.minimum(1,t*25))[:,None]*a
        for k,xx in enumerate(xs): 
            c=(x+xx)%W; o[ys,c]=np.maximum(o[ys,c],prof[:,k])
    return np.clip(o*(.45+.9*wob),0,1)
def cracks(W,H,seed,n=8,br=.35):
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.uint8)
    def walk(x,y,a,L,w):
        while L>0:
            s=r.uniform(4,15); a+=r.normal(0,.55); x2=x+np.cos(a)*s; y2=y+np.sin(a)*s
            for dx in(-W,0,W): cv2.line(o,(int(x+dx),int(y)),(int(x2+dx),int(y2)),255,1,cv2.LINE_AA)
            x,y=x2%W,y2; L-=s; w=max(.6,w*.985)
            if r.random()<br*s/120: walk(x,y,a+r.choice([-1,1])*r.uniform(.5,1.2),L*.45,w*.6)
    for _ in range(n): walk(r.uniform(0,W),r.uniform(0,H),r.uniform(0,6.28),r.uniform(.15,.6)*H,r.uniform(1,2))
    return o.astype(np.float32)/255
