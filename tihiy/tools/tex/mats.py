import sys; sys.path.insert(0,'/home/claude/th/tex')
from kit import *
import kit
A=np.array
def simple(name,src,size=1024,col=None,keep=.3,con=1.,rg=(0,1),metal=0,mul=1.,ns=1.,rx=1,sd=0,grime=.25):
    c=load(src,'c',size); n=load(src,'n',size); r=load(src,'r',size,g=True)
    if col is not None: c=recolor(c,col,keep,con)
    n=dec(n) if n is not None else np.dstack([np.zeros((size,size,2),np.float32),np.ones((size,size,1),np.float32)]); r=np.full((size,size),.7,np.float32) if r is None else r
    n=n*A([ns,ns,1],np.float32); g=noise(size,size,3,6,sd); c=c*mul*(1-grime*ss(.4,.95,g)[...,None]); r=np.clip(rg[0]+r*(rg[1]-rg[0]),.05,1)
    save(name,np.clip(c,0,1),n/np.linalg.norm(n,axis=-1,keepdims=True),r,metal); return c
def tilewall():
    W=H=2048; nx=27; ny=22; MY=3.3; r=np.random.default_rng(5)
    X,Y=np.meshgrid((np.arange(W)+.5)/W*nx,(np.arange(H)+.5)/H*ny); ix=X.astype(int); iy=Y.astype(int); fx=X-ix-.5; fy=Y-iy-.5; row=ny-1-iy; lim=14
    d=np.maximum(np.abs(fx),np.abs(fy)); grout=ss(.478,.488,d); bev=ss(.40,.478,d)
    tint=r.normal(1,.035,(ny,nx)); tx=r.normal(0,.028,(ny,nx)); ty=r.normal(0,.028,(ny,nx)); miss=(r.random((ny,nx))<.045)
    cl=noise(W,H,4,3,8); big=cv2.resize(cl,(nx,ny)); miss|=(big>.86)&(r.random((ny,nx))<.75); yl=r.random((ny,nx))
    c=A([.72,.74,.70])*tint[iy,ix][...,None]*(1-.10*yl[iy,ix][...,None]*A([0,.3,1]))
    n1=noise(W,H,5,5,1); n2=noise(W,H,30,4,2); dirt=noise(W,H,9,6,3)
    gc=A([.20,.18,.14])*(.6+.6*n2[...,None]); c=mix(c,gc,grout); m=miss[iy,ix]&(d<.5)
    mo=dec(rep(load('rough_plaster_broken','n'),3,3,W,H)); mc=recolor(rep(load('rough_plaster_broken'),3,3,W,H),(.36,.32,.26),.3); c=np.where(m[...,None],mc,c)
    nn=np.dstack([tx[iy,ix]-np.sign(fx)*(np.abs(fx)>np.abs(fy))*-bev*.35*(1-grout),ty[iy,ix]+np.sign(fy)*(np.abs(fy)>=np.abs(fx))*-bev*.35*(1-grout),np.ones((H,W))]).astype(np.float32); nn=np.where(m[...,None],mo,nn); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
    rg=np.where(m,.85,.13+.5*grout+.35*ss(.5,.9,dirt)+.08*n2)
    ck=cv2.GaussianBlur(cracks(W,H,3,9),(0,0),.7); c=c*(1-.6*ck[...,None])
    # above tiles: whitewash
    up=row>=lim; wc=recolor(rep(load('white_rough_plaster'),3,2.5,W,H),(.62,.61,.54),.2); wn=dec(rep(load('white_rough_plaster','n'),3,2.5,W,H)); c=np.where(up[...,None],wc*(.8+.25*n1[...,None]),c); nn=np.where(up[...,None],wn,nn); rg=np.where(up,.85,rg)
    dr=drips(W,H,4,60,0,.8,(4,26)); c=mix(c,c*A([.50,.36,.20]),np.clip(dr*1.0,0,1)); rg=np.clip(rg+dr*.35,0,1)
    gm=ss(.45,.95,dirt)*.5; c=mix(c,c*A([.55,.5,.38]),gm); Z=(1-(np.arange(H)+.5)/H)*MY; bot=np.exp(-Z/.3)[:,None]*(.5+.7*n1); c=mix(c,c*A([.3,.27,.2]),np.clip(bot,0,.9)); rg=np.clip(rg+bot*.4,0,1)
    save('wtile',np.clip(c,0,1).astype(np.float32),nn.astype(np.float32),rg.astype(np.float32),0,(1-.35*grout*(~up)).astype(np.float32)); return c
