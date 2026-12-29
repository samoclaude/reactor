import sys,time,pickle; sys.path.insert(0,'/home/claude/th/world')
from dress2 import *
import bpy, cv2
TEST='--test' in sys.argv; D=12 if TEST else 33; SPP=16 if TEST else 56
OUT='/home/claude/th/world/out/'; os.makedirs(OUT,exist_ok=True)
t0=time.time(); all_(); print('built',round(time.time()-t0),flush=True)
TRANS={'glass','glassy','shard','water','lampglass','mirror','screen'}
# ---- outer shell
FAC=G()
def facade():
    for ax,c,a,b,n in(('y',0,0,46,-1),('y',20,0,46,1),('x',0,0,20,-1),('x',46,0,20,1)):
        pos=c+n*.19; hs=[(o['u']-o['w']/2,o['u']+o['w']/2,FL[o['f']]['z']+o.get('dz',0)+o['z0'],FL[o['f']]['z']+o.get('dz',0)+o['z1']) for o in O if o['ax']==ax and abs(o['c']-c)<.01 and (o['kind'] in('win',) or o.get('ext'))]
        us=sorted({a-.19,b+.19,*[h[0] for h in hs],*[h[1] for h in hs]}); zs=sorted({-3.9,7.3,*[h[2] for h in hs],*[h[3] for h in hs]})
        for u0,u1 in zip(us[:-1],us[1:]):
            for z0,z1 in zip(zs[:-1],zs[1:]):
                mu,mz=(u0+u1)/2,(z0+z1)/2
                if any(h[0]<mu<h[1] and h[2]<mz<h[3] for h in hs): continue
                o_=(u0,pos,z0) if ax=='y' else (pos,u0,z0); du=(u1-u0,0,0) if ax=='y' else (0,u1-u0,0); FAC.__iadd__(grid(o_,du,(0,0,z1-z0),1,1,'ceil',n=(0,n,0) if ax=='y' else (n,0,0),uvs=(u0/4,z0/4,u1/4,z1/4)))
    FAC.__iadd__(grid((-.6,-.6,7.3),(47.2,0,0),(0,21.2,0),1,1,'ceil',n=(0,0,1)))
facade()
# ---- chart packing: one page per floor
PG={}
for f in range(3):
    ids=[i for i,c in enumerate(CH) if R[c['room']]['f']==f]; Wd=2048 if not TEST else 1024; rects=[(i,int(math.ceil(CH[i]['w']*D))+5,int(math.ceil(CH[i]['h']*D))+5) for i in ids]; rects.sort(key=lambda r:(-r[2],-r[1])); sky=[[0,0,Wd]]; Hm=0   # skyline
    for i,w,h in rects:
        best=None
        for k in range(len(sky)):
            x=sky[k][0]
            if x+w>Wd: break
            y=0;ww=w;j=k
            while ww>0: y=max(y,sky[j][1]); ww-=sky[j][2]-(max(0,x-sky[j][0]) if j==k else 0); j+=1
            if best is None or (y+h,x)<best[:2]: best=(y+h,x,y,k)
        _,x,y,k=best; CH[i]['px']=(x+2,y+2); Hm=max(Hm,y+h); new=[]; 
        for s in sky:
            a,b=s[0],s[0]+s[2]
            if b<=x or a>=x+w: new.append(s)
            else:
                if a<x: new.append([a,s[1],x-a])
                if b>x+w: new.append([x+w,s[1],b-x-w])
        new.append([x,y+h,w]); new.sort(); sky=[]
        for s in new:
            if sky and sky[-1][1]==s[1]: sky[-1][2]+=s[2]
            else: sky.append(s)
    H=int(math.ceil(Hm/64)*64); PG[f]=(Wd,H); print('page',f,PG[f],'fill',round(sum(w*h for _,w,h in rects)/(Wd*H),2),flush=True)
