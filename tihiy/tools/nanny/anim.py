import sys,pickle; sys.path.insert(0,'/home/claude/th/nanny')
from rigkit import *
import cv2
C='/home/claude/th/dl/cmu/data/'
def bvh(p):
    T=open(p).read().split(); i=0; J=[];st=[];fr=0
    while T[i]!='MOTION':
        t=T[i]
        if t in('ROOT','JOINT'): J.append(dict(n=T[i+1],p=st[-1] if st else -1,off=None,ch=[],end=None)); i+=2; continue
        if t=='End': i+=2; J.append(dict(n=J[st[-1]]['n']+'_end',p=st[-1],off=None,ch=[],end=1)); continue
        if t=='{': st.append(len(J)-1); i+=1; continue
        if t=='}': st.pop(); i+=1; continue
        if t=='OFFSET': J[-1]['off']=np.array([float(x) for x in T[i+1:i+4]]); i+=4; continue
        if t=='CHANNELS': n=int(T[i+1]); J[-1]['ch']=T[i+2:i+2+n]; i+=2+n; continue
        i+=1
    n=int(T[i+2]); dt=float(T[i+5]); D=np.array(T[i+6:],float).reshape(n,-1); return J,D,dt
def rm(ax,d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); o=np.zeros((len(a),3,3)); k='XYZ'.index(ax); i,j=[(1,2),(2,0),(0,1)][k]; o[:,k,k]=1; o[:,i,i]=c; o[:,j,j]=c; o[:,i,j]=-s; o[:,j,i]=s; return o
Q=np.array([[1,0,0],[0,0,-1],[0,1,0.]])     # y-up/+z facing -> z-up/-y facing
def world(J,D):
    k=0; WR=[];WP=[]
    for j in J:
        R=np.tile(np.eye(3),(len(D),1,1)); t=np.tile(j['off'],(len(D),1))
        for c in j['ch']:
            v=D[:,k]; k+=1
            if c.endswith('position'): t=t.copy(); t[:,'XYZ'.index(c[0])]=v if j['p']<0 else v+0
            else: R=R@rm(c[0],v)
        if j['p']<0: WR.append(R); WP.append(t)
        else: P=WR[j['p']]; WR.append(P@R); WP.append(WP[j['p']]+np.einsum('nij,nj->ni',P,t))
    return np.array(WR),np.array(WP)
