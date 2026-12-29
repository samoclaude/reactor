import sys; sys.path.insert(0,'/home/claude/th/nanny'); sys.path.insert(0,'/home/claude/th/tex'); sys.path.insert(0,'/home/claude/th/world')
from rigkit import *
from kit import noise,ss,h2n,enc
from scipy.spatial import cKDTree
import cv2,pickle
def tri_split(v,faces,vt):
    m={};I=[];vi=[];ti=[]
    for fv,ft in faces:
        q=[]
        for a,b in zip(fv,ft):
            if (a,b) not in m: m[a,b]=len(vi); vi.append(a); ti.append(b)
            q.append(m[a,b])
        for k in range(1,len(q)-1): I.append((q[0],q[k],q[k+1]))
    return np.array(vi),vt[np.array(ti)],np.array(I)
def normals(v,t):
    n=np.zeros_like(v); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for q in range(3): np.add.at(n,t[:,q],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def person(suit,shoes,hair,H,band=True,handband=True):
    B=Body(H); V=B.V; n=H.nbody; P=V[:n]; hi=B.names.index('head'); parts={}; J=lambda k: V[H.gv[k]].mean(0); el=J('joint-l-eye')
    bf=body_faces(H); nb=normals(P,tri(bf)); hz=P[:,2]; armW=sum(B.W[:n,B.names.index(b)] for b in B.names if b.startswith(('lowerarm','hand','thumb','index','middle','ring','pinky')))
    head=hz>el[2]-.27; hand=(armW>.5)&(np.abs(P[:,0])>np.abs(J('joint-l-hand')[0])-.07); keep=(head&(np.abs(P[:,0])<.14))|hand
    fs=[(fv,ft) for fv,ft in bf if all(keep[a] for a in fv)]; vi,uv,I=tri_split(P,fs,H.vt); parts['pskin']=dict(p=P[vi],n=nb[vi],t=uv,i=I,w=B.W[:n][vi])
    def prox(nm,path,wfix=None,tk=None):
        pr=H.proxy(path); v=bl(pr['v']); a,b,c=tri_split(v,pr['f'],pr['vt']); ii,ww=pr['bind']; w=(B.W[ii]*np.clip(ww,0,1)[...,None]).sum(1); w/=w.sum(1,keepdims=True)+1e-9
        # helper vertices of the base mesh carry no weights: borrow from the skin
        d,j=cKDTree(P).query(v,4); wn=(B.W[:n][j]/(d[...,None]+.004)).sum(1); wn/=wn.sum(1,keepdims=True); w=wn
        if wfix is not None: w=np.zeros_like(w); w[:,wfix]=1
        parts[nm]=dict(p=v[a],n=normals(v,tri(pr['f']))[a],t=b,i=c,w=w[a])
    prox('suit',AS+f'clothes/{suit}/{suit}.mhclo'); prox('shoes',AS+f'clothes/{shoes}/{shoes}.mhclo')
    if hair: prox('phair',AS+f'hair/{hair}/{hair}.mhclo',hi)
    prox('peye',MH+'eyes/high-poly/high-poly.mhclo',hi)
    def shell(sel,off,it,uvf,name,wf=None):
        ks=[(fv,ft) for fv,ft in bf if all(sel[a] for a in fv)]; ids=sorted({a for fv,_ in ks for a in fv}); mp={a:i for i,a in enumerate(ids)}; v=P[ids].copy(); nn=nb[ids]; I=np.array([[mp[a] for a in t] for t in tri(ks)]); NB=[set() for _ in ids]
        for a,b,c in I: NB[a]|={b,c}; NB[b]|={a,c}; NB[c]|={a,b}
        v=v+nn*off
        for _ in range(it): m=np.array([v[list(s)].mean(0) for s in NB]); v=v*.5+m*.5
        nn=normals(v,I); v=v+nn*off*.6; t=uvf(v); 
        # duplicate seam vertices for cylindrical uv
        T0=t[I]; I=I.copy(); bad=np.where((T0[...,0].max(1)-T0[...,0].min(1))>.5)[0]; ex={}; v=list(v); nn=list(nn); t=list(t); w=[B.W[:n][a] for a in ids]
        for q in bad:
            for c in range(3):
                a=I[q,c]
                if t[a][0]<.5:
                    if a not in ex: ex[a]=len(v); v.append(v[a]); nn.append(nn[a]); t.append(t[a]+np.array([1.,0])); w.append(w[a])
                    I[q,c]=ex[a]
        t=np.array(t); parts[name]=dict(p=np.array(v),n=np.array(nn),t=t*np.array([2.,1.]) if name=='bandH' else t,i=I,w=np.array(w))
    if band:
        cy=el[1]+.085; shell((hz>el[2]-.135)&(np.abs(P[:,0])<.125),.007,3,lambda v: np.stack([(np.arctan2(v[:,0],-(v[:,1]-cy))/(2*np.pi)+.5),v[:,2]*3.2+np.arctan2(v[:,0],-(v[:,1]-cy))/(2*np.pi)*.12],1),'bandH')
        # cut hair under the bandage
        if hair: del parts['phair']
    if handband:
        for s in 'lr':
            a,b=J(f'joint-{s}-hand'),J(f'joint-{s}-finger-3-1'); ax=(b-a)/np.linalg.norm(b-a); tq=(P-a)@ax; L_=np.linalg.norm(b-a); rad=np.linalg.norm(P-a-tq[:,None]*ax,axis=1); sel=(tq>-.035)&(tq<L_*1.02)&(rad<.075); u=np.cross(ax,[0,1,0]); u/=np.linalg.norm(u); w_=np.cross(ax,u)
            shell(sel,.0045,2,lambda v,a=a,ax=ax,u=u,w_=w_: np.stack([np.arctan2((v-a)@u,(v-a)@w_)/(2*np.pi)+.5,((v-a)@ax)*6.5],1),'band_'+s)
    for d in parts.values(): w=np.maximum(d['w'],0); d['w']=w/w.sum(1,keepdims=True)
    return dict(parts=parts,names=B.names,par=B.par,head=B.head,tail=B.tail,floor=float(min(P[:,2].min(),parts['shoes']['p'][:,2].min())),mo=[],el=el,B=B)
if __name__=='__main__':
    Hm=human('male','young','averagemuscle','averageweight',.55,{}); 
    M=person('male_casualsuit05','shoes02',None,Hm); print({k:(len(d['p']),len(d['i'])) for k,d in M['parts'].items()}); B=M.pop('B'); pickle.dump(M,open('man.pkl','wb'))
    Hp=human('male','old','minmuscle','minweight',.5,{}); Pp=person('male_casualsuit02','shoes03',None,Hp,True,False); Pp.pop('B'); del Pp['parts']['shoes']; pickle.dump(Pp,open('pat.pkl','wb')); print({k:(len(d['p']),len(d['i'])) for k,d in Pp['parts'].items()})
    # textures
    O='/home/claude/th/tex/out/'; w=lambda f,a,q=88: cv2.imwrite(O+f,(np.clip(a,0,1)[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]); rd=lambda p,s: cv2.resize(cv2.imread(p)[:,:,::-1].astype(np.float32)/255,(s,s),interpolation=cv2.INTER_AREA)
    c=rd('mh/base/clothes/male_casualsuit05/male_casualsuit05_diffuse.png',1024); nn=rd('mh/base/clothes/male_casualsuit05/male_casualsuit05_normal.png',1024); g=noise(1024,1024,8,6,3); c=c*(1-.45*ss(.45,1,g)[...,None]); w('suit_c.webp',c*.9); w('suit_n.webp',nn); w('suit_r.webp',np.dstack([np.ones((1024,1024)),.82-.1*g,np.zeros((1024,1024))]).astype(np.float32))
    s=np.arange(1024)/1024; st=(np.abs((s*26)%1-.5)<.17).astype(np.float32)[None].repeat(1024,0); pj=np.array([.50,.51,.47],np.float32)*(1-st[...,None])+np.array([.20,.24,.31],np.float32)*st[...,None]; pj=pj*(1-.5*ss(.35,.95,g)[...,None]*np.array([.6,.8,1.],np.float32)); w('paj_c.webp',pj); w('shoes_c.webp',rd('mh/base/clothes/shoes02/shoes02_diffuse.png',512)*.8)
    # bandage strips
    S=1024; y=np.arange(S)/S; x=s; X,Y=np.meshgrid(x,y); wob=noise(S,S,3,4,9)*.05; k=(Y*7+np.round(X*1)*0+wob+.18*np.sin(X*6.283*2)); e=(k%1); idx=np.floor(k); sh=ss(0,.10,e)*(.75+.25*ss(1,.8,e)); wv=.90+.10*np.sin(X*S*.9)*np.sin(Y*S*.9); g1=noise(S,S,5,6,4); g2=noise(S,S,14,5,5); b=np.array([.60,.575,.50],np.float32)*(sh*wv*(.86+.2*g2))[...,None]; b=b*(1-ss(.5,.95,g1)[...,None]*np.array([.30,.45,.62],np.float32)); bl_=ss(.74,.86,g1*.6+g2*.4); b=b*(1-bl_[...,None])+np.array([.16,.045,.03],np.float32)*bl_[...,None]; h=ss(0,.10,e)*.6+.05*np.sin(X*S*.9)*np.sin(Y*S*.9); w('band_c.webp',b); w('band_n.webp',enc(h2n(h.astype(np.float32),3.)))
    sk=rd('/home/claude/th/dl/skinmaker/static/compositor/young_lightskinned_male_diffuse.png',2048); mk,_=uvpaint(Hm,((bl(Hm.v)[:Hm.nbody,2]>1.2-1.0)|True).astype(float),256) if False else (None,None)
    hdv=bl(Hm.v)[:Hm.nbody]; el=M['el']; kp=((hdv[:,2]>el[2]-.3)&(np.abs(hdv[:,0])<.14))|(np.abs(hdv[:,0])>.42); m,_=uvpaint(Hm,kp.astype(np.float32),1024); m=cv2.dilate(m[...,0],np.ones((7,7))); sk=cv2.resize(sk,(1024,1024),interpolation=cv2.INTER_AREA)*np.array([.74,.72,.72],np.float32); sk=np.where(m[...,None]>.2,sk,np.array([.42,.36,.32],np.float32)); w('pskin_c.webp',sk)