def wallpaper(name,base,ink,ink2,seed):
    W=H=2048; r=np.random.default_rng(seed); pw,ph=256,384; pat=np.zeros((ph*2,pw*2),np.float32)
    # mirrored damask motif
    half=np.zeros((ph*2,pw),np.float32)
    def curl(x,y,a,L,w):
        k=r.uniform(-.09,.09); 
        for i in range(int(L)):
            x+=np.cos(a)*2; y+=np.sin(a)*2; a+=k; k*=1.013
            cv2.circle(half,(int(x),int(y)%(ph*2)),max(1,int(w*(1-i/L))),1,-1,cv2.LINE_AA)
    for cy in(ph*.5,ph*1.5):
        for i in range(9): curl(pw*.02 if cy<ph else pw*.98,cy+r.uniform(-90,90),r.uniform(-1.4,1.4)+(0 if cy<ph else 3.14),r.uniform(40,95),r.uniform(5,12))
        for t in np.linspace(0,3.1,7): cv2.ellipse(half,(int(pw*.02 if cy<ph else pw*.98),int(cy-60)),(int(46*np.sin(t)+6),int(70*(1-t/4))),0,0,360,1 if int(t*7)%2==0 else 0,-1,cv2.LINE_AA)
    pat=np.hstack([half,half[:,::-1]]); pat=cv2.GaussianBlur(pat,(0,0),1.0)
    P=rep(pat,7,3.9*1.0,W,H); st=(np.abs(((np.arange(W)/W*14)%1)-.5)>.46).astype(np.float32)[None].repeat(H,0)
    n1=noise(W,H,3,6,seed); n2=noise(W,H,8,5,seed+1); f=noise(W,H,160,2,seed+2); dw=load('decrepit_wallpaper',g=True); dw=rep(dw/dw.mean(),2,2,W,H)
    c=A(base,np.float32)*np.ones((H,W,3),np.float32); c=mix(c,A(ink)*np.ones_like(c),P*.62*(.7+.4*f)); c=mix(c,A(ink2)*np.ones_like(c),st*.4); c=c*(.55+.45*dw[...,None])
    h=np.ones((H,W),np.float32)*.5; seam=np.arange(W)/W*7.5
    # torn strips
    Z=(1-(np.arange(H)+.5)/H)[:,None]; t=ss(.70,.715,n1*.55+n2*.45+.13*np.exp(-(1-Z)/.12)+.10*np.exp(-Z/.06)); lip=ss(.655,.70,n1*.55+n2*.45+.13*np.exp(-(1-Z)/.12)+.10*np.exp(-Z/.06))*(1-t)
    pl=recolor(rep(load('rough_plaster_broken'),2,1.65,W,H),(.50,.46,.38),.3); pn=dec(rep(load('rough_plaster_broken','n'),2,1.65,W,H))
    n=dec(rep(load('decrepit_wallpaper','n'),2,1.65,W,H)); c=mix(c,A([.62,.58,.48])*np.ones_like(c),lip*.8); c=mix(c,pl,t); n=mix(n,pn,t); h+=lip*.7-t*.5
    dr=drips(W,H,seed+3,36,0,.7,(8,50)); c=mix(c,c*A([.55,.42,.27]),dr*.8); g=ss(.5,1,n2)*.35; c=c*(1-g[...,None])
    ring=np.abs(noise(W,H,4,4,seed+7)-.72); c=mix(c,c*A([.62,.48,.3]),np.exp(-(ring/.012)**2)*.6*(n1>.3)); c=mix(c,c*.6,np.exp(-Z/.05)*.8)
    n=ncomb(n/np.linalg.norm(n,axis=-1,keepdims=True),h2n(cv2.GaussianBlur(h,(0,0),1),2)*A([1,1,0]),1); save(name,np.clip(c,0,1).astype(np.float32),n.astype(np.float32),np.clip(.78+t*.1-(P*.12),0,1).astype(np.float32)); return c
