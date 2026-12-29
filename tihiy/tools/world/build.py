import sys; sys.path.insert(0,'/home/claude/th/world')
from props import *
from layout import *
import json,os,pickle,glob
SUB=.42
PR={i:G() for i in R}       # room -> static props (vertex lit)
AR={i:[] for i in R}        # room -> list of lightmapped quads dict(o,u,v,n,mat,uv0(4),chart)
CH=[]                       # charts: dict(room,w,h)
SOL={0:[],1:[],2:[]}        # solids: (cx,cy,hx,hy,rot,z0,z1,tag)
PREF={}; INST=[]            # dynamic prefabs / instances
HIDE=[]; SPOT={}            # hide places, named points
def fz(r): return FL[R[r]['f']]['z']
def wh(r): return 3.7 if r in('stA1','stB1','bsA') else R[r]['h']
def chart(room,w,h,k=1.): CH.append(dict(room=room,w=w,h=h,k=k)); return len(CH)-1
def aq(room,o,u,v,n,mat,uv,ch,lo): AR[room].append(dict(o=W(o,float),u=W(u,float),v=W(v,float),n=W(n,float),m=mat,uv=uv,ch=ch,lo=lo))   # lo = (a,b,da,db) metres inside chart
def wallv(z): return z/3.3 if z<=3.3 else 2-z/3.3
def holes(f,ax,c,a,b): return sorted([o for o in O if o['f']==f and o['ax']==ax and abs(o['c']-c)<1e-6 and a<o['u']<b],key=lambda o:o['u'])
def walls(r):
    q=R[r]; x0,y0,x1,y1=q['r']; z=fz(r); H=wh(r); t=T/2; f=q['f']; m=q['wall']; off=(abs(hash(r))%997)/997*4 if False else sum(map(ord,r))*.37%4
    sides=[('y',y0,x0,x1,(0,1,0)),('y',y1,x0,x1,(0,-1,0)),('x',x0,y0,y1,(1,0,0)),('x',x1,y0,y1,(-1,0,0))]
    for si,(ax,c,a,b,n) in enumerate(sides):
        A,B=a+t,b-t; ch=chart(r,B-A,H); hs=holes(f,ax,c,a,b); pos=c+t*(n[1] if ax=='y' else n[0])
        def P(u,zz): return (u,pos,z+zz) if ax=='y' else (pos,u,z+zz)
        flip=1 if (ax=='y' and n[1]<0) or (ax=='x' and n[0]>0) else -1
        def rect(u0,u1,z0,z1):
            if u1-u0<1e-4 or z1-z0<1e-4: return
            for za,zb in ([(z0,z1)] if z1<=3.3 else [(z0,3.3),(3.3,z1)] if z0<3.3 else [(z0,z1)]):
                va,vb=(za/3.3,zb/3.3) if zb<=3.3+1e-6 else (2-za/3.3,2-zb/3.3); s=flip
                aq(r,P(u0,za),W(P(u1,za))-W(P(u0,za)),W(P(u0,zb))-W(P(u0,za)),n,m,((s*u0/4+off+si*.23),va,(s*u1/4+off+si*.23),vb),ch,(u0-A,za,u1-u0,zb-za))
        cur=A; low=[]
        for o in hs:
            u0,u1=max(A,o['u']-o['w']/2),min(B,o['u']+o['w']/2); dz=o.get('dz',0); rect(cur,u0,0,H); rect(u0,u1,0,o['z0']+dz); rect(u0,u1,o['z1']+dz,H); cur=u1
            if o['z0']+dz<.05: low.append((u0,u1))
        rect(cur,B,0,H)
        # skirting
        if m not in('wtile','wbase'):
            cur=A
            for u0,u1 in low+[(B,B)]:
                g0=u0-.10 if u0<B else B
                if g0-cur>.08:
                    L=g0-cur; bb=box(L,.016,.095,'dwoodb',.004,.6,(.62,.55,.45)); cx=(g0+cur)/2
                    PR[r]+= bb.at(cx,pos+n[1]*.008,z) if ax=='y' else bb.at(pos+n[0]*.008,cx,z,np.pi/2)
                cur=u1+.10
