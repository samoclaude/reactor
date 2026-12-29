# character packs for the game
import sys; sys.path.insert(0,'/home/claude/th/nanny'); sys.path.insert(0,'/home/claude/th/world')
from pack import *; import pickle,shutil,cv2
OUT='/home/claude/th/game/public/data/'; os.makedirs(OUT,exist_ok=True); P=Pack(); A=pickle.load(open('anims.pkl','rb'))
def zq(q): return np.stack([q[...,1],q[...,3],-q[...,2],q[...,0]],-1)     # wxyz z-up -> xyzw y-up
def body(nm,D):
    M=dict(names=D['names'],par=[D['par'][b] for b in D['names']],head=[y3(np.array(D['head'][b])).round(5).tolist() for b in D['names']],floor=float(D['floor']),parts={},mo=D['mo'],el=y3(np.array(D['el'])).round(5).tolist())
    for k,d in D['parts'].items():
        n=f'{nm}.{k}'; w=np.asarray(d['w'],np.float32); o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True)+1e-9; wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1)
        P.add(n+'.p',y3(d['p']).astype(np.float32)); P.add(n+'.n',oct8(y3(d['n']))); P.add(n+'.t',np.asarray(d['t']).astype(np.float32)); P.add(n+'.j',o.astype(np.uint8)); P.add(n+'.w',wi.astype(np.uint8)); i=np.asarray(d['i']); P.add(n+'.i',i.astype(np.uint16 if len(d['p'])<65536 else np.uint32)); has=0
        md=d.get('mo')
        if md is not None and any(md[q] is not None and np.abs(md[q]).max()>1e-6 for q in D['mo']):
            mo=np.array([np.asarray(md[q],np.float32).reshape(-1,3) if md[q] is not None else np.zeros((len(d['p']),3),np.float32) for q in D['mo']])
            if mo.shape[1]!=len(d['p']): raise SystemExit((k,mo.shape))
            b=np.asarray(d['p'],np.float64); I=i.reshape(-1,3)
            def nr(v):
                fn=np.cross(v[I[:,1]]-v[I[:,0]],v[I[:,2]]-v[I[:,0]]); o=np.zeros_like(v); [np.add.at(o,I[:,q],fn) for q in range(3)]; 
                _,inv=np.unique(np.round(b*1e5).astype(np.int64),axis=0,return_inverse=True); inv=inv.reshape(-1); s=np.zeros((inv.max()+1,3)); np.add.at(s,inv,o); o=s[inv]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
            n0=nr(b); mx=float(np.abs(mo).max())+1e-9; q=np.concatenate([np.round(y3(m)/mx*32767) for m in mo],1).astype(np.int16); P.add(n+'.m',q); P.add(n+'.g',np.concatenate([np.clip(np.round(y3(nr(b+m)-n0)*63),-127,127) for m in mo],1).astype(np.int8)); has=mx
        M['parts'][k]=dict(v=len(d['p']),m=has)
    P.meta.setdefault('ch',{})[nm]=M; print(nm,{k:v['v'] for k,v in M['parts'].items()})
for nm,f in(('nanny','nanny.pkl'),('man','man.pkl'),('pat','pat.pkl')): body(nm,pickle.load(open(f,'rb')))
cl={}
for k,c in A['cl'].items():
    b=sorted(c['q']); Q=np.stack([c['q'][t] for t in b],1); Q=Q/np.linalg.norm(Q,axis=-1,keepdims=True); n=Q.shape[0]; P.add('q.'+k,np.round(zq(Q)*32767).astype(np.int16).reshape(n,-1)); P.add('r.'+k,y3(c['root']).astype(np.float32)); cl[k]=dict(b=b,n=n,fps=float(c['fps']),sp=float(c['speed']),loop=bool(c['loop']))
P.meta['cl']=cl
from anim import m2q
P.meta['hand']={k:{b:zq(m2q(np.array([m])))[0].round(4).tolist() for b,m in v.items()} for k,v in A['hand'].items()}
P.save(OUT+'chars.bin')
