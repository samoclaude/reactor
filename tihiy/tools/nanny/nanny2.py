import sys; sys.path.insert(0,'/home/claude/th/nanny')
from nanny1 import *
import bpy,mathutils,pickle
exec(open('/home/claude/th/nanny/bkit.py').read())
H=shape(); B=Body(H); V=B.V; n=H.nbody; P=V[:n]; J=lambda k: V[H.gv[k]].mean(0); r0=np.random.default_rng(5)
FLOOR=P[:,2].min(); el=J('joint-l-eye'); sh=J('joint-l-shoulder'); nk=J('joint-neck'); hipz=J('joint-l-upper-leg')[2]; wz=J('joint-spine-3')[2] if 'joint-spine-3' in H.gv else hipz+.25
armW=sum(B.W[:n,B.names.index(b)] for b in B.names if b.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')))
tors=(armW<.35)&(P[:,2]<nk[2]+.075)&(P[:,2]>FLOOR+.2); T_=P[tors]
def section(z,dz=.02,nth=64,yc=0):
    q=T_[np.abs(T_[:,2]-z)<dz]; th=np.linspace(0,2*np.pi,nth,endpoint=False); d=np.stack([np.cos(th),np.sin(th)],1); s=((q[:,:2]-[0,yc])@d.T).max(0); return th,s     # support function
def hull(z,yc,m):
    th,s=section(z,yc=yc); s=s+m; ds=(np.roll(s,-1)-np.roll(s,1))/(2*(th[1]-th[0])); x=s*np.cos(th)-ds*np.sin(th); y=s*np.sin(th)+ds*np.cos(th); return np.stack([x,y+yc],1)
ztop=nk[2]+.030; zbot=FLOOR+.40; NR=78; NC=64; zs=np.concatenate([np.linspace(ztop,sh[2]-.05,18),np.linspace(sh[2]-.05,hipz+.02,28)[1:],np.linspace(hipz+.02,zbot,NR-40)[1:]]); NR=len(zs); rings=[]; hip=None
for z in zs:
    yc=float(np.clip(np.interp(z,[FLOOR,hipz,nk[2]],[P[(P[:,2]<FLOOR+.3)][:,1].mean(),T_[np.abs(T_[:,2]-hipz)<.05][:,1].mean(),nk[1]]),-1,1)); m=np.interp(z,[zbot,hipz,wz,sh[2]-.12,ztop],[.05,.034,.022,.020,.008])
    if z>hipz-.02: q=hull(z,yc,m); hip=(q,yc)
    else: q=(hip[0]-[0,hip[1]])*(1+.20*(hipz-z)/(hipz-zbot))+[0,hip[1]]
    a=np.arange(NC)/NC*2*np.pi; k=ss(wz-.02,wz-.20,np.array(z)); q=q*(1)+np.stack([np.cos(a),np.sin(a)],1)*(np.sin(a*11+.5)*.013+np.sin(a*7+z*3)*.006)[:,None]*k; rings.append(np.column_stack([q,np.full(NC,z)]))
G0=np.array(rings); 
def tubef(nr,nc): return [(i*nc+j,i*nc+(j+1)%nc,(i+1)*nc+(j+1)%nc,(i+1)*nc+j) for i in range(nr-1) for j in range(nc)]
def sleeve(s):
    a,b,c=J(f'joint-{s}-shoulder'),J(f'joint-{s}-elbow'),J(f'joint-{s}-hand'); pts=[]; NS=34; mk=armW>.5; Q=P[mk&((P[:,0]>0) if s=='l' else (P[:,0]<0))]; out=[]
    for i in range(NS):
        t=i/(NS-1)*1.62; c0=a+(b-a)*t if t<1 else b+(c-b)*(t-1); d=nz_(b-a)*(1-ss(.9,1.1,np.array(t)))+nz_(c-b)*ss(.9,1.1,np.array(t)); d=nz_(d); u=nz_(np.cross(d,[0,1,0])); v=np.cross(d,u); near=Q[np.abs((Q-c0)@d)<.03]; R_=np.percentile(np.linalg.norm((near-c0)-((near-c0)@d)[:,None]*d,axis=1),90) if len(near)>5 else .05
        R_=min(R_,.075)+.018+.010*ss(1.1,1.6,np.array(t)); th=np.arange(22)/22*2*np.pi; out.append(c0+np.cos(th)[:,None]*u*R_+np.sin(th)[:,None]*v*R_)
    return np.array(out)
nz_=lambda v: np.asarray(v,float)/np.linalg.norm(v)
if not os.path.exists('gown.npz') or '--sim' in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
    F=[tuple(x[0]) for x,g in zip(H.f,H.fg) if g=='body']; bo=mesh('body',P,[(f,f) for f in F]); m=bo.modifiers.new('c','COLLISION'); bo.collision.thickness_outer=.006; bo.collision.cloth_friction=12; res={}
    parts={'g':(G0.reshape(-1,3),NR,NC),'sl':(sleeve('l').reshape(-1,3),34,22),'sr':(sleeve('r').reshape(-1,3),34,22)}; obs={}
    for k,(v,nr,nc) in parts.items():
        o=mesh(k,v,[(f,f) for f in tubef(nr,nc)]); pin=o.vertex_groups.new(name='pin'); shr=o.vertex_groups.new(name='shr')
        for i in range(nr):
            z=v[i*nc:(i+1)*nc,2].mean(); w=(1. if i<3 else .5 if i<8 else 0) if k=='g' else (1. if i<6 else .4 if i<10 else .6 if i>nr-3 else 0)
            if w: pin.add(list(range(i*nc,(i+1)*nc)),w,'REPLACE')
            if k=='g': q=math.exp(-((z-wz-.02)/.035)**2); 
            else: q=0
            if q>.05: shr.add(list(range(i*nc,(i+1)*nc)),q,'REPLACE')
        c=o.modifiers.new('cl','CLOTH'); s=c.settings; s.quality=7; s.mass=.28; s.tension_stiffness=14; s.compression_stiffness=8; s.shear_stiffness=4; s.bending_stiffness=.10; s.vertex_group_mass='pin'; s.vertex_group_shrink='shr'; s.shrink_min=0; s.shrink_max=.16; s.air_damping=1.2; c.collision_settings.distance_min=.006; c.collision_settings.collision_quality=3; obs[k]=o
    S.frame_end=46
    for f in range(1,47): S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for k,o in obs.items(): e=o.evaluated_get(dg).to_mesh(); res[k]=np.array([x.co[:] for x in e.vertices])
    np.savez('gown.npz',**res); print('sim done')
g=np.load('gown.npz'); print({k:(g[k].min(0).round(2),g[k].max(0).round(2)) for k in g.files})
# ------------------------------------------------------------ assemble
from scipy.spatial import cKDTree
mo_=morphs(H,B); MO=['blink','wide','scream','grin']; PARTS={}
def normals(v,t):
    n_=np.zeros_like(v); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for q in range(3): np.add.at(n_,t[:,q],fn)
    return n_/(np.linalg.norm(n_,axis=1,keepdims=True)+1e-12)
def split(v,faces,vt,extra=()):
    """per (vertex,uv) unique"""
    m={};I=[];vi=[];ti=[]
    for fv,ft in faces:
        q=[]
        for a,b in zip(fv,ft):
            k=(a,b)
            if k not in m: m[k]=len(vi); vi.append(a); ti.append(b)
            q.append(m[k])
        for k in range(1,len(q)-1): I.append((q[0],q[k],q[k+1]))
    vi=np.array(vi); return vi,vt[np.array(ti)],np.array(I)
kdB=cKDTree(P)
def nearW(v,k=6,sm=0,mask=None):
    pts=P if mask is None else P[mask]; kd=kdB if mask is None else cKDTree(pts); WB=B.W[:n] if mask is None else B.W[:n][mask]; d,i=kd.query(v,k); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); return (WB[i]*w[...,None]).sum(1)