def arch_arrays(r):
    out={}; W_,H_=PG[R[r]['f']]
    for q in AR[r]:
        c=CH[q['ch']]; a,b,da,db=q['lo']; px,py=c['px']; o,u,v=q['o'],q['u'],q['v']; P=np.stack([o,o+u,o+u+v,o+v]); u0,v0,u1,v1=q['uv']; T0=W([[u0,v0],[u1,v0],[u1,v1],[u0,v1]]); L1=W([[px+a*D,py+b*D],[px+(a+da)*D,py+b*D],[px+(a+da)*D,py+(b+db)*D],[px+a*D,py+(b+db)*D]])/W([W_,H_]); I=W([[0,1,2],[0,2,3]])
        if np.dot(np.cross(u,v),q['n'])<0: I=I[:,::-1]
        d=out.setdefault(q['m'],dict(p=[],n=[],t=[],l=[],i=[],k=0)); d['p'].append(P); d['n'].append(np.tile(q['n'],(4,1))); d['t'].append(T0); d['l'].append(L1); d['i'].append(I+d['k']); d['k']+=4
    return {m:{k:np.concatenate(d[k]) for k in('p','n','t','l','i')} for m,d in out.items()}
ARCH={r:arch_arrays(r) for r in R}; PROP={r:merge(PR[r]) for r in R}; DECM={r:merge(DEC[r]) for r in R}
# decals borrow vertex light too
for r in R:
    for m,d in DECM[r].items(): PROP[r]['decal']=d
# ---- probes (ambient cubes)
PB=[]
for r in R:
    x0,y0,x1,y1=R[r]['r']; z=fz(r); nx=max(1,int(round((x1-x0-.6)/1.7))); ny=max(1,int(round((y1-y0-.6)/1.7)))
    for i in range(nx+1):
        for j in range(ny+1): 
            for zz in(.45,1.6): PB.append((R[r]['f'],r,x0+.35+(x1-x0-.7)*i/nx,y0+.35+(y1-y0-.7)*j/ny,z+zz))
for x0 in(0,41):    # stair flights
    for z0 in((-3.7,0) if x0==0 else (0,)):
        for (x,y,z) in((1.2,5,.93),(1.2,2,1.85),(3.8,2,1.85),(3.8,5,2.78)): 
            for zz in(.45,1.6): PB.append((1 if z0==0 else 0,{(0,0):'stA1',(0,-3.7):'bsA',(41,0):'stB1'}[(x0,z0)],x0+x,y,z0+z+zz))
print('probes',len(PB))
# ================================================================ blender
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=SPP; C.use_adaptive_sampling=False; C.max_bounces=6; C.diffuse_bounces=5; C.glossy_bounces=1; C.transmission_bounces=1; C.sample_clamp_indirect=3; C.caustics_reflective=False; C.caustics_refractive=False; C.use_light_tree=True; S.render.threads_mode='FIXED'; S.render.threads=2
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
ALB={}
def albedo(m):
    if m not in ALB:
        p=f'/home/claude/th/tex/out/{m}_c.webp'; ALB[m]=lin(cv2.resize(cv2.imread(p)[:,:,::-1].astype(np.float32)/255,(64,64),interpolation=cv2.INTER_AREA)).mean((0,1)) if os.path.exists(p) else W({'snow':(.8,.82,.85),'poster':(.30,.24,.18),'clock':(.5,.48,.42)}.get(m,(.3,.3,.3)))
    return ALB[m]
MT={}
def mat(m,img=None):
    k=(m,img.name if img else '')
    if k in MT: return MT[k]
    x=bpy.data.materials.new(m); x.use_nodes=True; nt=x.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*[float(min(.85,a)) for a in albedo(m)],1); nt.links.new(d.outputs[0],o.inputs[0]); x['alb']=[float(a) for a in albedo(m)]
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.nodes.active=t; t.select=True
    MT[k]=x; return x