def slab(r,rect,z,mat,up,ch=None,tl=None):
    x0,y0,x1,y1=rect; k=1/tile(mat); c=chart(r,x1-x0,y1-y0) if ch is None else ch; ox=sum(map(ord,r))*.61%3
    nx=max(1,int((x1-x0)/8)); 
    for i in range(nx):
        a=x0+(x1-x0)*i/nx; b=x0+(x1-x0)*(i+1)/nx
        aq(r,(a,y0,z),(b-a,0,0),(0,y1-y0,0),(0,0,1 if up else -1),mat,(a*k+ox,y0*k,b*k+ox,y1*k),c,(a-x0,0,b-a,y1-y0))
def shell(r):
    q=R[r]; x0,y0,x1,y1=q['r']; t=T/2; I=(x0+t,y0+t,x1-t,y1-t); z=fz(r); walls(r)
    st=r[:2]=='st' or r=='bsA'
    if st and r in('stA1','stA2','stB2'): slab(r,(I[0],6.6,I[2],I[3]),z,q['floor'],True)
    else: slab(r,I,z,q['floor'],True)
    if st and r in('stA1','stB1','bsA'): slab(r,(I[0],6.6,I[2],I[3]),z+q['h'],q['ceil'],False)
    else: slab(r,I,z+q['h'],q['ceil'],False)
def openings():
    for o in O:
        f=o['f']; z=FL[f]['z']+o.get('dz',0); ax=o['ax']; c=o['c']; u=o['u']; w=o['w']; h=o['z1']-o['z0']
        def put(g,room,y=0,zz=0,flip=False):
            rz=(0 if ax=='y' else np.pi/2)+(np.pi if flip else 0); d=W([0,y]) ; px,py=(u,c+y) if ax=='y' else (c-y,u); PR[room]+=g.at(px,py,z+zz,rz)
        rms=[i for i,q in R.items() if q['f']==f and ((ax=='y' and q['r'][0]<u<q['r'][2] and (abs(q['r'][1]-c)<.01 or abs(q['r'][3]-c)<.01)) or (ax=='x' and q['r'][1]<u<q['r'][3] and (abs(q['r'][0]-c)<.01 or abs(q['r'][2]-c)<.01)))]
        o['rooms']=rms; rm=rms[-1] if len(rms)>1 and rms[0][:3] in('cor','bc1') else rms[0]
        if o['kind']=='win':
            out=1 if (ax=='y' and c>5) or (ax=='x' and c<5) else -1      # outside direction in local y after rotation
            if ax=='y': fl=(c<5)           # local +y must point outside
            else: fl=(c>5)
            g=window_frame(w-.02,h-.02,T,o.get('broken',0),int(u*10)+f*100,'dwood',(1,1,1),o.get('boards',0)); t=T/2
            # reveals
            q=G()
            for x,nn in((-w/2,1),(w/2,-1)): q+=grid((x,-t,0),(0,.30,0),(0,0,h),1,4,'ceil',n=(nn,0,0))
            q+=grid((-w/2,-t,h),(w,0,0),(0,.30,0),4,1,'ceil',n=(0,0,-1)); q+=grid((-w/2,-t,0),(w,0,0),(0,.30,0),4,1,'ceil',n=(0,0,1)); g+=q
            put(g,rm,0,o['z0'],fl)
            if not o.get('small') and o['z0']<1.0 and FL[f]['z']>-1 and not o.get('dz'):
                n=int(min(10,max(5,w/.105))); put(radiator(n),rm,-(t+.11),0,fl); 
                s=G(); s+=tube([(n*.046+.10,0,.545),(n*.046+.22,0,.545),(n*.046+.22,.02,3.2)],.013,'mwhite',7,CREAM,round_=.05); s+=tube([(n*.046+.10,0,.055),(n*.046+.20,0,.055),(n*.046+.20,.02,.0)],.013,'mwhite',7,CREAM,round_=.04); put(s,rm,-(t+.11),0,fl)
                px,py=(u,c+(t+.12)*(1 if c<5 else -1)) if ax=='y' else (c+(t+.12)*(1 if c<5 else -1),u); SOL[f].append((px,py,(n*.046+.12) if ax=='y' else .09,.09 if ax=='y' else (n*.046+.12),0,0,.6,'rad'))
        elif o['kind'] in('door','dbl'):
            put(door_frame(w,o['z1'],T,o['mat'] if o['mat'] not in('mgreen',) else 'mgreen',(1,1,1),o['lh']+.012 if o['tr'] else None) if o['leaf']!='grid' else gridframe(w,o['z1']),rm)
        else:
            g=G(); t=T/2; z0=o['z0']; m=R[rms[0]]['wall']; z1=o['z1']
            for x,nn in((-w/2,1),(w/2,-1)):
                n=max(2,int(h/.4)); a=G(); a+=grid((x,-t,z0),(0,T,0),(0,0,h),1,n,m,n=(nn,0,0),uvs=(.1,z0/3.3,.1+T/4,z1/3.3)); g+=a
            g+=grid((-w/2,-t,z1),(w,0,0),(0,T,0),max(2,int(w/.4)),1,'ceil',n=(0,0,-1))
            if z0>.05: g+=box(w+.04,T+.16,.045,'wvar',.008,.4,None,(0,0,z0-.02))
            else: g+=grid((-w/2,-t,.001),(w,0,0),(0,T,0),max(2,int(w/.4)),1,R[rms[0]]['floor'],n=(0,0,1))
            if o.get('glass'):
                g+=door_frame(w,h,T,'dwood').at(0,0,z0); 
                for x in np.linspace(-w/2,w/2,3)[1:-1]: g+=box(.04,.05,h,'dwood',.004,.5,None,(x,0,z0))
                g+=grid((-w/2+.035,0,z0+.03),(w-.07,0,0),(0,0,h-.06),2,1,'glass',n=(0,-1,0),uvs=(0,0,w*.5,h*.5))
            put(g,rm)