def gridsm(W_,nr,nc,it,wrap=True):
    a=W_.reshape(nr,nc,-1)
    for _ in range(it): u=np.concatenate([a[:1],a[:-1]]); d=np.concatenate([a[1:],a[-1:]]); l_=np.roll(a,1,1) if wrap else np.concatenate([a[:,:1],a[:,:-1]],1); r_=np.roll(a,-1,1) if wrap else np.concatenate([a[:,1:],a[:,-1:]],1); a=a*.4+(u+d+l_+r_)*.15
    return a.reshape(nr*nc,-1)
# --- body: keep head, neck, hands+forearms, shins+feet
hz=P[:,2]; wr=J('joint-l-elbow'); keep=(hz>nk[2]-.10)|(armW>.5)&(np.abs(P[:,0])>.33)|(hz<FLOOR+.55)
bf=[(fv,ft) for (fv,ft),g_ in zip(H.f,H.fg) if g_=='body' and all(keep[a] for a in fv)]
import bpy
def subdiv(faces):
    """one Catmull-Clark step on head only is done in blender"""
    return faces
vi,uv,I=split(P,bf,H.vt); nb=normals(P,tri(bf)); PARTS['skin']=dict(p=P[vi],n=nb[vi],t=uv,i=I,w=B.W[:n][vi],mo={k:mo_[k][:n][vi] for k in MO})
W3=lambda pr,D: (D[pr['bind'][0]]*pr['bind'][1][:,:,None]).sum(1)
eye=H.proxy(MH+'eyes/high-poly/high-poly.mhclo'); te=H.proxy(AS+'teeth/teeth_shape03/teeth_shape03.mhclo'); tc=te['v'].mean(0); te['v']=(te['v']-tc)*[.82,1.10,.88]+tc+[0,.0,-.03]; to=H.proxy(AS+'tongue/tongue01/tongue01.mhclo'); hi=B.names.index('head')
for nme,pr in(('eye',eye),('teeth',te),('tongue',to)):
    v=bl(pr['v']); a,b,c=split(v,pr['f'],pr['vt']); w=np.zeros((len(a),len(B.names)),np.float32); w[:,hi]=1; PARTS[nme]=dict(p=v[a],n=normals(v,tri(pr['f']))[a],t=b,i=c,w=w,mo={k:(W3(pr,mo_[k])[a] if k in('scream','grin') or nme!='eye' else np.zeros((len(a),3))) for k in MO}); 
