# Набор для сборки оружия в Blender: профили, трубы, планки, вырезы, запекание, упаковка. Единицы — сантиметры.
# Оси при сборке: X вправо, Y вперёд (куда стреляем), Z вверх. Ноль — выемка рукояти, куда ложится ладонь.
import bpy, bmesh, math, json, struct, os, numpy as np
from mathutils import Vector, Matrix
R = math.radians
MATS = {  # цвет (sRGB), шероховатость, металл, доля покраски
  'steel':  ((.30, .31, .33), .34, 1.0, 0), 'dark':   ((.105, .11, .12), .42, 1.0, 0), 'black': ((.055, .057, .062), .55, .6, 0),
  'poly':   ((.085, .088, .095), .72, 0, 0), 'grip':  ((.060, .062, .066), .86, 0, 0), 'rub':   ((.045, .046, .05), .92, 0, 0),
  'paint':  ((.62, .62, .62), .46, .15, 1), 'paint2': ((.30, .30, .30), .50, .15, .5), 'acc':  ((.8, .8, .8), .40, .1, .75),
  'brass':  ((.80, .58, .28), .30, 1.0, 0), 'chrome': ((.72, .73, .75), .16, 1.0, 0), 'glow': ((1, 1, 1), .4, 0, .25), 'lens': ((.03, .035, .05), .06, 0, 0), 'scr': ((0, 0, 0), .2, 0, 0),
}
MID = {k: i for i, k in enumerate(MATS)}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; return s
def rp(pts, r=0, n=5):
    """скругляет углы ломаной: точка (a, b) или (a, b, радиус)"""
    out = []; N = len(pts)
    for i, p in enumerate(pts):
        q = p[2] if len(p) > 2 else r; P = Vector(p[:2]); A = Vector(pts[i - 1][:2]); B = Vector(pts[(i + 1) % N][:2])
        if q <= 0: out.append(P.copy()); continue
        u, v = (A - P), (B - P); lu, lv = u.length, v.length; u.normalize(); v.normalize(); c = max(-1, min(1, u.dot(v))); an = math.acos(c)
        if an > R(176): out.append(P.copy()); continue
        d = min(q / math.tan(an / 2), lu * .49, lv * .49); q = d * math.tan(an / 2); bis = (u + v).normalized(); C = P + bis * (q / math.sin(an / 2)); s, e = P + u * d - C, P + v * d - C
        a0 = math.atan2(s.y, s.x); a1 = math.atan2(e.y, e.x); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1): t = a0 + da * k / n; out.append(C + Vector((math.cos(t), math.sin(t))) * q)
    return out