def mk(name,parts,img=None,uv=False,shadow=True):
    """parts: list of (mat, p, i, l)"""
    P=[];I=[];M=[];L=[];k=0; ms=[]
    for m,p,i,l in parts:
        if m not in ms: ms.append(m)
        P.append(p); I.append(i+k); M.append(np.full(len(i),ms.index(m))); k+=len(p)
        if uv: L.append(l)
    P=np.concatenate(P); I=np.concatenate(I); M=np.concatenate(M); me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(len(I)*3); me.loops.foreach_set('vertex_index',I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start',np.arange(0,len(I)*3,3,dtype=np.int32)); me.polygons.foreach_set('material_index',M.astype(np.int32)); me.update(calc_edges=True)
    if uv: L=np.concatenate(L); u=me.uv_layers.new(name='lm'); u.data.foreach_set('uv',L[I.ravel()].astype(np.float32).ravel())
    for m in ms: me.materials.append(mat(m,img))
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    if not shadow:
        for a in('visible_shadow','visible_diffuse','visible_glossy','visible_transmission'): setattr(o,a,False)
    return o,P
OB={}
IM={}
for f in range(3):
    rs=[r for r in R if R[r]['f']==f]; img=bpy.data.images.new(f'lm{f}',PG[f][0],PG[f][1],alpha=False,float_buffer=True); img.colorspace_settings.name='Non-Color'; IM[f]=img
    OB['a',f]=mk(f'arch{f}',[(m,d['p'],d['i'],d['l']) for r in rs for m,d in ARCH[r].items()],img,True)[0]
    solid=[(r,m) for r in rs for m in sorted(PROP[r]) if m not in TRANS and m!='decal']; tr=[(r,m) for r in rs for m in sorted(PROP[r]) if m in TRANS or m=='decal']
    # nudge vertices along normals so contact points are not buried
    OB['p',f]=mk(f'prop{f}',[(m,PROP[r][m]['p']+PROP[r][m]['n']*.0015,PROP[r][m]['i'],None) for r,m in solid])[0]; OB['po',f]=solid
    OB['t',f]=mk(f'tran{f}',[('ceil',PROP[r][m]['p']+PROP[r][m]['n']*.012,PROP[r][m]['i'],None) for r,m in tr],None,False,False)[0]; OB['to',f]=tr
    pb=[p for p in PB if p[0]==f]; P=[];I=[]; e=.004
    DIR=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    for k,(_,_,x,y,z) in enumerate(pb):
        for q,n in enumerate(DIR):
            n=W(n,float); a=np.cross(n,(0,0,1.) if abs(n[2])<.5 else (1.,0,0)); b=np.cross(n,a); c=W([x,y,z])+n*.02; P+=[c+a*e+b*e,c-a*e+b*e,c-a*e-b*e,c+a*e-b*e]; j=(k*6+q)*4; I+=[[j,j+1,j+2],[j,j+2,j+3]]
    P=np.array(P); I=np.array(I); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); want=np.repeat(np.tile(np.array(DIR,float),(len(pb),1)),2,0); bad=(fn*want).sum(1)<0; I[bad]=I[bad][:,::-1]
    OB['b',f]=mk(f'prob{f}',[('ceil',P,I,None)],None,False,False)[0]; OB['bo',f]=pb
sh=merge(FAC); mk('facade',[(m,d['p'],d['i'],None) for m,d in sh.items()])
def light(kind,name,loc,energy,col=(1,1,1),**k):
    l=bpy.data.lights.new(name,kind); l.energy=energy; l.color=col; [setattr(l,a,b) for a,b in k.items() if a not in('rot','dir')]; o=bpy.data.objects.new(name,l); o.location=loc; S.collection.objects.link(o)
    if 'dir' in k: import mathutils; o.rotation_euler=mathutils.Vector(k['dir']).to_track_quat('-Z','Y').to_euler()
    return o
MO=[light('SUN','moon',(0,0,30),2.2,(.62,.76,1.),angle=.03,dir=MOON)]
for o in O:
    if o['kind']=='win' or o.get('ext'):
        if o['kind']=='dbl': continue
        c=o['c']; n=(-1 if c<5 else 1); z=FL[o['f']]['z']+o.get('dz',0)+(o['z0']+o['z1'])/2; w,h=o['w'],o['z1']-o['z0']; loc=(o['u'],c+n*.30,z) if o['ax']=='y' else (c+n*.30,o['u'],z); d=(0,-n,-.12) if o['ax']=='y' else (-n,0,-.12); K=.11 if c not in(64,) else 2.2
        north=o['ax']=='y' and c>5; MO.append(light('AREA','sky',loc,K*math.pi*w*h*(1.15 if north else 1.),(.50,.66,1.) if c!=64 else (.72,.80,1.),shape='RECTANGLE',size=w,size_y=h,dir=d))