def basewall():
    W=H=2048; n1=noise(W,H,3,6,11); n2=noise(W,H,9,5,12); n3=noise(W,H,40,4,13); Z=((1-(np.arange(H)+.5)/H)*3.3).astype(np.float32)[:,None]
    def L(n,k,rx,sx=0,sy=0,g=False): 
        im=load(n,k,2048,g); return rep(shift(im,sx,sy),rx,rx*.825,W,H)
    b=L('red_brick_plaster_patch_02','c',2); bn=dec(L('red_brick_plaster_patch_02','n',2)); d=L('dirty_concrete','c',2,.3); dn=dec(L('dirty_concrete','n',2,.3)); w=L('wall_bricks_plaster','c',2,.2,.1); wn=dec(L('wall_bricks_plaster','n',2,.2,.1))
    m=ss(.42,.47,n1*.6+n2*.4); m2=ss(.60,.64,n2*.7+n3*.3); c=mix(recolor(d,(.40,.385,.345),.4),mix(b,w,m2)*.85,1-m); n=mix(dn,mix(bn,wn,m2),1-m); r=.82+.1*n3
    ww=ss(.45,.8,n3*.4+n1*.6)*(Z>.0)*.55; c=mix(c,A([.60,.58,.51])*(lum(c)[...,None]/lum(c).mean()*.6+.4),ww*(m*.8+.2))
    h=m*.6; dr=drips(W,H,15,70,0,.9,(6,44)); c=mix(c,c*A([.42,.36,.27]),np.clip(dr*1.1,0,1)); r=np.clip(r-dr*.35,.3,1); gm=np.exp(-Z/.5)*(.6+.6*n2); c=mix(c,c*A([.28,.28,.22]),np.clip(gm,0,.9)); gr=ss(.55,.9,n2)*np.exp(-Z/1.2); c=mix(c,c*A([.45,.55,.32]),gr*.7)
    n=ncomb(n/np.linalg.norm(n,axis=-1,keepdims=True),h2n(cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2),2.5)*A([1,1,0]),1); save('wbase',np.clip(c,0,1).astype(np.float32),n.astype(np.float32),r.astype(np.float32)); return c
def ceiling(name,src,col,seed,stain=1.,peel=.5,size=2048,crack=6):
    W=H=size; n1=noise(W,H,2,6,seed); n2=noise(W,H,6,5,seed+1); n3=noise(W,H,30,4,seed+2)
    c=recolor(rep(load(src),2,2,W,H),col,.25); n=dec(rep(load(src,'n'),2,2,W,H)); r=np.full((H,W),.88,np.float32)
    p=recolor(rep(load('worn_mossy_plasterwall'),2,2,W,H),A(col)*.62,.45); f=n1*.5+n2*.35+n3*.15; pm=ss(.80-peel*.22,.80-peel*.22+.012,f); rim=ss(.80-peel*.22-.03,.80-peel*.22,f)*(1-pm); c=mix(np.clip(c*(1+.1*rim[...,None]),0,1),p,pm); h=(1-pm)+rim*.7
    q=noise(W,H,3,4,seed+6)
    for lv in(.66,.72,.80): c=mix(c,c*A([.66,.52,.34]),np.exp(-((q-lv)/.010)**2)*.55*stain)
    c=mix(c,c*A([.78,.68,.50]),ss(.64,.9,q)*.75*stain); mo=ss(.74,.98,noise(W,H,8,6,seed+8)*.6+q*.4); c=mix(c,A([.10,.105,.08])*np.ones_like(c),mo*.75*stain)
    ck=cv2.GaussianBlur(cracks(W,H,seed,crack),(0,0),.7); c=c*(1-.5*ck[...,None]); h=h-ck
    n=ncomb(n,h2n(cv2.GaussianBlur(h.astype(np.float32),(0,0),1),2.0)*A([1,1,0]),1); save(name,np.clip(c,0,1).astype(np.float32),n.astype(np.float32),r); return c