class Gun:
    def __init__(s, name): s.name = name; s.parts = []; s.n = 0; s.piv = {}
    def _new(s, me, mat, grp, bev, seg, ang=28):
        s.n += 1; o = bpy.data.objects.new(f'p{s.n}', me); bpy.context.scene.collection.objects.link(o); o['mat'] = mat; o['grp'] = grp; o['bev'] = bev; o['seg'] = seg; o['ang'] = ang; s.parts.append(o); return o
    def prof(s, pts, w, x=0, mat='dark', grp='body', bev=.09, seg=2, r=0, n=5, taper=None):
        """боковой профиль (y, z), вытянутый по ширине w; taper=(k верх, k низ) сужает"""
        P = rp(pts, r, n); bm = bmesh.new(); a = [bm.verts.new((x - w / 2, p.x, p.y)) for p in P]; b = [bm.verts.new((x + w / 2, p.x, p.y)) for p in P]; bm.faces.new(a); bm.faces.new(list(reversed(b)))
        for i in range(len(P)): j = (i + 1) % len(P); bm.faces.new((a[j], a[i], b[i], b[j]))
        if taper:
            zs = [p.y for p in P]; z0, z1 = min(zs), max(zs)
            for v in bm.verts: k = (v.co.z - z0) / (z1 - z0); f = taper[1] + (taper[0] - taper[1]) * k; v.co.x = x + (v.co.x - x) * f
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); return s._new(me, mat, grp, bev, seg)
    def sect(s, pts, y0, y1, mat='dark', grp='body', bev=.07, seg=2, r=0, n=4, end=None, x=0, z=0):
        """сечение (x, z), вытянутое вперёд от y0 до y1; end=(kx, kz) — сужение к переднему концу"""
        P = rp(pts, r, n); bm = bmesh.new(); e = end or (1, 1); a = [bm.verts.new((p.x + x, y0, p.y + z)) for p in P]; b = [bm.verts.new((p.x * e[0] + x, y1, p.y * e[1] + z)) for p in P]; bm.faces.new(a); bm.faces.new(list(reversed(b)))
        for i in range(len(P)): j = (i + 1) % len(P); bm.faces.new((a[j], a[i], b[i], b[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); return s._new(me, mat, grp, bev, seg)
    def box(s, x0, x1, y0, y1, z0, z1, **k): k.setdefault('bev', .06); return s.sect([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, **k)
    def lathe(s, prof, x=0, z=0, mat='dark', grp='body', bev=0, seg=1, n=28, axis='y', at=(0, 0, 0), ang=35):
        """тело вращения: prof = [(вдоль, радиус)...], замкнутый контур, если начинается и кончается не нулём — труба"""
        bm = bmesh.new(); rings = []
        for (t, r) in prof:
            if r <= 1e-5: rings.append([bm.verts.new((0, t, 0))]); continue
            rings.append([bm.verts.new((math.cos(2 * math.pi * i / n) * r, t, math.sin(2 * math.pi * i / n) * r)) for i in range(n)])
        closed = prof[0][1] > 1e-5 and prof[-1][1] > 1e-5; K = len(rings)
        for i in range(K if closed else K - 1):
            a, b = rings[i], rings[(i + 1) % K]
            for j in range(n):
                k = (j + 1) % n
                if len(a) == 1 and len(b) == 1: continue
                if len(a) == 1: bm.faces.new((a[0], b[j], b[k]))
                elif len(b) == 1: bm.faces.new((a[j], b[0], a[k]))
                else: bm.faces.new((a[j], b[j], b[k], a[k]))
        M = {'y': Matrix(), 'x': Matrix.Rotation(-math.pi / 2, 4, 'Z'), 'z': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]; bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(at) + Vector((x, 0, z))) @ M, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); return s._new(me, mat, grp, bev, seg, ang)
    def cyl(s, y0, y1, r, x=0, z=0, **k): c = k.pop('ch', .05); return s.lathe([(y0, 0), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, 0)], x, z, **k)
    def tube(s, y0, y1, r, ri, x=0, z=0, **k): c = k.pop('ch', .05); return s.lathe([(y0, ri + c), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, ri + c), (y1 - c, ri), (y0 + c, ri)], x, z, **k)
    def pin(s, x, y, z, r=.22, h=.08, side=0, mat='steel', grp='body', hexa=True):
        """винт или ось сбоку: side 1 справа, -1 слева, 0 с двух сторон"""
        for q in ((1, -1) if side == 0 else (side,)):
            pr = [(0, 0), (0, r), (h * .6, r), (h, r * .82), (h, r * .5), (h * .35, r * .46), (h * .35, 0)] if hexa else [(0, 0), (0, r), (h * .5, r), (h, r * .7), (h, 0)]
            o = s.lathe(pr, mat=mat, grp=grp, n=14, axis='x', bev=0); o.data.transform(Matrix.Scale(q, 4, (1, 0, 0))); o.data.transform(Matrix.Translation((x * q, y, z)))
            if q < 0: o.data.flip_normals()
    def rail(s, y0, y1, z, w=2.1, x=0, grp='body', mat='dark', down=False, side=0):
        """планка Пикатинни"""
        k = -1 if down else 1; P = [(-w * .38, 0), (w * .38, 0), (w * .38, .22), (w * .5, .36), (w * .5, .46), (w * .4, .62), (-w * .4, .62), (-w * .5, .46), (-w * .5, .36), (-w * .38, .22)]; tr = lambda o: o.data.transform(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.pi / 2 * side, 4, 'Y') @ (Matrix.Scale(-1, 4, (0, 0, 1)) if down else Matrix())) or (o.data.flip_normals() if down else None)
        o = s.sect([(p[0], p[1] if p[1] < .3 else .3) for p in P if p[1] <= .36], y0, y1, mat=mat, grp=grp, bev=.03, seg=1); tr(o); y = y0 + .1
        while y + .52 <= y1: o = s.sect(P, y, y + .52, mat=mat, grp=grp, bev=.03, seg=1); tr(o); y += 1.0
    def cut(s, o, c):
        """вырезает из o тело c (c удаляется)"""
        for q in (c if isinstance(c, (list, tuple)) else [c]):
            m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = q; m.solver = 'EXACT'; s._apply(o); s.parts.remove(q); bpy.data.objects.remove(q)
        return o
    def join(s, o, c):
        for q in (c if isinstance(c, (list, tuple)) else [c]):
            m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'UNION'; m.object = q; m.solver = 'EXACT'; s._apply(o); s.parts.remove(q); bpy.data.objects.remove(q)
        return o
    def _apply(s, o): dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    def move(s, o, M): o.data.transform(M); return o
    def mirror(s, o): me = o.data.copy(); me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals(); return s._new(me, o['mat'], o['grp'], o['bev'], o['seg'], o['ang'])
    def finish(s):
        """фаски, гладкие нормали, один меш с пометками"""
        for o in s.parts:
            if o['bev'] > 0: m = o.modifiers.new('v', 'BEVEL'); m.width = o['bev']; m.segments = int(o['seg']); m.limit_method = 'ANGLE'; m.angle_limit = R(o['ang']); m.harden_normals = False; m.use_clamp_overlap = True; m.miter_outer = 'MITER_ARC'
            t = o.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True; s._apply(o)
            me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); 
            for n_, v in (('mid', MID[o['mat']]), ('gid', s.gid(o['grp']))): a = me.attributes.new(n_, 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(me.polygons), v, np.int32))
        bpy.ops.object.select_all(action='DESELECT')
        for o in s.parts: o.select_set(True)
        bpy.context.view_layer.objects.active = s.parts[0]; bpy.ops.object.join(); o = s.o = bpy.context.view_layer.objects.active; o.name = s.name
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.set_sharpness_by_angle(angle=R(32)) if hasattr(bpy.ops.mesh, 'set_sharpness_by_angle') else None; bpy.ops.object.mode_set(mode='OBJECT')
        try: bpy.ops.object.shade_smooth_by_angle(angle=R(33))
        except Exception as e: print('smooth', e)
        # взвешенные нормали: плоскости остаются плоскими, скругляются только фаски
        m = o.modifiers.new('w', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.keep_sharp = True; m.weight = 80; s._apply(o); return o
    G = ['body', 'slide', 'mag', 'trig', 'pump', 'bolt', 'lens', 'scr', 'hammer', 'shell']
    def gid(s, g): return s.G.index(g)