def gridframe(w,h):
    g=G()
    for x in(-1,1): g+=box(.05,.06,h,'mgreen',.004,.5,None,(x*(w/2-.025),0,0))
    g+=box(w,.06,.05,'mgreen',.004,.5,None,(0,0,h-.05)); return g
def stairwell(name,levels):
    H=3.7/2; n=11; rise=H/n; run=.30
    for r,up,arr in levels:   # room, has flight up, has flight arriving from below landing (belongs to upper room)
        x0=R[r]['r'][0]; z=fz(r)
        if up:
            g=stairs(2.14,n,rise,run).at(x0+1.22,6.6,z,np.pi)          # left half, rising south
            g+=stairs(2.14,n,rise,run).at(x0+3.78,3.3,z+H)               # right half, rising north to next level
            g+=grid((x0+.12,.12,z+H),(4.76,0,0),(0,3.18,0),12,8,'fconc',n=(0,0,1)); g+=grid((x0+.12,.12,z+H-.18),(4.76,0,0),(0,3.18,0),12,8,'ceil',n=(0,0,-1)); g+=grid((x0+.12,3.3,z+H-.18),(4.76,0,0),(0,0,.18),12,1,'fconc',n=(0,1,0))
            g+=railing(3.3,H).at(x0+2.36,6.6,z,np.pi); g+=railing(3.3,H).at(x0+2.64,3.3,z+H); g+=tube([(x0+2.36,3.3,z+H+.93),(x0+2.36,3.2,z+H+.95),(x0+2.64,3.2,z+H+.95),(x0+2.64,3.3,z+H+.93)],.022,'wvar',8)
            PR[r]+=g
        if r in('stA2','stB2'):   # guard rail over the void
            PR[r]+=railing(2.3,0,8).xf(rotz(-np.pi/2),(x0+.14,6.6,z))
        if r in('stA1','stA2','stB2'): PR[r]+=grid((x0+.12,6.6,z-.42),(4.76,0,0),(0,0,.42),12,1,'ceil',n=(0,-1,0))
# ------------------------------------------------------------------ furnishing helpers
CL={}
for p in glob.glob('/home/claude/th/world/cloth/*.npz'):
    d=np.load(p); CL[os.path.basename(p)[:-4]]=d
