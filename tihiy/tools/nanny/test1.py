import sys; sys.path.insert(0,'/home/claude/th/nanny')
from mh import *
import bpy, math
H=Human()
H.add('macrodetails/caucasian-female-old',1.0)
H.add('macrodetails/universal-female-old-minmuscle-minweight',1.0)
H.add('macrodetails/height/female-old-minmuscle-minweight-maxheight',0.6)
print('nbody',H.nbody,'height',(H.v[:H.nbody,1].max()-H.v[:H.nbody,1].min())/10)
bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,v,f,vt=None,mat=None,sel=None):
    me=bpy.data.meshes.new(name); fs=[x[0] for x in f]; ft=[x[1] for x in f]
    me.from_pydata([tuple(x) for x in v],[],fs)
    if vt is not None and len(vt):
        uv=me.uv_layers.new(name='UV0'); k=0
        for p,t in zip(me.polygons,ft):
            for li,ti in zip(p.loop_indices,t): uv.data[li].uv=vt[ti]
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def imgmat(name,path,rough=.5,alpha=False,sss=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']
    t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); n.links.new(t.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.01,.004,.002)
    if alpha: n.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
body=[x for x,g in zip(H.f,H.fg) if g=='body']
skin=imgmat('skin','/home/claude/th/dl/skinmaker/static/compositor/old_lightskinned_female_diffuse.png',.45,sss=.3)
V=bl(H.v)
o=mesh('body',V[:H.nbody],body,H.vt,skin)
sub=o.modifiers.new('s','SUBSURF'); sub.levels=1; sub.render_levels=1
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); bpy.context.scene.camera=co
import mathutils
def look(o,frm,to): o.location=frm; o.rotation_euler=(mathutils.Vector(to)-mathutils.Vector(frm)).to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.render.resolution_x=560; s.render.resolution_y=700; s.view_settings.view_transform='AgX'
l=bpy.data.lights.new('l','AREA'); l.energy=40; l.size=.4; lo=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(lo)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.025,.03,1)
hz=V[:H.nbody,2].max()
look(lo,(.5,-1.2,hz+.3),(0,0,hz-.2)); 
look(co,(.0,-.62,hz-.12),(0,0,hz-.13)); cam.lens=50
s.render.filepath='/tmp/n1.png'; bpy.ops.render.render(write_still=True)
l.energy=160; look(lo,(1,-2.5,2.6),(0,0,1)); look(co,(.8,-3.2,1.2),(0,0,.9)); cam.lens=45
s.render.filepath='/tmp/n2.png'; bpy.ops.render.render(write_still=True)
