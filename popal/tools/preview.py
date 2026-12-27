# Быстрый просмотр: python preview.py <ствол> <куда> — сбоку, сзади, три четверти
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *; import guns
def setup(o):
    s = bpy.context.scene; W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55
    for i, (k, v) in enumerate(MATS.items()):
        m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = [pow(x, 2.2) for x in v[0]]
        if k == 'paint': c = [.62, .20, .05]
        if k == 'acc': c = [.42, .75, .03]
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = v[1]; b.inputs['Metallic'].default_value = v[2]
        if k == 'glow': b.inputs['Emission Color'].default_value = (.6, 1, .1, 1); b.inputs['Emission Strength'].default_value = 4
        if k == 'scr': b.inputs['Emission Color'].default_value = (.3, .9, .2, 1); b.inputs['Emission Strength'].default_value = 1
        o.data.materials.append(m)
    n = len(o.data.polygons); a = np.zeros(n, np.int32); o.data.attributes['mid'].data.foreach_get('value', a); o.data.polygons.foreach_set('material_index', a)
    for L, e, sz in (((30, -20, 50), 60000, 30), ((-40, 10, 30), 30000, 40), ((0, 40, 40), 30000, 20)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = sz; q = bpy.data.objects.new('a', l); s.collection.objects.link(q); q.location = L; q.rotation_euler = (Vector((0, 8, 0)) - q.location).to_track_quat('-Z', 'Y').to_euler()
def shot(path, loc, at, lens=60, res=(960, 540), spp=24):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_start = .5; c.clip_end = 1000; q = bpy.data.objects.new('c', c); s.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(at) - q.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = q
    s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.render.filepath = path; s.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    n, out = sys.argv[1:3]; reset(); g = guns.GUNS[n](); o = g.finish(); print(n, 'вершин', len(o.data.vertices), 'треугольников', len(o.data.polygons)); setup(o)
    mid, far = {'berkut': (8, 75), 'osa': (12, 105), 'bars': (12, 165), 'tulpar': (11, 170), 'sunkar': (21, 220)}[n]
    shot(out + '_side.jpg', (-far, mid, 2), (0, mid, -1.5), 90 if n == 'berkut' else 75); shot(out + '_34.jpg', (far * .55, -far * .35, far * .32), (0, mid, -1), 80); shot(out + '_fp.jpg', (0, -32 if n == 'berkut' else -17, g.sight[2] + (1.6 if n == 'berkut' else .9)), (0, 20, g.sight[2] - .3), 45); shot(out + '_hip.jpg', (-9, -24, 9), (2, 30, 1), 35)