MAP=dict(pelvis='Hips',spine_01='LowerBack',spine_02='Spine',spine_03='Spine1',neck_01='Neck1',head='Head',clavicle_l='LeftShoulder',upperarm_l='LeftArm',lowerarm_l='LeftForeArm',hand_l='LeftHand',thigh_l='LeftUpLeg',calf_l='LeftLeg',foot_l='LeftFoot',ball_l='LeftToeBase',clavicle_r='RightShoulder',upperarm_r='RightArm',lowerarm_r='RightForeArm',hand_r='RightHand',thigh_r='RightUpLeg',calf_r='RightLeg',foot_r='RightFoot',ball_r='RightToeBase')
CH=dict(pelvis='LowerBack',spine_01='Spine',spine_02='Spine1',spine_03='Neck',neck_01='Head',head='Head_end',clavicle_l='LeftArm',upperarm_l='LeftForeArm',lowerarm_l='LeftHand',hand_l='LeftHandIndex1',thigh_l='LeftLeg',calf_l='LeftFoot',foot_l='LeftToeBase',ball_l='LeftToeBase_end')
CH.update({k[:-1]+'r':v.replace('Left','Right') for k,v in list(CH.items()) if k.endswith('_l')})
TC=dict(pelvis='spine_01',spine_01='spine_02',spine_02='spine_03',spine_03='neck_01',neck_01='head',clavicle_l='upperarm_l',upperarm_l='lowerarm_l',lowerarm_l='hand_l',hand_l='middle_01_l',thigh_l='calf_l',calf_l='foot_l',foot_l='ball_l'); TC.update({k[:-1]+'r':v[:-1]+'r' for k,v in list(TC.items()) if k.endswith('_l')})
class Clip: pass
def retarget(B,path,step=4,a=None,b=None):
    J,D,dt=bvh(path); D=D[(a or 0):(b or len(D))]; D=D[::step]; nm=[j['n'] for j in J]; WR,WP=world(J,D); Z,ZP=world(J,np.zeros((1,D.shape[1]))); n=len(D); A={}
    leg=np.linalg.norm(ZP[nm.index('LeftUpLeg'),0]-ZP[nm.index('LeftLeg'),0])+np.linalg.norm(ZP[nm.index('LeftLeg'),0]-ZP[nm.index('LeftFoot'),0]); tleg=np.linalg.norm(B.head['thigh_l']-B.head['calf_l'])+np.linalg.norm(B.head['calf_l']-B.head['foot_l']); sc=tleg/leg
    for t,s in MAP.items():
        if s not in nm: continue
        R=np.einsum('ij,njk,lk->nil',Q,WR[nm.index(s)],Q)
        if t in TC and CH.get(t) in nm: sd=Q@(ZP[nm.index(CH[t]),0]-ZP[nm.index(s),0]); td=B.head[TC[t]]-B.head[t]; al=align(td,sd) if np.linalg.norm(sd)>1e-6 and t not in('pelvis','spine_01','spine_02','spine_03','neck_01','clavicle_l','clavicle_r','foot_l','foot_r') else np.eye(3)
        else: al=np.eye(3)
        A[t]=R@al
    L={}
    for t in B.names:
        if t in A: p=B.par[t]; 
        else: continue
        while p and p not in A: p=B.par[p]
        L[t]=np.einsum('nji,njk->nik',A[p],A[t]) if p else A[t]
    root=(WP[0]@Q.T)*sc; root=root-np.array([0,0,0]); h0=(ZP[0,0]@Q.T)*sc; rest=B.head['pelvis']; r=root.copy(); r[:,2]=root[:,2]-0; c=Clip(); c.L=L; c.root=np.column_stack([root[:,0]-root[0,0],root[:,1]-root[0,1],root[:,2]-(rest[2]-B.floor)]); c.n=n; c.fps=1/(dt*step); return c
def posevec(c,B,i): return np.concatenate([c.L[t][i][:,:2].ravel()*w for t,w in(('thigh_l',1.),('thigh_r',1.),('calf_l',1.),('calf_r',1.),('spine_01',.6),('upperarm_l',.5),('upperarm_r',.5),('lowerarm_l',.4),('lowerarm_r',.4),('head',.4),('foot_l',.5),('foot_r',.5)) if t in c.L])
def loop(c,B,lo,hi,a=0,b=None):
    b=b or c.n; V=np.array([posevec(c,B,i) for i in range(c.n)]); best=(9e9,0,0); D=np.diff(V,axis=0)
    for i in range(a,b-int(lo*c.fps)):
        for j in range(i+int(lo*c.fps),min(b-1,i+int(hi*c.fps))):
            d=np.linalg.norm(V[i]-V[j])+.8*np.linalg.norm(D[min(i,len(D)-1)]-D[min(j,len(D)-1)])*4
            if d<best[0]: best=(d,i,j)
    return best
def m2q(m):
    q=np.zeros((len(m),4)); 
    for k,M in enumerate(m):
        t=np.trace(M)
        if t>0: s=math.sqrt(t+1)*2; q[k]=[.25*s,(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s]
        else:
            i=int(np.argmax(np.diag(M))); j,l=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-9,M[i,i]-M[j,j]-M[l,l]+1))*2; v=[0,0,0]; v[i]=.25*s; v[j]=(M[j,i]+M[i,j])/s; v[l]=(M[l,i]+M[i,l])/s; q[k]=[(M[l,j]-M[j,l])/s,*v]
    for k in range(1,len(q)):
        if np.dot(q[k],q[k-1])<0: q[k]*=-1
    return q
