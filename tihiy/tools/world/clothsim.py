import sys; sys.path.insert(0,'/home/claude/th/nanny')
from rigkit import *
import bpy, mathutils, os, time
OUT='/home/claude/th/world/cloth/'; os.makedirs(OUT,exist_ok=True)
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def addmesh(n,v,f):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); return o
def collider(o,th=.008,fr=8):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
    m=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=th; o.collision.cloth_friction=fr; return o
def gridmesh(n,nx,ny,fn):
    v=[fn(i/nx,j/ny) for i in range(nx+1) for j in range(ny+1)]; f=[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]; return addmesh(n,v,f)
def sim(o,frames,pin=None,stiff=8,bend=.12,mass=.25,air=1.5,qual=6,selfc=False,shrink=0,wind=None):
    s=bpy.context.scene; s.frame_start=1; s.frame_end=frames; m=o.modifiers.new('cl','CLOTH'); c=m.settings; c.quality=qual; c.mass=mass; c.tension_stiffness=stiff; c.compression_stiffness=stiff; c.shear_stiffness=stiff*.5; c.bending_stiffness=bend; c.air_damping=air; c.tension_damping=5; c.compression_damping=5
    m.collision_settings.distance_min=.006; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=selfc; m.collision_settings.self_distance_min=.006
    if shrink: c.shrink_min=shrink
    if pin is not None:
        g=o.vertex_groups.new(name='pin'); g.add([int(i) for i in pin],1.0,'REPLACE'); c.vertex_group_mass='pin'
    m.point_cache.frame_end=frames
    for f in range(1,frames+1): s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); v=np.array([x.co[:] for x in me.vertices]); return v
def out(name,v,f4,uv,smooth=1):
    f4=np.array(f4); 
    # light laplacian to remove sim jitter
    nb=[set() for _ in v]
    for q in f4:
        for a in range(4): nb[q[a]].add(q[(a+1)%4]); nb[q[a]].add(q[a-1])
    for _ in range(smooth): v=np.array([v[i]*.6+.4*v[list(nb[i])].mean(0) for i in range(len(v))])
    t=np.concatenate([f4[:,[0,1,2]],f4[:,[0,2,3]]]); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for q in range(3): np.add.at(n,t[:,q],fn)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; np.savez_compressed(OUT+name+'.npz',p=v,n=n,t=uv,i=t); print(name,len(v),len(t),np.round(v.min(0),2),np.round(v.max(0),2),flush=True)
def faces(nx,ny): return [(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
def uvs(nx,ny,w,h): return np.array([(i/nx*w,j/ny*h) for i in range(nx+1) for j in range(ny+1)])
TOP=.515
def lying(H,kind):
    B=Body(H,False); V=B.skin(B.fk(supine_pose(kind))); f=tri(body_faces(H)); V=V[:H.nbody]
    # stand (z up, facing -y) -> lying on back: head to -y, face up
    Q=np.stack([-V[:,0],-(V[:,2]-V[:,2].max()/2),-V[:,1]],-1); Q[:,2]-=np.percentile(Q[:,2],1.5); Q[:,2]+=TOP; Q[:,1]-= (Q[:,1].min()+.90); return Q,f
def bedbox(): 
    o=addmesh('bed',[(x,y,z) for x in(-.42,.42) for y in(-.93,.93) for z in(.38,TOP)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)]); return collider(o)
which=sys.argv[1:]
def want(n): return not which or n in which
bod=[human('male','old','minmuscle','averageweight',.45),human('female','old','averagemuscle','averageweight',.4),human('male','middleage' if False else 'young','minmuscle','minweight',.6)]
for k in range(3):
    if not want('cov'): break
    t=time.time(); reset(); Q,f=lying(bod[k],[0,1,0][k]); collider(addmesh('b',Q,f)); bedbox(); nx,ny=40,62; w,h=1.46,2.18
    o=gridmesh('s',nx,ny,lambda a,b:((a-.5)*w+.012*math.sin(b*23+k),(b-.5)*h-.02,.98+.012*math.sin(a*31)*math.cos(b*27+k))); v=sim(o,52,None,6,.05,.22,1.2,5,False); out('cov%d'%k,v,faces(nx,ny),uvs(nx,ny,w,h)); print(time.time()-t)
if want('bedmade'):
    reset(); bedbox(); nx,ny=40,60; o=gridmesh('s',nx,ny,lambda a,b:((a-.5)*1.40+.01*math.sin(b*23),(b-.5)*1.62+.16,.62+.02*math.sin(a*17+b*9)*math.cos(b*21))); v=sim(o,44,None,6,.4,.35,1.5,5,False); out('bedmade',v,faces(nx,ny),uvs(nx,ny,1.4,1.62))
if want('sheetmess'):
    reset(); bedbox(); nx,ny=44,60; o=gridmesh('s',nx,ny,lambda a,b:((a-.5)*.75+.16*math.sin(b*9)+.05*math.sin(a*25+b*13),(b-.5)*1.05+.25+.12*math.sin(a*8),.80+.10*math.sin(a*19)*math.sin(b*15)+.18*b)); v=sim(o,54,None,4,.03,.2,1.2,6,True); out('sheetmess',v,faces(nx,ny),uvs(nx,ny,1.5,2.1))
for k in range(3):
    if not want('hang'): break
    reset(); nx,ny=46,58; w,h=1.55,1.95; g=1-[.10,.06,.16][k]
    o=gridmesh('s',nx,ny,lambda a,b:((a-.5)*w*g+.0,.03*math.sin(a*math.pi*2*(5+k)+k)*(1 if True else 0),-b*h)); r=np.random.default_rng(k); pins=[i*(ny+1) for i in range(nx+1) if i%[6,8,5][k]==0 or i==nx]
    v=sim(o,60,pins,5,.06,.2,.9,5,False); out('hang%d'%k,v,faces(nx,ny),uvs(nx,ny,w,h))
for k in range(3):
    if not want('coat'): break
    reset(); nx,ny=36,52; w,h=1.15,1.15; r=np.random.default_rng(k+5)
    # hook + soft shoulder
    v0,f0=[],[]; 
    o1=gridmesh('hook',10,6,lambda a,b:(.19*(a-.5)*2*1.0,.055*math.cos(b*2*math.pi)*(1-.5*abs(a-.5)*2),-.02-.10*abs(a-.5)*2+.045*math.sin(b*2*math.pi)*(1-.5*abs(a-.5)*2))); collider(o1,.006,30)
    o=gridmesh('s',nx,ny,lambda a,b:((a-.5)*w*.62,.16*math.sin((a-.5)*3.0)*0+.10*math.cos(a*math.pi*2)*.6-.0+ (.0),.07-abs(b-.5)*0-(b)*0+.02*math.sin(b*20)) if False else ((a-.5)*w*.75,(b-.5)*h*.62,.08+.01*math.sin(a*20+b*11+k)))
    v=sim(o,80,[int(nx/2)*(ny+1)+int(ny*(.36+.05*k))],5,.10,.35,1.0,6,False); out('coat%d'%k,v,faces(nx,ny),uvs(nx,ny,w,h))
for k in range(2):
    if not want('curt'): break
    reset(); nx,ny=54,50; w,h=1.5,2.2; o=gridmesh('s',nx,ny,lambda a,b:(a*w*[.45,.62][k],.045*math.sin(a*math.pi*2*[8,9][k]),-b*h)); v=sim(o,44,[i*(ny+1) for i in range(nx+1)],6,.10,.2,1.0,5,False); out('curt%d'%k,v,faces(nx,ny),uvs(nx,ny,w,h))