j_=B.head['jaw']; Rj_=axang([1,0,0],math.radians(37)); tp=PARTS['teeth']['p']; zmid=np.median(tp[:,2]); low=tp[:,2]<zmid; TJ=(tp-j_)@Rj_.T+j_+np.array([0,.006,-.034]); PARTS['teeth']['mo']['scream']=np.where(low[:,None],TJ-tp,np.array([0,-.004,-.010])*np.ones((len(tp),1))); PARTS['teeth']['mo']['grin']=np.zeros_like(tp); PARTS['teeth']['mo']['wide']=np.zeros_like(tp); PARTS['teeth']['mo']['blink']=np.zeros_like(tp)
# eyes: rigid for eyelid morphs
PARTS['eye']['mo']={k:np.zeros((len(PARTS['eye']['p']),3)) for k in MO}
# --- gown
def gridpart(v,nr,nc,wrap,su,sv):
    v=v.reshape(nr,nc,3); 
    if wrap: v=np.concatenate([v,v[:,:1]],1); nc+=1
    q=v.reshape(-1,3); I=[]
    for i in range(nr-1):
        for j in range(nc-1): a=i*nc+j; I+=[[a,a+nc,a+nc+1],[a,a+nc+1,a+1]]
    I=np.array(I); nn=normals(q,I); 
    if wrap: a=nn.reshape(nr,nc,3); s=a[:,0]+a[:,-1]; s/=np.linalg.norm(s,axis=1,keepdims=True); a[:,0]=s; a[:,-1]=s; nn=a.reshape(-1,3)
    cen=v.mean(1,keepdims=True); 
    if ((q-np.repeat(cen,nc,1).reshape(-1,3))*nn).sum()<0: I=I[:,::-1]; nn=-nn
    d=np.linalg.norm(np.diff(v,axis=0),axis=2).mean(1); L=np.concatenate([[0],np.cumsum(d)]); t=np.stack(np.meshgrid(np.arange(nc)/(nc-1)*su,-L*sv),-1).reshape(-1,2); return q,nn,t,I
gv=g['g']; q,nn,t,I=gridpart(gv,NR,NC,True,2.0,1.25); wg=nearW(q,8,0,armW<.5); x=q[:,0]; z=q[:,2]; NAM=B.names; ix={b:NAM.index(b) for b in NAM}
sk=ss(hipz+.03,hipz-.20,z); left=ss(-.11,.11,x); ws=np.zeros_like(wg); th=.80-.34*ss(hipz-.25,zbot,z); cf=ss(hipz-.30,zbot-.02,z)*.42; ws[:,ix['thigh_l']]=left*th; ws[:,ix['thigh_r']]=(1-left)*th; ws[:,ix['calf_l']]=left*cf; ws[:,ix['calf_r']]=(1-left)*cf; ws[:,ix['pelvis']]=np.clip(1-th-cf,0,1); wg=wg*(1-sk[:,None])+ws*sk[:,None]; wg=gridsm(wg,NR,NC+1,10,False); PARTS['gown']=dict(p=q,n=nn,t=t,i=I,w=wg)
for s in('sl','sr'):
    q,nn,t,I=gridpart(g[s],34,22,True,.45,1.25); mk=(armW>.12)&((P[:,0]>0) if s=='sl' else (P[:,0]<0)); w=nearW(q,8,0,mk|(np.abs(P[:,0])>.13)&(P[:,2]>sh[2]-.12)); PARTS['gown_'+s]=dict(p=q,n=nn,t=t+[.3 if s=='sl' else .8,0],i=I,w=gridsm(w,34,23,3,False))
