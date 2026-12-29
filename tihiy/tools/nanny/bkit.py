import os
def mesh(name,v,f,vt=None,mat=None):
    me=bpy.data.meshes.new(name); fs=[x[0] for x in f]; ft=[x[1] for x in f]; me.from_pydata([tuple(map(float,x)) for x in v],[],fs)
    if vt is not None and len(vt):
        uv=me.uv_layers.new(name='UV0'); a=np.concatenate([vt[np.array(t)] for t in ft]); uv.data.foreach_set('uv',a.astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def imgmat(name,path,rough=.5,alpha=False,sss=0.0,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path)
    if tint: mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); n.links.new(t.outputs[0],mx.inputs[6]); n.links.new(mx.outputs[2],b.inputs['Base Color'])
    else: n.links.new(t.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.01,.004,.002)
    if alpha: n.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
def look(o,frm,to): o.location=frm; o.rotation_euler=(mathutils.Vector(to)-mathutils.Vector(frm)).to_track_quat('-Z','Y').to_euler()
def cam_light(r=560,bg=(.02,.025,.03)):
    global cam,co,l,lo
    s=bpy.context.scene; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; l=bpy.data.lights.new('l','AREA'); lo=bpy.data.objects.new('l',l); s.collection.objects.link(lo); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*bg,1); s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=r; s.view_settings.view_transform='AgX'; s.cycles.max_bounces=4
def render(p,spp=16): s=bpy.context.scene; s.cycles.samples=spp; s.render.filepath=p; bpy.ops.render.render(write_still=True)
