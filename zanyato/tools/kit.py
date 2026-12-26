# Набор «кирпичиков» для сборки моделей в Blender (модуль bpy). Координаты — игровые: x вправо, y вверх, z к камере.
import bpy, bmesh, math, os, json, struct, base64
import numpy as np
from mathutils import Vector, Matrix, Euler

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)

G = lambda x, y, z: Vector((x, -z, y))     # игровые → Blender
MATS = {}
def mat(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; MATS[name] = m; return m

def finish(ob, color, m='plain', smooth=True, angle=40, emit=0.0):
    me = ob.data
    if 'Col' not in me.color_attributes: me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    c = lin(color) if isinstance(color, str) else color
    a = np.empty(len(me.loops) * 4, np.float32); a[0::4], a[1::4], a[2::4], a[3::4] = c[0], c[1], c[2], emit
    me.color_attributes['Col'].data.foreach_set('color', a)
    me.materials.clear(); me.materials.append(mat(m))
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    ob['mat'] = m
    if smooth: ob['sm'] = angle
    return ob

def new_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def bevel(bm, w, seg):
    if w > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)

def box(name, x0, z0, x1, z1, y0, y1, color, r=0.02, seg=2, m='plain', emit=0.0, taper=0.0, rot=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    cx, cz, cy = (x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2
    for v in bm.verts:
        k = 1 - taper * (v.co.z + 0.5)
        v.co = Vector((v.co.x * (x1 - x0) * k, v.co.y * (z1 - z0) * k, v.co.z * (y1 - y0)))
    lo = sorted((abs(x1 - x0), abs(z1 - z0), abs(y1 - y0)))
    if lo[1] < .13 and lo[2] < .4: seg = min(seg, 1)
    bevel(bm, min(r, lo[0] * .49), seg)
    ob = new_obj(name, bm); ob.location = G(cx, cy, cz); ob.rotation_euler[2] = rot
    return finish(ob, color, m, emit=emit)

def cyl(name, x, y0, z, r, h, color, r2=None, n=24, bev=0.012, seg=2, m='plain', emit=0.0, axis='y'):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bev > 0:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.75]
        bmesh.ops.bevel(bm, geom=ed, offset=min(bev, h * .45), segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    ob = new_obj(name, bm)
    if axis == 'y': ob.location = G(x, y0 + h / 2, z)
    elif axis == 'z': ob.location = G(x, y0, z); ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'x': ob.location = G(x, y0, z); ob.rotation_euler = (0, math.pi / 2, 0)
    return finish(ob, color, m, emit=emit)

def ball(name, x, y, z, r, color, sy=1.0, sx=1.0, sz=1.0, n=20, m='plain', emit=0.0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(8, n * 2 // 3), radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sz, v.co.z * sy))
    ob = new_obj(name, bm); ob.location = G(x, y, z); return finish(ob, color, m, emit=emit, angle=180)

def lathe(name, x, y, z, prof, color, n=28, m='plain', emit=0.0):
    """prof: [(r, y)…] снизу вверх"""
    bm = bmesh.new(); rings = []
    for r, h in prof:
        if r < 1e-5: rings.append([bm.verts.new((0, 0, h))]); continue
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = new_obj(name, bm); ob.location = G(x, y, z); return finish(ob, color, m, emit=emit, angle=50)

def tube(name, pts, r, color, n=10, m='plain', emit=0.0, closed=False, r2=None):
    """гладкая трубка по точкам (игровые координаты)"""
    P = [G(*p) for p in pts]; C = []
    k = 3 if closed or r < .01 else 4
    N = len(P)
    rng = range(N if closed else N - 1)
    for i in rng:
        p0, p1, p2, p3 = (P[(i - 1) % N] if closed or i > 0 else P[i]), P[i], P[(i + 1) % N], (P[(i + 2) % N] if closed or i + 2 < N else P[(i + 1) % N])
        for s in range(k):
            t = s / k; C.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: C.append(P[-1])
    bm = bmesh.new(); rings = []; up = Vector((0, 0, 1)); M = len(C); prev = None
    for i, c in enumerate(C):
        d = (C[(i + 1) % M] - C[i - 1]) if closed or 0 < i < M - 1 else (C[1] - C[0] if i == 0 else C[-1] - C[-2]); d.normalize()
        if prev is None: a = d.cross(up) if abs(d.dot(up)) < 0.95 else d.cross(Vector((1, 0, 0)))
        else: a = prev - d * prev.dot(d)
        a.normalize(); prev = a; b = d.cross(a); rr = r if r2 is None else r + (r2 - r) * i / (M - 1)
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n)) * rr) for j in range(n)])
    for i in range(M if closed else M - 1):
        a, b = rings[i], rings[(i + 1) % M]
        for j in range(n): q = (j + 1) % n; bm.faces.new((a[j], a[q], b[q], b[j]))
    if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = new_obj(name, bm); return finish(ob, color, m, emit=emit, angle=180)