# --- apron: front part of the gown pushed outwards
Gp=PARTS['gown']; a=Gp['p'].reshape(NR,NC+1,3); an=Gp['n'].reshape(NR,NC+1,3); aw=Gp['w'].reshape(NR,NC+1,-1); ang=np.arange(NC+1)/NC*2*np.pi; front=np.array([j for j in range(NC+1) if abs(((ang[j]-1.5*np.pi+np.pi)%(2*np.pi))-np.pi)<1.12]); bib=np.array([j for j in range(NC+1) if abs(((ang[j]-1.5*np.pi+np.pi)%(2*np.pi))-np.pi)<.62])
def patch(rows,cols,off,uvo):
    v=a[np.ix_(rows,cols)]+an[np.ix_(rows,cols)]*off; nr,nc=len(rows),len(cols); q=v.reshape(-1,3); I=[]
    for i in range(nr-1):
        for j in range(nc-1): k=i*nc+j; I+=[[k,k+nc,k+nc+1],[k,k+nc+1,k+1]]
    I=np.array(I); nn=normals(q,I); 
    if (nn*an[np.ix_(rows,cols)].reshape(-1,3)).sum()<0: I=I[:,::-1]; nn=-nn
    t=np.stack(np.meshgrid(np.linspace(0,1,nc)*(.62 if nc>15 else .34),1-np.linspace(0,1,nr)*(.9 if nc>15 else .38)),-1).reshape(-1,2)+uvo; return dict(p=q,n=nn,t=t,i=I,w=aw[np.ix_(rows,cols)].reshape(nr*nc,-1))
rz=[i for i in range(NR) if zs[i]<wz+.02 and zs[i]>FLOOR+.50]; rb=[i for i in range(NR) if wz<=zs[i]<sh[2]-.10]
PARTS['apron']=patch(rz,front,.010,np.array([.04,.05])); PARTS['bib']=patch(rb,bib,.010,np.array([.66,.55]))
# --- kerchief: scalp shell
fw=P[:,1]; hd=(np.abs(P[:,0])<.12)&(hz>el[2]-.06); ey=el[1]; 
def cover(p): # plane from forehead to nape, >0 = covered
    return (p[:,2]-(el[2]+.062))-(p[:,1]-ey-.0)*(-.62)
