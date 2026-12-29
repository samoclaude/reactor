import sys; sys.path.insert(0,'/home/claude/th/nanny')
from nanny1 import *
H=shape(); B=Body(H); V=B.V; n=H.nbody; S=2048
im=cv2.imread('/home/claude/th/dl/skinmaker/static/compositor/old_lightskinned_female_diffuse.png')[:,:,::-1].astype(np.float32)/255
J=lambda k: V[H.gv[k]].mean(0)
el,er=J('joint-l-eye'),J('joint-r-eye'); mo=V[H.gv['joint-mouth']].mean(0) if 'joint-mouth' in H.gv else J('joint-jaw'); P=V[:n]
jm=J('joint-jaw'); print('eyes',el,er,'jaw',jm)
lipc=np.array([0,min(P[(np.abs(P[:,0])<.01)&(P[:,2]>el[2]-.11)&(P[:,2]<el[2]-.05),1]),0]); 
# mouth centre from weights
lv=[i for bn in WD if bn.startswith('oris') for i,w in WD[bn] if w>.4 and i<n]; mc=P[lv].mean(0); print('mouth',mc)
de=np.minimum(np.linalg.norm((P-el)*[1,.6,1.15],axis=1),np.linalg.norm((P-er)*[1,.6,1.15],axis=1)); dm=np.linalg.norm((P-mc)*[.62,.7,1.35],axis=1); hz=P[:,2]; face=((hz>el[2]-.20)&(P[:,1]<el[1]+.09)).astype(np.float32)
hands=np.maximum(ss(.10,.02,np.linalg.norm(P-J('joint-l-hand-3'),axis=1)-.10),ss(.10,.02,np.linalg.norm(P-J('joint-r-hand-3'),axis=1)-.10)); tip=np.zeros(n)
for s in 'lr':
    for f in range(1,6): t=J(f'joint-{s}-finger-{f}-4'); tip=np.maximum(tip,np.exp(-(np.linalg.norm(P-t,axis=1)/.022)**2))
feet=ss(.16,.04,hz-hz.min()); neck=((hz>el[2]-.42)&(hz<el[2]-.13)&(np.abs(P[:,0])<.12)).astype(np.float32); head=(hz>el[2]-.34).astype(np.float32)*(np.abs(P[:,0])<.14)
val=np.stack([np.exp(-(de/.027)**2),np.exp(-(dm/.026)**2),face,hands,tip,feet,neck,head],1); M,mk=uvpaint(H,val,S); M=np.stack([cv2.GaussianBlur(M[...,i],(0,0),3) for i in range(M.shape[2])],-1)
sock,mou,fa,ha,ti,fe,ne,hd=[M[...,i] for i in range(8)]
keep=np.clip(fa+ha+fe+ne+hd,0,1)              # everything else is hidden by the gown: plain colour only
l=im@np.array([.3,.59,.11],np.float32); base=np.array([.50,.485,.455],np.float32); lm=cv2.GaussianBlur(l,(0,0),60); det=np.clip(l/np.maximum(lm,.05),.3,1.5)
c=(im*.42+l[...,None]*.58)*np.array([.80,.80,.79],np.float32); c=c*(.55+.45*np.clip(det,.4,1.3)**1.6)[...,None]*1.32
n1=noise(S,S,14,6,3); n2=noise(S,S,60,4,4); n3=noise(S,S,6,5,5)
c=c*(1-.34*ss(.45,.95,n1)[...,None]*np.array([.75,.9,.75],np.float32)); c=mix_(c,np.array([.36,.35,.40],np.float32),ss(.62,.95,n3)*.35) if False else c
vein=np.exp(-(np.abs(noise(S,S,16,4,8)-.5)/.013)**2)*ss(.45,.8,n3); c=c*(1-vein[...,None]*np.array([.34,.24,.10],np.float32)*keep[...,None])
c=c*(1-np.clip(sock*1.28,0,1)[...,None]*np.array([.80,.88,.80],np.float32)); c=c*(1-np.clip(mou*1.0,0,1)[...,None]*np.array([.52,.72,.68],np.float32)); 
# tear stains below the eyes
val2=np.stack([np.exp(-((np.abs(P[:,0])-abs(el[0])-.002)/.0075)**2)*ss(.0,.012,el[2]-hz)*ss(.105,.02,el[2]-hz)*(P[:,1]<el[1]+.02)],1); tr,_=uvpaint(H,val2,S); tr=cv2.GaussianBlur(tr[...,0],(0,0),2)*(.35+.9*noise(S,S,90,4,12,ax=1)); c=c*(1-np.clip(tr,0,1)[...,None]*np.array([.70,.84,.86],np.float32))
c=c*(1-np.clip(ti*1.15,0,.95)[...,None]*np.array([.86,.92,.93],np.float32)); c=c*(1-(ha*ss(.4,.9,n1)*.45)[...,None]); c=c*(1-(fe*ss(.3,.9,n2)*.65)[...,None])
c=np.where(keep[...,None]>.02,c,base*np.ones_like(c)); c=np.clip(c,0,1)
h=cv2.GaussianBlur(l,(0,0),1.1)-cv2.GaussianBlur(l,(0,0),9); h=h*keep+.010*(n2-.5)*keep; from kit import h2n,enc
nm=h2n(h.astype(np.float32),15.); r=np.clip(.52-.10*n2+.28*ha-.22*sock-.25*mou+.1*vein,.2,1)*keep+.6*(1-keep)
# mouth cavity and tongue patch: almost black
S4=S/2048; yy,xx=np.mgrid[0:S,0:S]/S; cav=((xx>.745)&(xx<.94)&(yy>.845))|((xx<.165)&(yy>.355)&(yy<.465))|((xx>.24)&(xx<.44)&(yy>.63)&(yy<.80)); c=np.where(cav[...,None],c*np.array([.16,.05,.045],np.float32),c); r=np.where(cav,.25,r)
w=lambda f,a,q=92: cv2.imwrite(f,(np.clip(a,0,1)[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
w('skin_c.webp',c); w('skin_n.webp',enc(nm)); w('skin_r.webp',np.dstack([1-.5*sock,r,np.zeros_like(r)]).astype(np.float32)); cv2.imwrite('/tmp/sk.jpg',(cv2.resize(c,(900,900),interpolation=cv2.INTER_AREA)[...,::-1]*255).astype(np.uint8))