def cloth(name,m='fab',c=(1,1,1)):
    if name.replace('.5','') not in CL: return G()
    half=name.endswith('.5'); name=name.replace('.5',''); d=CL[name]; g=G()
    if half:
        nx,ny=dict(cov=(40,62),han=(46,58),coa=(36,52),cur=(54,50),bed=(40,60),she=(44,60))[name[:3]]; ii=np.arange(0,nx+1,2); jj=np.arange(0,ny+1,2); idx=(ii[:,None]*(ny+1)+jj[None]).reshape(-1); a,b=len(ii),len(jj); I=[]
        for i in range(a-1):
            for j in range(b-1): q=i*b+j; I+=[[q,q+b,q+b+1],[q,q+b+1,q+1]]
        g.add(d['p'][idx],d['n'][idx],d['t'][idx]/tile(m),I,m,c); return g
    g.add(d['p'],d['n'],d['t']/tile(m),d['i'],m,c); return g
def put(r,g,x,y,rz=0,z=0,solid=True,zr=None,shrink=0,tag=''):
    f=R[r]['f']; PR[r]+=g.at(x,y,fz(r)+z,rz)
    if solid:
        a,b=g.bounds(); c=(a+b)/2; hx,hy=(b-a)[:2]/2; p=rotz(rz)@W([c[0],c[1],0]); SOL[f].append((x+p[0],y+p[1],max(.02,hx-shrink),max(.02,hy-shrink),rz,z+a[2] if zr is None else zr[0],z+b[2] if zr is None else zr[1],tag))
def spot(n,r,x,y,z=0,rz=0,**k): SPOT[n]=dict(f=R[r]['f'],r=r,x=round(x,3),y=round(y,3),z=round(z,3),rz=round(rz,4),**k)
def inst(p,id,r,x,y,z=0,rz=0,**k): INST.append(dict(p=p,id=id,f=R[r]['f'],r=r,x=round(x,3),y=round(y,3),z=round(z,3),rz=round(rz,4),**k))
def pref(n,g): PREF[n]=g
def hide(id,r,x,y,rz,kind): HIDE.append(dict(id=id,f=R[r]['f'],r=r,x=x,y=y,rz=rz,kind=kind))
def tapki(r,x,y,rz=0,c=None):
    c=c or [(.36,.20,.14),(.16,.17,.24),(.28,.26,.20)][rng.integers(0,3)]
    for s in(-1,1): put(r,shoe(c),x+math.cos(rz)*s*.065,y+math.sin(rz)*s*.065,rz+s*R_(.02,.10)*-1,solid=False)
def R_(a,b): return float(rng.uniform(a,b))
def papers(r,x,y,n=8,rad=.8,uv=None):
    for i in range(n):
        d=rng.random()**.6*rad; a=rng.random()*6.28; put(r,paper(curl=R_(.004,.03),seed=int(rng.integers(0,1<<30)),c=W([1,1,1])*R_(.55,1.05)),x+d*math.cos(a),y+d*math.sin(a),R_(0,6.28),.001+i*.0006,False)
def debris(r,x,y,rad=.6,n=34,big=.075,s=0): put(r,rubble(rad,n,int(x*37+y*91)+s,(.01,big)),x,y,0,0,False)
def ward_bed(r,x,y,rz,kind='mat',seed=0,c=(1,1,1)):
    put(r,bed_frame(c,kind in('mesh','roll')),x,y,rz,shrink=.02,tag='bed')
    if kind=='mesh': return
    if kind=='roll': g=lathe([(0,-.41),(.15,-.41),(.16,-.38),(.16,.38),(.15,.41),(0,.41)],'fabs',16).xf(roty(np.pi/2)); put(r,g,x-math.sin(rz)*-.0+math.sin(rz)*.62,y-math.cos(rz)*.62,rz,.60,False); return
    put(r,mattress(seed),x,y,rz,.40,False)
    if kind in('made','sheet','cov','body'): 
        n={'made':'bedmade','sheet':'sheetmess','cov':'cov%d'%(seed%3),'body':'cov%d'%(seed%3)}[kind]
        if n in CL: put(r,cloth(n+('.5' if r=='quiet' or kind!='cov' else ''),'fab' if seed%2 else 'fabg'),x,y,rz,.0,False)
    if kind in('mat','made','sheet'): p=pillow(seed,'fab'); put(r,p,x+math.sin(rz)*-(-.68)*1.0,y-math.cos(rz)*.68,rz+R_(-.12,.12),.50,False)
def leak(r,x,y): debris(r,x,y,.45,22,.05)