earc=J('joint-l-eye'); cov=(cover(P)>0)&hd&~((np.abs(P[:,0])>.088)&(P[:,2]<el[2]-.01)&False)
kf=[(fv,ft) for (fv,ft) in bf if all(cov[a] for a in fv)]; ids=sorted({a for fv,_ in kf for a in fv}); mp={a:i for i,a in enumerate(ids)}; kv=P[ids].copy(); kn=nb[ids]; kI=np.array([[mp[a] for a in t_] for t_ in tri(kf)]); 
NB=[set() for _ in ids]
for a_,b_,c_ in kI: NB[a_]|={b_,c_}; NB[b_]|={a_,c_}; NB[c_]|={a_,b_}
kv=kv+kn*.013; edge=np.array([cover(P[i:i+1])[0]<.012 for i in ids])
for _ in range(14): m=np.array([kv[list(s)].mean(0) for s in NB]); kv=np.where(edge[:,None],kv*.75+m*.25,kv*.35+m*.65)
kv=kv+normals(kv,kI)*.009; kn=normals(kv,kI); fold=np.sin(kv[:,0]*70+np.sin(kv[:,2]*40)*1.5)*.0026*ss(-.05,.06,kv[:,1])+np.sin(kv[:,2]*95+kv[:,0]*30)*.0014; kv=kv+kn*fold[:,None]; kn=normals(kv,kI); wk=np.zeros((len(ids),len(NAM)),np.float32); wk[:,hi]=1; PARTS['scarf']=dict(p=kv,n=kn,t=np.stack([kv[:,0]*2.2+.5,kv[:,2]*2.2+kv[:,1]*1.2],1),i=kI,w=wk)
# rolled brim
bd=[i for i in range(len(ids)) if edge[i]]
# scarf tails at the nape
nape=np.array([0,P[(np.abs(P[:,0])<.02)&(np.abs(hz-(el[2]-.055))<.02)][:,1].max()+.012,el[2]-.050]); tails=[]
for s in(-1,1):
    nr,nc=9,5; q=[]
    for i in range(nr):
        t_=i/(nr-1); c=nape+np.array([s*(.012+.055*t_+.01*math.sin(t_*5)),.018+.012*math.sin(t_*4),-.005-.17*t_-.02*t_*s]); wd=.012+.040*t_
        for j in range(nc): u=j/(nc-1)-.5; q.append(c+np.array([u*wd*1.3,.010*math.cos(u*7+i),-.02*abs(u)*t_]))
    q=np.array(q); I=np.array([[i*nc+j,(i+1)*nc+j,(i+1)*nc+j+1] for i in range(nr-1) for j in range(nc-1)]+[[i*nc+j,(i+1)*nc+j+1,i*nc+j+1] for i in range(nr-1) for j in range(nc-1)]); w=np.zeros((len(q),len(NAM)),np.float32); tt=np.repeat(np.linspace(0,1,nr),nc); w[:,hi]=1-.55*tt; w[:,ix['neck_01']]=.55*tt; tails.append(dict(p=q,n=normals(q,I),t=np.stack([q[:,0]*2.2+.2,q[:,2]*2.2],1),i=I,w=w))
PARTS['tail0'],PARTS['tail1']=tails
# --- hair strands
cards=[]
def strand(root,out,L_,wd,seed,front):
    r=np.random.default_rng(seed); nr=11; pts=[np.array(root)]; d=nz_(np.array(out)*.7+np.array([0,0,-.7])); ph=r.random()*6
    for i in range(nr-1): d=nz_(d*.62+np.array([r.normal(0,.05)+.05*math.sin(i*.9+ph),r.normal(0,.05),-1.])*.38); pts.append(pts[-1]+d*L_/(nr-1))
    pts=np.array(pts)
    # keep outside the head / body
    for i in range(1,nr):
        dd,j=kdB.query(pts[i]); nrm=nb[j]; s=((pts[i]-P[j])*nrm).sum(); 
        if s<.010: pts[i]+=nrm*(.012-s)
    tw=nz_(np.cross(out,[0,0,1.])); a=r.uniform(-.5,.5); q=[];t=[];k0=r.integers(0,8)
    for i in range(nr): w=wd*(1-.45*i/(nr-1)); side=tw*math.cos(a+i*.05)+np.array([0,math.sin(a),0])*1; q+=[pts[i]-side*w/2,pts[i]+side*w/2]; t+=[[k0/8+.004,1-i/(nr-1)],[(k0+1)/8-.004,1-i/(nr-1)]]
    I=[]
    for i in range(nr-1): k=i*2; I+=[[k,k+2,k+3],[k,k+3,k+1]]
    q=np.array(q); hh=np.array(out,float); n_=np.tile(nz_(hh+[0,0,.35]),(len(q),1)); w=np.zeros((len(q),len(NAM)),np.float32); tt=np.repeat(np.linspace(0,1,nr),2); dz=root[2]-q[:,2]; b_=ss(.10,.32,dz)*.85; w[:,hi]=1-b_; w[:,ix['neck_01']]=b_*.5; w[:,ix['spine_03']]=b_*.5; return dict(p=q,n=n_,t=np.array(t),i=np.array(I),w=w)
rim=[ids[i] for i in range(len(ids)) if edge[i]]; rp=P[rim]; order=np.argsort(np.arctan2(rp[:,0],-(rp[:,1]-ey-.07))); rp=rp[order]; rnn=nb[rim][order]; k=0
for m_ in range(150):
    j=r0.integers(0,len(rp)); p_=rp[j]+rnn[j]*.010+np.array([0,0,.012]); az=math.atan2(p_[0],-(p_[1]-ey-.07)); fr=abs(az)<.75
    if fr and (r0.random()<.62 or abs(p_[0])<.022): continue
    cards.append(strand(p_,rnn[j]*[1,1,.2],r0.uniform(.20,.46)*(1. if not fr else .72),r0.uniform(.010,.026)*(1 if not fr else .7),m_,fr))
