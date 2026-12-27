# Просмотр рук на оружии: python preview_h.py <ствол> <куда>
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *; import guns, hands, preview
def sleeve(w, e, n=64, m=90, seed=1):
    """рукав: труба со складками от запястья к локтю"""
    rs = np.random.RandomState(seed); d = Vector((e - w).tolist()); L = d.length; d.normalize(); up = Vector((0, 0, 1)); a = d.cross(up).normalized(); b = d.cross(a); V_, F_ = [], []
    ph = rs.rand(9) * 6.28; 
    for i in range(m):
        t = i / (m - 1); s = t * L
        for j in range(n):
            q = 2 * math.pi * j / n; r = 3.15 + 1.5 * t ** .8; f = 0
            for k in range(6): fr = .55 + k * .28; f += math.sin(s * fr + ph[k] + math.sin(q * (1 + k % 3) + ph[k] * 2) * (1.1 + .3 * k)) * (.16 / (1 + k * .35))
            f = abs(f) ** .8 * (1 if f > 0 else -.6); r += f * (.35 + .65 * min(1, s / 5)) * .9
            if s < 1.0: r = r * (.93 + .07 * s)
            V_.append(Vector(w.tolist()) + d * (s - .2) + (a * math.cos(q) + b * math.sin(q)) * r)
    for i in range(m - 1):
        for j in range(n): k = (j + 1) % n; F_.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    me = bpy.data.meshes.new('s'); me.from_pydata(V_, [], F_); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); o = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(o); return o
COL = [((.10, .105, .115), .8), ((.17, .15, .13), .62), ((.05, .052, .058), .5), ((.5, .8, .06), .6), ((.075, .078, .085), .8), ((.16, .19, .17), .9)]
def mats():
    r = []
    for i, (c, ro) in enumerate(COL): m = bpy.data.materials.new(f'h{i}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*[x ** 1.6 for x in c], 1); b.inputs['Roughness'].default_value = ro; r.append(m)
    return r
def add(k, off=(0, 0, 0), M=None, res=.12):
    v, t, F, w, e = hands.build(k, res); z = hands.zones(F, v); me = bpy.data.meshes.new(k); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o)
    for m in M: me.materials.append(m)
    fz = z[t]; me.polygons.foreach_set('material_index', np.array([np.bincount(q).argmax() for q in fz], np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); o.location = off; s = sleeve(w, e, seed=len(k) + ord(k)); s.data.materials.append(M[5]); s.location = off; return o
if __name__ == '__main__':
    n, out = sys.argv[1:3]; reset(); g = guns.GUNS[n](); o = g.finish(); preview.setup(o); M = mats(); add('R', M=M)
    if g.hold == 'pistol': add('S', M=M); cam = (0, -34, g.sight[2] + 1.2); hip = ((-7.5, -30, 9.5), (1.5, 40, 0))
    else: add('C', (0, g.yL, 2.9 + getattr(g, 'dzL', 0)), M=M); cam = (0, -22, g.sight[2] + .6); hip = ((-8, -24, 12), (2, 60, -4))
    S = preview.shot; S(out + '_h1.jpg', cam, (0, 40, cam[2] - .6), 42); S(out + '_h2.jpg', *hip, 32); S(out + '_h3.jpg', (-60, 0, 12), (0, 6 if g.hold == 'pistol' else 14, -3), 60); S(out + '_h4.jpg', (50, 40, 14), (0, 6 if g.hold == 'pistol' else 14, -3), 55)