def floor(name,src,rx,col=None,keep=.5,mul=1.,rg=(.25,.8),dirt=.7,seed=0,size=2048,puddle=0.,ns=1.,crack=3,pal=None):
    W=H=size; c=rep(load(src),rx,rx,W,H); n=dec(rep(load(src,'n'),rx,rx,W,H))*A([ns,ns,1],np.float32); r=load(src,'r',g=True); r=np.full((H,W),.6,np.float32) if r is None else rep(r,rx,rx,W,H)
    if col is not None: c=recolor(c,col,keep)
    c=c*mul; n1=noise(W,H,2,6,seed); n2=noise(W,H,7,6,seed+1); n3=noise(W,H,40,4,seed+2); r=rg[0]+(r-r.min())/(np.ptp(r)+1e-4)*(rg[1]-rg[0])
    d=ss(.35,.95,n1*.45+n2*.4+n3*.15)*dirt; c=mix(c,c*A([.42,.37,.29])+A([.02,.018,.013]),d); r=np.clip(r+d*.35,0,1); dust=ss(.45,.9,n3*.5+n1*.5)*.25; c=mix(c,A([.33,.30,.25])*np.ones_like(c),dust*dirt); r=np.clip(r+dust*.5,0,1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    if puddle:
        q=noise(W,H,2,5,seed+9); w=ss(1-puddle,1-puddle+.03,q); rim=ss(1-puddle-.10,1-puddle,q)*(1-w); c=c*(1-.55*w[...,None])*(1-.3*rim[...,None]); r=mix(r*(1-.35*rim),np.full_like(r,.045),w); n=mix(n,np.dstack([np.zeros((H,W,2),np.float32),np.ones((H,W,1),np.float32)]),w*.97); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    if crack: ck=cv2.GaussianBlur(cracks(W,H,seed,crack),(0,0),.7); c=c*(1-.55*ck[...,None])
    save(name,np.clip(c,0,1).astype(np.float32),n.astype(np.float32),r.astype(np.float32)); return c
def paintedwood(name,paint,seed=0,size=1024,peel=0.,wood=(.30,.21,.13),rx=1):
    s=load('wood_peeling_paint_weathered','c',size); n=dec(load('wood_peeling_paint_weathered','n',size)); r=load('wood_peeling_paint_weathered','r',size,g=True)
    s=np.rot90(s).copy(); n=np.rot90(n).copy(); n=np.dstack([-n[...,1],n[...,0],n[...,2]]); r=np.rot90(r).copy()
    warm=s[...,0]-s[...,2]; m=ss(.02+peel,.10+peel,cv2.GaussianBlur(warm,(0,0),1.0)); g=noise(size,size,3,6,seed); l=lum(s); p=A(paint)*np.clip(.82+.35*(l/l.mean()-1)+.12*g,.4,1.2)[...,None]; w=A(wood)*np.clip(l/l.mean(),.4,1.8)[...,None]
    m=m*ss(.25,.6,g+.12); c=mix(p,w,m); c=mix(c,c*A([.55,.48,.37]),ss(.5,1,noise(size,size,5,6,seed+3))*.65); save(name,np.clip(c,0,1).astype(np.float32),(n*A([.7,.7,1])/np.linalg.norm(n*A([.7,.7,1]),axis=-1,keepdims=True)).astype(np.float32),np.clip(.38+.5*m+.1*r,0,1).astype(np.float32)); return c
def paintedmetal(name,paint,src='rusty_metal_04',seed=0,size=1024,rust=(.23,.105,.05),lo=.36,hi=.5,amt=0.):
    s=load(src,'c',size); n=dec(load(src,'n',size)); l=lum(s); blue=s[...,2]-s[...,0]*.55; g=noise(size,size,3,6,seed)
    x=cv2.GaussianBlur(l,(0,0),.8)*.55+.5*(blue-blue.min())/np.ptp(blue)+(g-.5)*.55; t=np.percentile(x,amt*100); m=ss(t-.012,t+.02,x); c=mix(A(rust)*np.clip(l/l.mean(),.35,2.0)[...,None],A(paint)*np.clip(.9+.25*(l-l.mean()),.6,1.15)[...,None],m)
    edge=np.abs(cv2.Laplacian(cv2.GaussianBlur(m,(0,0),2),cv2.CV_32F)); c=c*(1-np.clip(edge*6,0,.5)[...,None]); h=cv2.GaussianBlur(m.astype(np.float32),(0,0),1); n=ncomb(n,h2n(h,1.6)*A([1,1,0]),1); save(name,np.clip(c,0,1).astype(np.float32),n.astype(np.float32),np.clip(.88-.5*m,0,1).astype(np.float32),(0*m).astype(np.float32)); return c
def fabric(name,col,src='rough_linen',seed=0,size=1024,stripes=None,stain=.5,rx=2,ns=.8,blood=0.):
    W=H=size; s=rep(load(src,'c'),rx,rx,W,H); n=dec(rep(load(src,'n'),rx,rx,W,H))*A([ns,ns,1],np.float32); l=lum(s); c=A(col)*np.clip(l/l.mean(),.5,1.5)[...,None]
    if stripes:
        x=np.arange(W)/W
        for f,w,sc in stripes: c=mix(c,A(sc)*np.clip(l/l.mean(),.6,1.4)[...,None],np.repeat((np.abs(((x*f)%1)-.5)<w).astype(np.float32)[None],H,0)*.85)
    q=noise(W,H,3,5,seed); 
    for lv in(.6,.68,.78): c=mix(c,c*A([.72,.58,.38]),np.exp(-((q-lv)/.014)**2)*.7*stain)
    c=mix(c,c*A([.80,.70,.52]),ss(.58,.9,q)*stain); g=noise(W,H,5,6,seed+2); c=mix(c,c*A([.55,.5,.43]),ss(.45,1,g)*.6*stain)
    if blood: b=ss(1-blood,1-blood+.05,noise(W,H,4,5,seed+5)*.75+g*.25); c=mix(c,A([.105,.030,.018])*np.clip(l/l.mean(),.6,1.4)[...,None],b*.9)
    n/=np.linalg.norm(n,axis=-1,keepdims=True); save(name,np.clip(c,0,1).astype(np.float32),n.astype(np.float32),np.full((H,W),.92,np.float32)); return c
def porcelain():
    W=H=1024; n1=noise(W,H,3,6,3); dr=drips(W,H,9,26,0,1.,(3,18)); c=A([.70,.70,.66])*np.ones((H,W,3)); c=mix(c,c*A([.50,.30,.14]),np.clip(dr*1.1,0,1)); c=mix(c,c*A([.62,.55,.40]),ss(.5,1,n1)*.7); ck=cv2.GaussianBlur(cracks(W,H,8,5),(0,0),.6); c=c*(1-.5*ck[...,None]); r=np.clip(.09+.45*ss(.5,1,n1)+.4*dr,0,1); save('porc',c.astype(np.float32),np.dstack([np.zeros((H,W,2)),np.ones((H,W))]).astype(np.float32),r.astype(np.float32)); return c
JOBS={
 'wtile':tilewall,'wpap':lambda:wallpaper('wpap',(.42,.36,.24),(.27,.20,.12),(.22,.15,.09),4),'wpap2':lambda:wallpaper('wpap2',(.33,.38,.31),(.20,.25,.20),(.30,.24,.15),14),
 'wbase':basewall,'ceil':lambda:ceiling('ceil','white_plaster_rough_01',(.62,.60,.53),21,1.,.55),'ceilb':lambda:ceiling('ceilb','dirty_concrete',(.36,.35,.32),31,.9,.45),
 'fchk':lambda:floor('fchk','floor_tiles_06',2,(.40,.385,.35),.55,.9,(.10,.55),.62,41,ns=.8),'fparq':lambda:floor('fparq','herringbone_parquet',2,(.27,.185,.105),.35,1,(.22,.6),.6,42),
 'fplank':lambda:floor('fplank','wood_floor_worn',2,(.29,.145,.075),.25,1,(.24,.7),.6,43),'ftile':lambda:floor('ftile','brown_floor_tiles',2,(.36,.27,.19),.4,1,(.10,.5),.65,44,puddle=.30),
 'fconc':lambda:floor('fconc','damaged_concrete_floor',2,(.23,.22,.20),.4,1,(.35,.8),.5,45,puddle=.27,crack=6),'flino':lambda:floor('flino','rectangular_parquet',2,(.30,.20,.125),.25,1,(.16,.55),.6,46),
 'dwood':lambda:paintedwood('dwood',(.66,.635,.55),1),'dwoodb':lambda:paintedwood('dwoodb',(.30,.37,.36),2,peel=.01),'wvar':lambda:simple('wvar','wood_table_worn',1024,(.20,.105,.052),.35,1.1,(.18,.75),ns=.8),
 'wcab':lambda:simple('wcab','wood_cabinet_worn_long',1024,(.185,.105,.055),.35,1.,(.22,.8)),'mwhite':lambda:paintedmetal('mwhite',(.60,.59,.53),seed=1,amt=.27),'mgreen':lambda:paintedmetal('mgreen',(.20,.27,.215),seed=2,amt=.30),
 'mgrey':lambda:paintedmetal('mgrey',(.27,.29,.30),seed=3,amt=.33),'mrust':lambda:simple('mrust','rusty_metal_05',1024,(.22,.115,.062),.5,1.,(.5,.95),0),'msteel':lambda:simple('msteel','Metal032',1024,(.42,.42,.41),.2,1.,(.22,.6),1.,grime=.4),
 'fab':lambda:fabric('fab',(.56,.545,.49),seed=4,stain=.55),'fabg':lambda:fabric('fabg',(.60,.59,.54),seed=9,stain=.8,blood=.13),'fabs':lambda:fabric('fabs',(.52,.50,.43),seed=5,stripes=[(12,.10,(.20,.25,.36)),(12,.03,(.42,.16,.12)),(24,.02,(.25,.27,.33))],stain=.95,rx=2),
 'fabw':lambda:fabric('fabw',(.155,.165,.185),src='hessian_230',seed=6,stain=.35,rx=2),'fabc':lambda:fabric('fabc',(.10,.095,.09),src='hessian_230',seed=8,stain=.2,rx=2),'fabr':lambda:fabric('fabr',(.24,.07,.05),src='terry_cloth',seed=12,stain=.5,rx=2),
 'leat':lambda:simple('leat','brown_leather',1024,(.115,.060,.036),.3,1,(.25,.7)),'porc':porcelain,'plas':lambda:simple('plas','Plastic006',512,(.045,.036,.03),.1,1,(.2,.5)),'pap':lambda:simple('pap','Paper004',512,(.62,.58,.47),.2,1,(.75,.95),grime=.45),
}
if __name__=='__main__':
    import time
    for k in (sys.argv[1:] or JOBS):
        t=time.time(); JOBS[k](); print(k,round(time.time()-t,1),flush=True)
