# Картинки для закупки: гранаты, броня, шлем. python items.py <he|fl|sm|kev|helm> <куда> [проб]
# Модели собираются тем же набором, что и стволы, и рендерятся в Blender с прозрачным фоном. Сантиметры, X вправо, Y от зрителя, Z вверх.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *
NEW = {'red': ((.86, .20, .10), .42, .1), 'olive': ((.30, .34, .22), .55, .15), 'white': ((.86, .88, .92), .38, .1), 'cob': ((.16, .24, .95), .38, .1), 'gray': ((.45, .49, .52), .5, .15), 'lime': ((.72, .92, .10), .42, 0), 'zinc': ((.66, .67, .66), .36, .75), 'ring': ((.86, .87, .88), .3, .35), 'sand': ((.33, .35, .42), .88, 0), 'web': ((.23, .245, .31), .92, 0), 'dcl': ((.13, .14, .19), .94, 0), 'shell': ((.35, .37, .45), .5, .05), 'orange': ((.95, .38, .12), .55, 0)}
for k, v in NEW.items(): MATS[k] = (*v, 0)
MID.clear(); MID.update({k: i for i, k in enumerate(MATS)})
Tm = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z)); Ro = lambda a, ax: Matrix.Rotation(R(a), 4, ax)
def strip(g, P, th, w, x=0, **k):
    """полоска металла по ломаной (y, z)"""
    P = [Vector(p) for p in P]; L, Q = [], []
    for i, p in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = (b - a).normalized(); n = Vector((-d.y, d.x)); L.append(p + n * th / 2); Q.append(p - n * th / 2)
    return g.prof([tuple(q) for q in L] + [tuple(q) for q in reversed(Q)], w, x=x, **k)
def torus(g, R0, r, **k): return g.lathe([(math.cos(a) * r, R0 + math.sin(a) * r) for a in [i * math.pi / 5 for i in range(10)]], **k)
def fuse(g, z, body, down):
    """запал: головка, рычаг и кольцо. body — радиус корпуса, down — докуда идёт рычаг"""
    g.lathe([(z - .1, 0), (z - .1, 1.25), (z + .5, 1.25), (z + .55, 1.0), (z + 1.5, 1.0), (z + 1.62, .85), (z + 1.62, 0)], mat='zinc', axis='z', n=28); g.box(-.62, .62, -1.35, 1.0, z + 1.45, z + 2.35, mat='zinc', bev=.12)
    o = strip(g, [(1.25, z + 2.42), (-.3, z + 2.5), (-1.55, z + 2.2), (-body - .25, z + .7), (-body - .55, z - 1.2), (-body - .5, down + .8), (-body - .15, down)], .16, 1.25, mat='zinc', bev=.04)
    q = torus(g, 1.42, .14, mat='ring', n=36); g.move(q, Tm(1.95, -.55, z + 1.15) @ Ro(62, 'Z') @ Ro(12, 'X')); p = g.lathe([(-1.6, 0), (-1.6, .12), (1.5, .12), (1.5, 0)], mat='ring', axis='x', n=10); g.move(p, Tm(0, -.55, z + 1.9)); return o
def he():
    g = Gun('he'); A = [(-3.15, 0), (-3.12, 1.1), (-2.7, 1.95), (-1.9, 2.72), (-.8, 3.18), (.25, 3.24), (1.3, 2.98), (2.2, 2.35), (2.75, 1.6), (3.0, 1.35), (3.4, 1.35), (3.4, 0)]
    g.lathe(A, mat='olive', axis='z', n=56, ang=30); g.lathe([(-.62, 3.10), (-.62, 3.27), (-.2, 3.32), (.2, 3.33), (.55, 3.27), (.55, 3.1)], mat='red', axis='z', n=56, ang=50); g.lathe([(1.62, 2.72), (1.62, 2.87), (1.92, 2.67), (1.92, 2.5)], mat='lime', axis='z', n=56); fuse(g, 3.4, 3.0, -.4); return g