def cut(c,i,j,blend=8,loopit=True):
    o=Clip(); o.fps=c.fps; o.n=j-i; o.L={}; o.q={}
    for t,M in c.L.items():
        q=m2q(M); s=q[i:j].copy()
        if loopit:
            for k in range(blend):     # ease the tail into the frame before the start
                w=(k+1)/(blend+1); a=s[len(s)-blend+k]; b=q[max(0,i-blend+k)] if i-blend+k>=0 else q[i]; b=b if np.dot(a,b)>0 else -b; s[len(s)-blend+k]=(a*(1-w)+b*w)/np.linalg.norm(a*(1-w)+b*w)
        o.q[t]=s
    r=c.root[i:j].copy(); v=(c.root[j]-c.root[i])[:2]/(j-i); d=np.arange(j-i)[:,None]*v; o.speed=float(np.linalg.norm(v)*c.fps); o.dir=v/np.linalg.norm(v) if np.linalg.norm(v)>1e-5 else np.array([0,-1.]); r[:,:2]=r[:,:2]-r[0,:2]-d
    if loopit:
        for k in range(blend): w=(k+1)/(blend+1); r[len(r)-blend+k]=r[len(r)-blend+k]*(1-w)+r[0]*w
        r[:,:2]-=r[:,:2].mean(0)
    o.root=r; return o
def fkq(B,o,k):
    rot={t:q2m(q[k]) for t,q in o.q.items()}; return rot,o.root[k]
def draw(B,o,ks,w=150,h=230):
    im=np.full((h,w*len(ks),3),24,np.uint8)
    for a,k in enumerate(ks):
        rot,root=fkq(B,o,k); M=B.fk(rot,(0,0,0)); 
        def tp(b,p): i=B.names.index(b); return M[i,:,:3]@p+M[i,:,3]+root
        for b in B.names:
            if b in('jaw','eye_l','eye_r'): continue
            e=B.head[TC[b]] if b in TC else B.tail[b]; p0,p1=tp(b,B.head[b]),tp(b,e)
            f=lambda p:(int(w*a+w/2+(p[1]*.92-p[0]*.40)*88),int(h-14-(p[2]-B.floor)*88)); cv2.line(im,f(p0),f(p1),(120,200,255) if b.endswith('_l') else (255,190,120) if b.endswith('_r') else (230,230,230),2,cv2.LINE_AA)
    return im
if __name__=='__main__':
    N=pickle.load(open('/home/claude/th/nanny/nanny.pkl','rb')); 
    class BB: pass
    B=BB(); B.names=N['names']; B.par=N['par']; B.head=N['head']; B.tail=N['tail']; B.floor=N['floor']; B.fk=lambda rot,root=(0,0,0): Body.fk(B,rot,root)
    L=[('zombie','104/104_41',.9,2.4,1.5),('zombie8','104/104_42',.9,2.4,1.5),('zomb120','120/120_22',.9,2.6,1.),('old','137/137_33',.9,1.9,1.),('run','009/09_01',.5,1.0,.0),('crawl','133/133_01',.7,2.2,.5),('crawl2','111/111_03',.9,2.6,1.),('idle','140/140_06',2.5,5.,1.),('oldwait','137/137_32',3.,6.,1.),('drag','091/91_25',.9,2.2,1.)]
    rows=[]
    for n,f,lo,hi,sk in L:
        c=retarget(B,C+f+'.bvh'); a=int(sk*c.fps); b=min(c.n,a+int(14*c.fps)); d,i,j=loop(c,B,lo,hi,a,b); o=cut(c,i,j); im=draw(B,o,[int(x) for x in np.linspace(0,o.n-1,10)]); cv2.putText(im,f'{n} {f} len {o.n/o.fps:.2f}s speed {o.speed:.2f} err {d:.2f} fr {i}-{j}',(6,16),0,.45,(255,255,255),1); rows.append(im); print(n,c.n,round(d,2),i,j,'speed',round(o.speed,2),'dir',o.dir.round(2),flush=True)
    cv2.imwrite('/tmp/an.png',np.vstack(rows))