def pillow(name, x, y, z, w, d, h, color, rot=(0, 0, 0), n=10, puff=1.0, m='plain'):
    """подушка: пухлая, с поджатыми углами"""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=1)
    top = bm.verts[:]; 
    for v in top:
        u, t = v.co.x, v.co.y; e = max(0, (1 - u ** 4) * (1 - t ** 4)) ** 0.5; pinch = 1 - 0.09 * (u * u * t * t) + 0.0 * e
        v.co = Vector((u * w / 2 * (0.93 + 0.07 * (1 - t * t)) * pinch, t * d / 2 * (0.93 + 0.07 * (1 - u * u)) * pinch, h / 2 * e * puff))
    geo = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])
    for v in [g for g in geo['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.z *= -1
    for f in [g for g in geo['geom'] if isinstance(g, bmesh.types.BMFace)]: f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    ob = new_obj(name, bm); ob.location = G(x, y, z); ob.rotation_euler = (rot[0], -rot[2], rot[1]) if False else Euler((rot[0], rot[2], rot[1]))
    return finish(ob, color, m, angle=180)

def quad(name, pts, color, m, uv=((0, 0), (1, 0), (1, 1), (0, 1)), emit=0.0):
    """плоский прямоугольник: 4 точки против часовой, если смотреть на лицо"""
    bm = bmesh.new(); vs = [bm.verts.new(G(*p)) for p in pts]; bm.faces.new(vs); l = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp, t in zip(f.loops, uv): lp[l].uv = t
    ob = new_obj(name, bm); ob['keepuv'] = 1; return finish(ob, color, m, smooth=False, emit=emit)

def parent_rot(obs, x, z, ang, y=0):
    """повернуть группу вокруг вертикали в точке (x,z)"""
    c = G(x, y, z); R = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-c)
    bpy.context.view_layer.update()
    for o in obs: o.matrix_world = R @ o.matrix_world

def world_uv(ob, scale=1.0):
    """развёртка «коробкой» по мировым координатам — для плитки, паркета, обоев"""
    me = ob.data; uv = me.uv_layers['UVMap'].data; M = ob.matrix_world; N = M.to_3x3()
    for p in me.polygons:
        n = N @ p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = M @ me.vertices[me.loops[li].vertex_index].co
            u = (c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.x, c.y)
            uv[li].uv = (u[0] / scale, u[1] / scale)

def apply_all(obs):
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    for o in obs:
        me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        if 'sm' in o:
            me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); a = math.radians(o['sm'])
            if o['sm'] < 179:
                bm = bmesh.new(); bm.from_mesh(me)
                for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > a)
                bm.to_mesh(me); bm.free()

def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; return o

def pack_mesh(ob, uv2=None):
    """меш → плоские массивы с индексами (в игровых координатах), отдельно по материалам"""
    me = ob.data; me.calc_loop_triangles()
    nl = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    no = np.array([c.vector for c in me.corner_normals], np.float32) if nl else np.zeros((0, 3), np.float32)
    col = np.empty(nl * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', col); col = col.reshape(-1, 4)
    uv = np.empty(nl * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    u2 = None
    if uv2: u2 = np.empty(nl * 2, np.float32); me.uv_layers[uv2].data.foreach_get('uv', u2); u2 = u2.reshape(-1, 2)
    nt = len(me.loop_triangles); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm); tl = tl.reshape(-1, 3)
    out = {}
    for mi, m in enumerate(me.materials):
        T = tl[tm == mi]
        if not len(T): continue
        L = T.reshape(-1); p = co[vi[L]]; P = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); n = no[L]; Nn = np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1)
        cols = [np.round(P, 4), np.round(Nn, 2), np.round(col[L], 3), np.round(uv[L], 4)]
        if u2 is not None: cols.append(np.round(u2[L], 5))
        K = np.concatenate(cols, 1).astype(np.float32); q, inv = np.unique(K, axis=0, return_inverse=True); out[m.name] = (q, inv.reshape(-1).astype(np.uint32))
    return out