def fl():
    g = Gun('fl'); h = 4.6; r = 1.72; b = g.lathe([(-h, r - .3), (-h, r), (h, r), (h, r - .3)], mat='white', axis='z', n=48); C = []
    for j, z in enumerate((-2.75, -.95, .95, 2.75)):
        for i in range(8): c = g.cyl(.8, 3, .46, mat='black', bev=0, n=16, ch=.01); g.move(c, Ro(i * 45 + (22.5 if j % 2 else 0), 'Z') @ Tm(0, 0, z)); C.append(c)
    g.cut(b, C); g.lathe([(-h + .4, 0), (-h + .4, r - .34), (h - .4, r - .34), (h - .4, 0)], mat='black', axis='z', n=36)
    for s in (1, -1): g.lathe([(s * h - .55, 0), (s * h - .55, r + .30), (s * h - .35, r + .42), (s * h + .35, r + .42), (s * h + .55, r + .30), (s * h + .55, 0)], mat='dark', axis='z', n=6, bev=.08)
    g.lathe([(-.34, r - .02), (-.34, r + .09), (.34, r + .09), (.34, r - .02)], mat='cob', axis='z', n=48); fuse(g, h + .55, 1.75, -1.6); return g
def sm():
    g = Gun('sm'); h = 4.7; r = 2.35; g.lathe([(-h, 0), (-h, r - .3), (-h + .1, r), (-h + .45, r + .08), (-h + .7, r), (h - .7, r), (h - .45, r + .08), (h - .1, r), (h, r - .3), (h + .02, 1.3), (h + .3, 1.2), (h + .3, 0)], mat='gray', axis='z', n=52, ang=26)
    g.lathe([(1.5, r - .02), (1.5, r + .07), (2.75, r + .07), (2.75, r - .02)], mat='lime', axis='z', n=52); g.lathe([(-2.9, r - .02), (-2.9, r + .06), (-2.45, r + .06), (-2.45, r - .02)], mat='dark', axis='z', n=52)
    for i in range(4): a = i * 90 + 45; q = g.cyl(-.12, .1, .34, mat='black', bev=0, n=14, ch=.02); g.move(q, Ro(a, 'Z') @ Tm(0, 1.72, h + .02) @ Ro(90, 'X'))
    fuse(g, h + .3, 2.4, -1.2); return g
OUT = [(-12.5, -17, 2.2), (12.5, -17, 2.2), (14.6, -8, 2), (14.2, 1, 3), (9.6, 7.5, 2.5), (9.0, 15.8, 1.2), (4.6, 16.6, 1.2), (4.2, 10.6, 2.2), (-4.2, 10.6, 2.2), (-4.6, 16.6, 1.2), (-9.0, 15.8, 1.2), (-9.6, 7.5, 2.5), (-14.2, 1, 3), (-14.6, -8, 2)]
def kev(g=None):
    g = g or Gun('kev'); g.sect(OUT, -1.9, 1.7, mat='sand', bev=.75, seg=3, n=6); g.sect([(p[0] * .985, p[1] * .985 - .1, p[2]) for p in OUT], 13.2, 16.2, mat='dcl', bev=.7, seg=3, n=6)
    for z in (-14.6, 3.4, 6.2): g.box(-9.6 if z < 6 else -8.2, 9.6 if z < 6 else 8.2, -2.32, -1.7, z, z + 1.9, mat='web', bev=.14)
    for z in (-14.6, 3.4, 6.2):
        for i in range(-2, 3): g.box(i * 3.55 - .14, i * 3.55 + .14, -2.42, -2.0, z + .1, z + 1.8, mat='dcl', bev=.05)
    for i, x in enumerate((-7.1, 0, 7.1)): # подсумки
        g.box(x - 3.15, x + 3.15, -5.0, -1.7, -11.4, 1.0, mat='sand', bev=.55, seg=3); g.box(x - 3.3, x + 3.3, -5.45, -1.9, -2.9, 1.7, mat='web', bev=.5, seg=3); g.box(x - .75, x + .75, -5.75, -5.2, -5.4, .8, mat='dcl', bev=.12); g.box(x - .95, x + .95, -5.95, -5.5, -5.6, -4.3, mat='orange' if i == 1 else 'lime' if i == 5 else 'dcl', bev=.14)
    g.box(-5.6, -.8, -2.62, -2.0, 6.0, 8.6, mat='orange', bev=.12); g.box(1.6, 7.4, -2.62, -2.0, 6.3, 8.2, mat='dcl', bev=.12)
    for s in (1, -1):
        o = strip(g, [(-1.4, 13.2), (-1.0, 16.6), (1.4, 19.2), (6.8, 20.4), (11.6, 19.4), (14.4, 16.4), (14.8, 13)], 1.7, 4.6, x=s * 6.8, mat='sand', bev=.5, seg=2); g.box(s * 6.8 - 1.7, s * 6.8 + 1.7, -2.75, -1.2, 11.4, 14.6, mat='web', bev=.25)
        o = g.box(s * 14.2 - 1.1, s * 14.2 + 1.1, .5, 14.5, -14.6, -3.2, mat='web', bev=.5, seg=2)
    return g