def cat(L_): 
    k=0; o={x:[] for x in('p','n','t','i','w')}
    for d in L_: [o[x].append(d[x]) for x in('p','n','t','w')]; o['i'].append(d['i']+k); k+=len(d['p'])
    return {x:np.concatenate(v) for x,v in o.items()}
PARTS['hair']=cat(cards)
# strand texture
if not os.path.exists('hair_c.png') or '--tex' in sys.argv:
    S_=1024; al=np.zeros((S_,S_),np.float32); sh_=np.zeros((S_,S_),np.float32)
    for c_ in range(8):
        for h_ in range(r0.integers(16,30)):
            x0=c_*128+r0.uniform(14,114); a_=r0.uniform(0,6); L_=r0.uniform(.6,1.); am=r0.uniform(1,8); w_=r0.choice([1,1,2]); v_=r0.uniform(.5,1.); pts=np.array([[np.clip(x0+am*math.sin(y/170+a_)+(64+c_*128-x0)*(.25*(y/S_)),c_*128+3,c_*128+124),y] for y in np.linspace(0,S_*L_,40)],np.int32); cv2.polylines(al,[pts],False,1.,int(w_),cv2.LINE_AA); cv2.polylines(sh_,[pts],False,float(v_),int(w_),cv2.LINE_AA)
    al=np.clip(al,0,1)*(1-.35*np.linspace(0,1,S_)[:,None]); hc=np.dstack([np.maximum(sh_,.35)*x for x in(.40,.385,.36)]); cv2.imwrite('hair_c.png',(np.dstack([hc[...,::-1],al])*255).astype(np.uint8))
for k_,d in PARTS.items():
    w=d['w']; w=np.maximum(w,0); w/=w.sum(1,keepdims=True); d['w']=w
print({k_:(len(d['p']),len(d['i'])) for k_,d in PARTS.items()})
pickle.dump(dict(parts=PARTS,names=B.names,par=B.par,head=B.head,tail=B.tail,floor=FLOOR,mo=MO,el=el),open('nanny.pkl','wb'))
if '--noview' not in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True); T='/home/claude/th/tex/out/'
    MM=dict(skin=imgmat('skin','skin_c.webp',.5,sss=.12),eye=imgmat('eye',TX+'eyes/materials/ice_eye.png',.1),teeth=imgmat('teeth',TX+'teeth/materials/teeth.png',.35,tint=(.55,.42,.25)),tongue=imgmat('tongue',TX+'tongue/tongue01/tongue01_diffuse.png',.35,tint=(.35,.18,.18)),hair=imgmat('hair','hair_c.png',.45,alpha=True),gown=imgmat('gown',T+'fab_c.webp',.9),apron=imgmat('apron',T+'fabg_c.webp',.9),scarf=imgmat('scarf',T+'fabg_c.webp',.9))
    def show(mix,off,tag):
        for k_,d in PARTS.items():
            v=d['p']+sum(d['mo'][a_]*b_ for a_,b_ in mix.items()) if 'mo' in d and mix else d['p']; o=mesh(k_+tag,v+off,[(tuple(x),tuple(x)) for x in d['i']],d['t'],MM[{'gown_sl':'gown','gown_sr':'gown','bib':'apron','tail0':'scarf','tail1':'scarf'}.get(k_,k_)])
    show({'blink':1.},np.zeros(3),'a'); show({'scream':1.,'wide':1.},np.array([3.,0,0]),'b'); cam_light(600); hz_=P[:,2].max(); S=bpy.context.scene; S.render.resolution_x=520; S.render.resolution_y=760
    look(lo,(1.6,-2.6,hz_+.2),(0,0,hz_-.6)); l.energy=120; l.size=.3; look(co,(.9,-3.6,.25),(0,0,.12)); cam.lens=48; render('/tmp/q1.png',14)
    look(lo,(.35,-1.0,hz_-.55),(0,0,hz_-.2)); l.energy=16; l.size=.06; look(co,(.10,-.80,hz_-.20),(0,0,hz_-.21)); cam.lens=52; render('/tmp/q2.png',18)
    look(lo,(3.25,-.9,hz_-.40),(3,0,hz_-.2)); l.energy=14; look(co,(3.0,-.66,hz_-.24),(3,0,hz_-.24)); render('/tmp/q3.png',18)