LA=[]
for l in L:
    z=FL[l['f']]['z']+l['bz']; col=[(1,0,0),(0,1,0),(0,0,1)][l['g']%3]; k=l['kind']; p=l['p']*{'pend':26,'globe':20,'cage':16,'desk':9,'red':6,'tvglow':8,'crt':5}[k]
    if k=='pend': o=light('SPOT','l',(l['x'],l['y'],z+.02),p*2.2,col,spot_size=2.65,spot_blend=.45,shadow_soft_size=.05,dir=(0,0,-1)); LA.append((l['g']//3,o)); o=light('POINT','l',(l['x'],l['y'],z-.12),p*.16,col,shadow_soft_size=.05)
    elif k=='desk': o=light('SPOT','l',(l['x'],l['y'],z),p*1.6,col,spot_size=2.5,spot_blend=.6,shadow_soft_size=.05,dir=(.0,0,-1)); LA.append((l['g']//3,o)); o=light('POINT','l',(l['x'],l['y'],z+.14),p*.35,col,shadow_soft_size=.06)
    elif k=='tvglow': o=light('AREA','l',(l['x'],l['y'],z),p,col,shape='RECTANGLE',size=.4,size_y=.3,dir=(0,-1,-.05))
    elif k=='crt': o=light('AREA','l',(l['x']-.25,l['y'],z),p,col,shape='RECTANGLE',size=.3,size_y=.24,dir=(-1,0,-.05))
    else: o=light('POINT','l',(l['x'],l['y'],z-(.02 if k=='cage' else 0)),p,col,shadow_soft_size=.06)
    LA.append((l['g']//3,o))
def only(objs):
    s=set(o.name for o in objs)
    for o in S.objects:
        if o.type=='LIGHT': o.hide_render=o.name not in s
def grey(on):
    for (m,_),x in MT.items():
        d=[n for n in x.node_tree.nodes if n.type=='BSDF_DIFFUSE'][0]; a=list(x['alb']); g=min(.8,.2126*a[0]+.7152*a[1]+.0722*a[2]); d.inputs[0].default_value=(g,g,g,1) if on else (*[min(.85,q) for q in a],1)
def bake_img(o,img):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; S.render.bake.use_clear=True; S.render.bake.margin=3; S.render.bake.target='IMAGE_TEXTURES'
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True,margin=3,target='IMAGE_TEXTURES'); a=np.empty(img.size[0]*img.size[1]*4,np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1],img.size[0],4)[:,:,:3].copy()
def bake_v(o):
    me=o.data
    if 'c' not in me.color_attributes: me.color_attributes.new('c','FLOAT_COLOR','POINT')
    me.color_attributes.active_color=me.color_attributes['c']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True,target='VERTEX_COLORS'); a=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['c'].data.foreach_get('color',a); return a.reshape(-1,4)[:,:3].copy()
RES={}
pickle.dump(dict(ARCH=ARCH,PROP=PROP,PG=PG,PB=PB,D=D,po={f:OB['po',f] for f in range(3)},to={f:OB['to',f] for f in range(3)},SOL=SOL,HIDE=HIDE,SPOT=SPOT,INST=INST,O=O,L=L,R=R,FL=FL,FAC=sh),open(OUT+('geo_t.pkl' if TEST else 'geo.pkl'),'wb')); print('saved geo',round(time.time()-t0),flush=True)
if '--geo' in sys.argv: sys.exit()
for ps in(0,1,2):
    if ps==0: only(MO); grey(False)
    else: only([o for g,o in LA if g==ps-1]); grey(True)
    for f in(1,2,0):
        t=time.time(); RES['a',f,ps]=bake_img(OB['a',f],IM[f]); t1=time.time(); C.samples=SPP*2 if not TEST else SPP; RES['p',f,ps]=bake_v(OB['p',f]); RES['t',f,ps]=bake_v(OB['t',f]); C.samples=SPP*4; RES['b',f,ps]=bake_v(OB['b',f]); C.samples=SPP
        print('bake',ps,f,'img',round(t1-t),'vert',round(time.time()-t1),'max',round(float(RES['a',f,ps].max()),2),'mean',round(float(RES['a',f,ps].mean()),4),flush=True)
        np.save(OUT+f'{"t" if TEST else "f"}_a{f}{ps}.npy',RES['a',f,ps].astype(np.float16))
        for k in 'ptb': np.save(OUT+f'{"t" if TEST else "f"}_{k}{f}{ps}.npy',RES[k,f,ps].astype(np.float32))
print('done',round(time.time()-t0))