def shell(g, at=(0, 0, 0), k=1.0):
    n0 = len(g.parts); H = [(-3.6, 11.3), (-1.0, 11.75), (2.2, 11.5), (5.2, 10.3), (7.8, 8.0), (9.6, 4.9), (10.4, 1.8), (10.55, 0)]
    o = g.lathe([(-3.6, 0)] + H, mat='shell', axis='z', n=64, ang=30); c = []
    for s in (1, -1): q = g.lathe([(-8, 0), (-8, 5.4), (8, 5.4), (8, 0)], mat='dark', axis='x', n=40, bev=0); g.move(q, Tm(s * 13.5, 1.5, -5.6)); c.append(q)
    c.append(g.box(-9, 9, -16, -9.4, -6, -2.0, bev=0)); c.append(g.lathe([(-5, 0), (-5, 10.7), (-1.2, 10.9), (3, 10.2), (6, 8.4), (8.4, 5.2), (9.5, 0)], mat='dcl', axis='z', n=48)); g.cut(o, c); o['bev'] = .22; o['seg'] = 2
    for s in (1, -1):
        q = g.prof([(-6.2, .4, .5), (5.8, .4, .5), (6.6, -1.3, .5), (3.4, -1.5, .4), (1.4, .0, 1), (-2.6, .0, 1), (-4.4, -1.7, .4), (-6.8, -1.3, .5)], 1.0, x=0, mat='dark', bev=.14); g.move(q, Tm(s * 11.7, .8, .9) @ Ro(s * -4, 'Y')); q = g.prof([(-4.6, .1), (4.4, .1), (4.4, -.32), (-4.6, -.32)], 1.3, mat='orange', bev=.08); g.move(q, Tm(s * 11.7, .8, .9) @ Ro(s * -4, 'Y'))
        q = strip(g, [(-3.2, -1.6), (-4.6, -5.2), (-6.4, -8.6), (-7.0, -9.6)], .35, 1.5, mat='dcl', bev=.06); g.move(q, Tm(s * 10.4, .6, .4) @ Ro(s * 16, 'Y'))
    q = g.box(-2.3, 2.3, -.7, .5, -1.7, 1.9, mat='dark', bev=.3, seg=2); g.move(q, Tm(0, -11.0, 3.2) @ Ro(-14, 'X')); q = g.box(-1.1, 1.1, -1.1, .2, -1.2, .7, mat='zinc', bev=.16); g.move(q, Tm(0, -11.0, 3.2) @ Ro(-14, 'X'))
    for a in (-52, 0, 52): q = g.box(-1.5, 1.5, -.16, .16, -3.2, 3.2, mat='web', bev=.12); g.move(q, Ro(a, 'Z') @ Tm(0, -.0, 0) @ Ro(0, 'X') @ Tm(0, -8.0, 7.95) @ Ro(-45, 'X'))
    for o in g.parts[n0:]: g.move(o, Tm(*at) @ Matrix.Diagonal((k, k * 1.12, k, 1)))
def helm():
    g = kev(); n0 = len(g.parts)
    for o in g.parts: g.move(o, Tm(3.4, 4, -3.5) @ Matrix.Scale(.94, 4))
    shell(g, (-11.4, -14, -8.6), .92); return g
