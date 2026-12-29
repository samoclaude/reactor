from an2 import *
from scipy.optimize import minimize
sys.path.insert(0,'/home/claude/th/world')
nm=B.names
def yaw(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def pts(o,k,L=('foot_l','foot_r','ball_l','ball_r')):
    rot,root=fkq(B,o,k); M=B.fk(rot); out=[]
    for b in L:
        i=nm.index(b); e=B.tail[b] if b.startswith('ball') else B.head[b]
        for p in ([e,B.head[b]] if b.startswith('ball') else [e]): q=M[i,:,:3]@p+M[i,:,3]+root; out.append(q)
    return np.array(out)
def mats(o,t): return np.array([q2m(q) for q in o.q[t]])
def turn(o,a):
    R=yaw(a); o.q['pelvis']=m2q(np.einsum('ij,njk->nik',R,mats(o,'pelvis'))); o.root[:,:2]=(o.root@R.T)[:,:2]; o.dir=(R[:2,:2]@o.dir)
def face_neg_y(o,by='dir'):
    if by=='dir': a=math.atan2(o.dir[1],o.dir[0])
    else:
        P=mats(o,'pelvis').mean(0); f=P@np.array([0,-1,0.]); a=math.atan2(f[1],f[0])
    turn(o,-math.pi/2-a)
SOLE=min(0,0); rest_min=min(B.tail['ball_l'][2],B.head['ball_l'][2])-B.floor     # joint height above the sole at rest
def ground(o,L=('foot_l','foot_r','ball_l','ball_r'),mode='frame',off=None,win=7):
    z=np.array([pts(o,k,L)[:,2].min() for k in range(o.n)])-B.floor; off=rest_min if off is None else off
    if mode=='min': o.root[:,2]-=z.min()-off
    else:
        d=z-off; kr=np.ones(win)/win; dd=np.convolve(np.concatenate([d[-win:],d,d[:win]]),kr,'same')[win:-win] if mode=='loop' else np.convolve(np.pad(d,win,'edge'),kr,'same')[win:-win]; o.root[:,2]-=dd
    return o
def getloop(path,a,b,**k):
    c=retarget(B,C+path+'.bvh'); return cut(c,a,b,**k)
def segloop(path,lo,hi,a,b,hipmax=None):
    c=retarget(B,C+path+'.bvh'); d,i,j=loop(c,B,lo,hi,a,b); o=cut(c,i,j); print(path,'loop',i,j,round(d,2),'speed',round(o.speed,2)); return o
CL={}
def put(n,o,loop=True): CL[n]=o; o.loop=loop
o=getloop('137/137_33',119,166); face_neg_y(o); put('walk',ground(o,mode='loop'))
o=getloop('120/120_22',169,211); face_neg_y(o); put('stag',ground(o,mode='loop'))
o=getloop('104/104_41',90,143); face_neg_y(o); put('zom',ground(o,mode='loop'))
o=getloop('104/104_42',264,309); face_neg_y(o); put('zom8',ground(o,mode='loop'))
o=getloop('009/09_01',4,26); face_neg_y(o); ground(o,mode='min'); z=CL['zom8']
for s in 'lr':
    for b in ('upperarm_','lowerarm_','hand_','clavicle_'):
        q=z.q[b+s]; m=q.mean(0); m/=np.linalg.norm(m); own=o.q[b+s]; w=.72 if b!='clavicle_' else .5
        mm=np.array([m if np.dot(m,x)>0 else -m for x in own]); r=own*(1-w)+mm*w; o.q[b+s]=r/np.linalg.norm(r,axis=1,keepdims=True)
put('run',o)
o=getloop('140/140_06',152,227); face_neg_y(o,'pel'); put('idle',ground(o,mode='loop'))
o=getloop('137/137_32',260,364); face_neg_y(o,'pel'); put('old',ground(o,mode='loop'))
KN=('foot_l','foot_r','ball_l','ball_r','calf_l','calf_r','hand_l','hand_r')
o=segloop('133/133_01',.9,2.6,125,235); face_neg_y(o); put('crawl',ground(o,KN,mode='loop',off=.055,win=5))
def jz(o,k,b,e=None):
    rot,root=fkq(B,o,k); M=B.fk(rot); i=nm.index(b); p=B.head[b] if e is None else B.tail[b]; return M[i,:,:3]@p+M[i,:,3]+root
for it in range(3):
    H_=np.mean([min((jz(o,k,'middle_02_'+s) for s in 'lr'),key=lambda q:q[2]) for k in range(0,o.n,3)],0); K_=np.mean([min((jz(o,k,'calf_'+s) for s in 'lr'),key=lambda q:q[2]) for k in range(0,o.n,3)],0); a=math.atan2((K_[2]-.02)-H_[2],abs(H_[1]-K_[1])); R=axang([1,0,0],a if H_[1]<K_[1] else -a); R=R.T
    o.q['pelvis']=m2q(np.einsum('ij,njk->nik',R,mats(o,'pelvis'))); print('crawl pitch',round(math.degrees(a),1))
ground(o,KN,mode='loop',off=.055,win=5)
o=segloop('111/111_03',1.2,3.5,110,260); face_neg_y(o,'pel'); put('crawl2',ground(o,KN,mode='loop',off=.055,win=5))
print('--'); ALL=KN+('head','pelvis','spine_03')
c=retarget(B,C+'140/140_08.bvh'); o=cut(c,14,150,loopit=False); face_neg_y(o,'pel') if False else None
P=mats(o,'pelvis')[0]; h=P@np.array([0,0,1.]); turn(o,math.pi/2-math.atan2(h[1],h[0]))      # lying on the back, head towards +y
o.root[:,:2]-=o.root[0,:2]; put('situp',ground(o,ALL,mode='x',off=.09,win=9),False)
c=retarget(B,C+'140/140_01.bvh'); o=cut(c,14,150,loopit=False); P=mats(o,'pelvis')[0]; h=P@np.array([0,0,1.]); turn(o,-math.pi/2-math.atan2(h[1],h[0])); o.root[:,:2]-=o.root[0,:2]; put('getup',ground(o,ALL,mode='x',off=.09,win=9),False)
# ---- hands
def curlaxis(s):
    i,p=B.head['index_01_'+s],B.head['pinky_01_'+s]; kn=(i-p)/np.linalg.norm(i-p); f=B.head['middle_02_'+s]-B.head['middle_01_'+s]; f/=np.linalg.norm(f); n=np.cross(f,kn); n=n if n[2]<0 else -n
    return {fn:(lambda d:(lambda ax: ax if np.dot(np.cross(ax,d),n)>0 else -ax)(kn))((B.head[fn+'_02_'+s]-B.head[fn+'_01_'+s])/np.linalg.norm(B.head[fn+'_02_'+s]-B.head[fn+'_01_'+s])) for fn in('index','middle','ring','pinky')},n,kn,f
def curl(rot,s,a,thumb=.3,spread=0.):
    ax,n,kn,f=curlaxis(s)
    for fn,v in zip(('index','middle','ring','pinky'),a if hasattr(a,'__len__') else [a]*4):
        v=v if hasattr(v,'__len__') else (v*.7,v,v*.7)
        for k in range(3): rot[f'{fn}_0{k+1}_{s}']=axang(ax[fn],v[k])
        if spread: rot[f'{fn}_01_{s}']=axang(n,spread*{'index':1,'middle':.3,'ring':-.4,'pinky':-1}[fn]*(1 if np.dot(np.cross(n,f),kn)>0 else -1))@rot[f'{fn}_01_{s}']
    ta=np.cross(B.head['thumb_02_'+s]-B.head['thumb_01_'+s],f); ta/=np.linalg.norm(ta)
    for k in(2,3): rot[f'thumb_0{k}_{s}']=axang(ta,thumb*.6)
    return rot
HAND={'relax':{},'claw':{},'open':{},'point':{}}
for s in 'lr':
    curl(HAND['relax'],s,[.25,.38,.5,.6],.3); curl(HAND['claw'],s,[(.05,.75,.65)]*4,.7,.18); curl(HAND['open'],s,[(-.12,.25,.35)]*4,.1,.22); curl(HAND['point'],s,[.02,1.5,1.55,1.6],.9)
# ---- IK poses
bn=nm.index
def frame(o,k): return {t:q2m(q[k]) for t,q in o.q.items()},o.root[k].copy()
def wp(M,b,p,root): i=bn(b); return M[i,:,:3]@p+M[i,:,3]+root
def solve(rot,root,side,tip_target,fdir,hand,tipb='middle_03_',pole=None,w_dir=.05,palm=None,seed=0,its=3):
    U,Lw,Hn='upperarm_'+side,'lowerarm_'+side,'hand_'+side; best=None; tb=tipb+side; _,n,_,f=curlaxis(side)
    def make(x):
        r=dict(rot); r.update(HAND[hand] if False else {k:v for k,v in HAND[hand].items() if k.endswith(side)})
        for b,v in((U,x[:3]),(Lw,x[3:6]),(Hn,x[6:9])):
            a=np.linalg.norm(v); r[b]=axang(v,a) if a>1e-6 else np.eye(3)
        return r
    def cost(x):
        M=B.fk(make(x)); t=wp(M,tb,B.tail[tb],root); h=wp(M,Hn,B.head[Hn],root); d=M[bn('index_01_'+side),:,:3]@f; e=((t-tip_target)**2).sum()*60+w_dir*20*(1-d@fdir)
        if palm is not None: e+=.6*(1-(M[bn(Hn),:,:3]@n)@palm)
        el=wp(M,Lw,B.head[Lw],root)
        if pole is not None: e+=.8*((el-pole)**2).sum()
        # hinge: elbow bends only
        return e+.035*(x[6:9]**2).sum()+.012*(x[:3]**2).sum()+.012*(x[3:6]**2).sum()
    rng=np.random.default_rng(seed)
    for k in range(its):
        x0=rng.normal(0,.5,9) if k else np.zeros(9); r=minimize(cost,x0,method='L-BFGS-B',options=dict(maxiter=250)); 
        if best is None or r.fun<best.fun: best=r
    print('ik',side,hand,round(best.fun,3)); return make(best.x)
class P1: pass
def pose(n,rot,root):
    o=P1(); o.q={t:m2q(np.array([r])) for t,r in rot.items()}; o.root=np.array([root]); o.n=1; o.fps=1; o.speed=0; CL[n]=o; o.loop=True
idr,idroot=frame(CL['idle'],10); el=N['el']
def headM(rot,root): M=B.fk(rot); return lambda p: wp(M,'head',np.array(p),root)
# finger to the lips
r=dict(idr); r['neck_01']=axang([1,0,0],.10)@r.get('neck_01',np.eye(3)); r['head']=axang([0,1,0],.10)@r['head']; H=headM(r,idroot); mouth=H([0,el[1]-.055,el[2]-.062]); up=(H([0,0,el[2]])-H([0,0,el[2]-.1])); up/=np.linalg.norm(up)
r2=solve(r,idroot,'r',mouth+up*.035+np.array([0,-.004,0]),up,'point','index_03_',pole=mouth+np.array([-.24,-.10,-.34]),palm=np.array([0.55,.8,0.])/np.linalg.norm([.55,.8,0]),w_dir=.09,its=5); r2.update({k:v for k,v in HAND['relax'].items() if k.endswith('_l')}); pose('shh',r2,idroot)
# reach for the camera
r=dict(idr); r['spine_01']=axang([1,0,0],.22); r['spine_02']=axang([1,0,0],.18); r['spine_03']=axang([1,0,0],.12); r['neck_01']=axang([1,0,0],-.10); r['head']=axang([1,0,0],-.30); H=headM(r,idroot); fc=H([0,el[1]-.03,el[2]])
for s,sx in(('l',1),('r',-1)): r=solve(r,idroot,s,fc+np.array([sx*.21,-.40,-.10]),np.array([-sx*.30,-.85,.42]),'claw',pole=fc+np.array([sx*.42,-.02,-.34]),palm=np.array([-sx*.75,-.35,-.5]))
pose('reach',r,idroot)
# bending down over a bed
r=dict(idr); r['pelvis']=axang([1,0,0],.35)@idr['pelvis']; r['spine_01']=axang([1,0,0],.33); r['spine_02']=axang([1,0,0],.33); r['spine_03']=axang([1,0,0],.22); r['neck_01']=axang([1,0,0],.05); r['head']=axang([1,0,0],-.18)
for s in 'lr': r['thigh_'+s]=axang([1,0,0],-.35)@idr['thigh_'+s]
H=headM(r,idroot); fc=H([0,el[1]-.03,el[2]])
for s,sx in(('l',1),('r',-1)): r=solve(r,idroot,s,fc+np.array([sx*.25,-.18,-.52]),np.array([-sx*.15,-.55,-.8]),'open',pole=fc+np.array([sx*.44,.12,-.18]),palm=np.array([0,-.1,-1.]))
pose('lean',r,idroot)
# standing still, head hanging
r={b:np.eye(3) for b in idr}
for s,sx in(('l',1),('r',-1)): r['upperarm_'+s]=axang([0,1,0],sx*math.radians(33))@axang([1,0,0],.10); r['lowerarm_'+s]=axang([1,0,0],-.16)@axang([0,1,0],sx*.10); r['thigh_'+s]=axang([0,1,0],sx*.035); r['calf_'+s]=axang([1,0,0],.05); r['clavicle_'+s]=axang([0,1,0],sx*.10)@axang([0,0,1],-sx*.10)
r['spine_01']=axang([1,0,0],.05); r['spine_02']=axang([1,0,0],.10); r['spine_03']=axang([1,0,0],.12); r['neck_01']=axang([1,0,0],.22); r['head']=axang([1,0,0],.22); r.update(HAND['relax']); pose('stand',r,np.array([0,0,-.004]))
r=dict(r); r['neck_01']=axang([1,0,0],.05); r['head']=axang([0,1,0],.42)@axang([1,0,0],-.08); pose('tilt',r,np.array([0,0,-.004]))
r={b:np.eye(3) for b in idr}; r.update(supine_pose(0)); L_=axang([1,0,0],-math.pi/2); r['pelvis']=L_; r.update(HAND['relax']); pc=B.head['pelvis']; pose('supine',r,np.array([0,0,B.floor+.12-pc[2]]))
# the left palm held up in front of the eyes
r={b:np.eye(3) for b in idr}; r['spine_03']=axang([1,0,0],.08); r['neck_01']=axang([1,0,0],.10); r['head']=axang([1,0,0],.10)
for s,sx in(('r',-1),): r['upperarm_'+s]=axang([0,1,0],sx*math.radians(33)); r['lowerarm_'+s]=axang([1,0,0],-.16)
H=headM(r,np.zeros(3)); ey=H([0,el[1]-.03,el[2]]); r=solve(r,np.zeros(3),'l',ey+np.array([.03,-.40,.055]),np.array([-.18,-.12,.97]),'relax',pole=ey+np.array([.30,-.10,-.42]),palm=np.array([.25,.93,.25]),w_dir=.09,its=5); pose('showl',r,np.zeros(3))
# sitting on a chair, hands on the knees / behind the back
r={b:np.eye(3) for b in idr}; 
for s,sx in(('l',1),('r',-1)): r['thigh_'+s]=axang([0,0,1],sx*.13)@axang([1,0,0],-1.50); r['calf_'+s]=axang([1,0,0],1.48); r['foot_'+s]=axang([1,0,0],.03)
r['spine_01']=axang([1,0,0],.16); r['spine_02']=axang([1,0,0],.13); r['spine_03']=axang([1,0,0],.10); r['neck_01']=axang([1,0,0],.18); r['head']=axang([1,0,0],.16); root=np.array([0,0,0.]); hip=B.head['thigh_l'][2]-B.floor; root[2]=-(hip-.50)
M=B.fk(r); kn={s:wp(M,'calf_'+s,B.head['calf_'+s],root) for s in 'lr'}
for s,sx in(('l',1),('r',-1)): r=solve(r,root,s,kn[s]+np.array([0,-.03,.075]),np.array([-sx*.1,-.92,-.3]),'relax',pole=np.array([sx*.33,.02,.66+B.floor]),palm=np.array([0,0,-1.]))
pose('sit',r,root)
# crouched in a corner, knees up, arms round the knees
r={b:np.eye(3) for b in idr}
for s,sx in(('l',1),('r',-1)): r['thigh_'+s]=axang([0,0,1],-sx*.03)@axang([1,0,0],-2.15); r['calf_'+s]=axang([1,0,0],2.25)
r['spine_01']=axang([1,0,0],.36); r['spine_02']=axang([1,0,0],.32); r['spine_03']=axang([1,0,0],.25); r['neck_01']=axang([1,0,0],.35); r['head']=axang([1,0,0],.30); root=np.array([0,0,0.]); root[2]=-(hip-.12); M=B.fk(r); kn={s:wp(M,'calf_'+s,B.head['calf_'+s],root) for s in 'lr'}
for s,sx in(('l',1),('r',-1)): r=solve(r,root,s,kn[s]+np.array([-sx*.16,-.10,-.10]),np.array([-sx*.95,-.2,-.1]),'relax',pole=np.array([sx*.36,-.18,.42+B.floor]))
pose('hug',r,root)
for k,o in CL.items():
    L=[pts(o,i)[:,2].min()-B.floor for i in range(0,o.n,max(1,o.n//8))]; print(k,o.n,round(o.fps,1),'speed',round(getattr(o,'speed',0),2),'zmin',np.round([min(L),max(L)],3))
rows=[]
for k in CL: o=CL[k]; im=draw(B,o,[int(x) for x in np.linspace(0,o.n-1,10 if o.n>1 else 1)],w=130,h=215); im=np.pad(im,((0,0),(0,1300-im.shape[1]),(0,0))) if im.shape[1]<1300 else im; cv2.putText(im,k,(6,16),0,.5,(255,255,255),1); rows.append(im)
one=[r[:,:130] for r,k in zip(rows,CL) if CL[k].n==1]; rows=[r for r,k in zip(rows,CL) if CL[k].n>1]; rows.append(np.pad(np.hstack(one),((0,0),(0,1300-130*len(one)),(0,0)))); cv2.imwrite('/tmp/an3.png',np.vstack(rows))
pickle.dump(dict(cl={k:dict(q=o.q,root=o.root,fps=o.fps,speed=getattr(o,'speed',0),loop=o.loop) for k,o in CL.items()},hand=HAND),open('anims.pkl','wb'))
