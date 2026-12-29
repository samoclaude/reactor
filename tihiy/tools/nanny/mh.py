# MakeHuman (CC0) base mesh loader: targets, proxies (mhclo), joints, rig weights. numpy only.
import numpy as np, json, os, re
MH='/home/claude/th/dl/makehuman/makehuman/data/'
AS='/home/claude/th/dl/makehuman-py3-assets/base/'
TX='/home/claude/th/nanny/mh/base/'
MP='/home/claude/th/dl/mpfb2/src/mpfb/data/'
def load_obj(p):
    v=[];vt=[];f=[];fg=[];g='';groups=[]
    for l in open(p,encoding='utf8',errors='ignore'):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1] if len(l.split())>1 else ''
        elif l.startswith('f '):
            t=[q.split('/') for q in l.split()[1:]]
            f.append(([int(q[0])-1 for q in t],[int(q[1])-1 if len(q)>1 and q[1] else -1 for q in t])); fg.append(g)
    return np.array(v),np.array(vt) if vt else np.zeros((0,2)),f,fg
class Human:
    def __init__(s):
        s.v0,s.vt,s.f,s.fg=load_obj(MH+'3dobjs/base.obj'); s.v=s.v0.copy(); s.cache={}
        s.gv={}
        for (fv,_),g in zip(s.f,s.fg): s.gv.setdefault(g,set()).update(fv)
        s.gv={k:np.array(sorted(x)) for k,x in s.gv.items()}
        s.nbody=max(s.gv['body'])+1
    def target(s,name):
        if name in s.cache: return s.cache[name]
        p=MH+'targets/'+name+'.target'
        idx=[];d=[]
        for l in open(p):
            if l[0]=='#' or not l.strip(): continue
            q=l.split(); idx.append(int(q[0])); d.append([float(x) for x in q[1:4]])
        s.cache[name]=(np.array(idx,int),np.array(d).reshape(-1,3)); return s.cache[name]
    def delta(s,name):
        i,d=s.target(name); o=np.zeros_like(s.v0); o[i]=d; return o
    def apply(s,**kw): pass
    def add(s,name,w=1.0):
        if w==0: return s
        i,d=s.target(name); s.v[i]+=d*w; return s
    def lr(s,name,w=1.0):
        for a in 'lr': s.add(name.replace('@',a),w)
        return s
    def joint(s,name,v=None): v=s.v if v is None else v; return v[s.gv[name]].mean(0)
    def proxy(s,path,v=None):
        """return dict(v,vt,f) of an mhclo fitted to current shape"""
        v=s.v if v is None else v
        sc=np.ones(3); rows=[]; obj=None; on=False; dele=[]
        ax={'x_scale':0,'y_scale':1,'z_scale':2}
        for l in open(path,encoding='utf8',errors='ignore'):
            q=l.split()
            if not q or q[0][0]=='#': continue
            if q[0] in ax:
                a=ax[q[0]]; sc[a]=abs(v[int(q[1])][a]-v[int(q[2])][a])/float(q[3]); continue
            if q[0]=='obj_file': obj=q[1]; continue
            if q[0]=='verts': on=True; continue
            if q[0] in('material','name','uuid','basemesh','tag','z_depth','max_pole','weights','delete_verts'):
                if q[0] in('weights','delete_verts'): on=False
                continue
            if on:
                if len(q)==1: rows.append((int(q[0]),)*3+(1,0,0,0,0,0))
                elif len(q)>=9: rows.append(tuple(int(x) for x in q[:3])+tuple(float(x) for x in q[3:9]))
        r=np.array(rows); ii=r[:,:3].astype(int); w=r[:,3:6]; o=r[:,6:9]*sc
        pv=(v[ii]*w[:,:,None]).sum(1)+o
        ov,ovt,of,og=load_obj(os.path.join(os.path.dirname(path),obj))
        return dict(v=pv,vt=ovt,f=of,g=og,bind=(ii,w))
def bl(v): # decimeters Y-up -> meters Z-up
    v=np.asarray(v); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)*0.1
def weights(kind='game_engine'):
    d=json.load(open(MP+f'rigs/standard/weights.{kind}.json')); return d['weights']
def rig(kind='game_engine'):
    d=json.load(open(MP+f'rigs/standard/rig.{kind}.json')); return d.get('bones',d)