def med(g=None):
    """аптечка: белый чемоданчик с сердцем"""
    g = Gun('he'); r = lambda x0, x1, z0, z1, q: [(x0, z0, q), (x1, z0, q), (x1, z1, q), (x0, z1, q)]
    g.sect(r(-6.2, 6.2, -4.6, 4.2, 1.5), -2.3, 2.3, mat='white', bev=.45, seg=3); g.sect(r(-6.32, 6.32, .75, 1.35, .1), -2.42, 2.42, mat='gray', bev=.08); g.sect(r(-5.2, -3.7, .1, 2.0, .3), -2.75, -2.2, mat='zinc', bev=.1); g.sect(r(3.7, 5.2, .1, 2.0, .3), -2.75, -2.2, mat='zinc', bev=.1)
    for x in (-2.5, 2.5): g.sect(r(x - .45, x + .45, 3.9, 6.0, .2), -.55, .55, mat='gray', bev=.12)
    g.sect(r(-3.1, 3.1, 5.4, 6.5, .5), -.65, .65, mat='dcl', bev=.22, seg=3); P = []
    for i in range(40): t = i / 40 * 2 * math.pi; P.append((.165 * 16 * math.sin(t) ** 3, .165 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - .55))
    g.sect(P, -2.85, -2.2, mat='red', bev=.16, seg=3); return g
I = {'he': (he, (-9, -17, 8), (.1, 0, 1.35), 62), 'fl': (fl, (-9, -18, 7), (.1, 0, 1.4), 62), 'sm': (sm, (-9, -18, 8), (.1, 0, 1.5), 62), 'kev': (kev, (-34, -78, 24), (0, 5, 1.2), 62), 'med': (med, (-9, -26, 8), (0, 0, .6), 62), 'helm': (helm, (-30, -82, 26), (-3.0, 2, -1.0), 62)}
if __name__ == '__main__':
    n, out = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48; s = reset(); f, loc, at, lens = I[n]; g = f(); o = g.finish(); wide = n in ('kev', 'helm')
    if wide: # облегает тело
        me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        if n == 'kev': k = np.clip(1 - np.maximum(0, v[:, 1] - 3) / 14, 0, 1); v[:, 1] += v[:, 0] ** 2 * .014 * k
        me.vertices.foreach_set('co', v.ravel()); me.update()
    W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.62, .68, .85, 1); bg.inputs[1].default_value = .75; mt = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], mt.inputs[0])
    o.data.materials.clear()
    for k, v in MATS.items(): m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*[pow(x, 2.2) for x in v[0]], 1); b.inputs['Roughness'].default_value = v[1]; b.inputs['Metallic'].default_value = v[2]; o.data.materials.append(m)
    c = len(o.data.polygons); a = np.zeros(c, np.int32); o.data.attributes['mid'].data.foreach_get('value', a); o.data.polygons.foreach_set('material_index', a); K = 4.4 if wide else 1
    for L, e, sz in (((-14, -22, 26), 9000, 14), ((24, -10, 10), 5200, 18), ((6, 26, 22), 15000, 12)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e * K * K; l.size = sz * K; q = bpy.data.objects.new('a', l); s.collection.objects.link(q); q.location = [x * K for x in L]; q.rotation_euler = (Vector(at) - q.location).to_track_quat('-Z', 'Y').to_euler()
    cm = bpy.data.cameras.new('c'); cm.lens = lens; cm.clip_start = .5; cm.clip_end = 1000; q = bpy.data.objects.new('c', cm); s.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(at) - q.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = q; s.render.resolution_x = s.render.resolution_y = 480
    from bpy_extras.object_utils import world_to_camera_view as wc
    for _ in range(3): # вписать в кадр
        bpy.context.view_layer.update(); P = [wc(s, q, x.co) for x in o.data.vertices]; x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); k = .94 / max(x1 - x0, y1 - y0); cm.shift_x += (x0 + x1) / 2 - .5; cm.shift_y += (y0 + y1) / 2 - .5; cm.shift_x *= k; cm.shift_y *= k; cm.lens *= k
    s.render.film_transparent = True; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .5; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print(n, len(o.data.vertices))
