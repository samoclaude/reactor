# Запекает карту (тень, потёртость, грязь) и упаковывает модели: python pack.py [berkut osa ... hands]
import sys, os, gzip, time; sys.path.insert(0, os.path.dirname(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from kit import *; import guns, hands, drones, cv2
from mathutils.bvhtree import BVHTree
SPEC = {'glow': 1, 'scr': 2, 'lens': 3, 'grip': 4}
def unwrap(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=R(62), island_margin=.0016, area_weight=.2, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.0018); bpy.ops.object.mode_set(mode='OBJECT')
def bake(o, name, N=1024, spp=40):
    s = bpy.context.scene; im = bpy.data.images.new('bk', N, N, float_buffer=True); m = bpy.data.materials.new('bk'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    def ao(d, inside=False): q = nt.nodes.new('ShaderNodeAmbientOcclusion'); q.samples = 8; q.inside = inside; q.inputs['Distance'].default_value = d; return q.outputs['AO']
    c = nt.nodes.new('ShaderNodeCombineColor'); L(ao(4.5), c.inputs[0]); L(ao(.15, True), c.inputs[1]); L(ao(.7), c.inputs[2]); e = nt.nodes.new('ShaderNodeEmission'); L(c.outputs[0], e.inputs[0]); u = nt.nodes.new('ShaderNodeOutputMaterial'); L(e.outputs[0], u.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t
    o.data.materials.clear(); o.data.materials.append(m); s.cycles.samples = spp; s.cycles.use_denoising = False; s.render.bake.margin = 6; s.render.bake.use_clear = True; bpy.ops.object.bake(type='EMIT')
    a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, :3]; a = np.clip(a, 0, 1); a[..., 1] = np.clip((1 - a[..., 1]) * 1.7 - .10, 0, 1); q = (a * 255).astype(np.uint8); q = cv2.bilateralFilter(q, 5, 34, 2.2); cv2.imwrite(f'{ROOT}/img/g_{name}.webp', q[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 86]); return q
def verts(me, uvl=None):
    """вершины с нормалями и uv, без повторов"""
    n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; no = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    uv = np.zeros((n, 2), np.float32)
    if uvl: u = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); uv = u.reshape(-1, 2)
    return co, no, uv
class Pack:
    def __init__(s): s.b = bytearray(); s.h = {}
    def add(s, name, co, no, uv, col, par):
        """co — см, оси Blender → three: (x, z, -y), в метрах"""
        co = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1) / 100; no = np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1); sc = 32000 / max(1e-6, np.abs(co).max()); key = np.concatenate([np.round(co * sc).astype(np.int32), np.round(no * 100).astype(np.int32), np.round(uv * 16383).astype(np.int32), col.astype(np.int32), par.astype(np.int32)], 1)
        uq, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); tri = inv.reshape(-1, 3); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
        order = np.full(len(uq), -1, np.int64); seen = tri.reshape(-1); _, first = np.unique(seen, return_index=True); od = seen[np.sort(first)]; order[od] = np.arange(len(od)); tri = order[tri]; ix = ix[od]; n = len(ix)
        P = np.round(co[ix] * sc).astype(np.int16); N = np.clip(np.round(no[ix] * 127), -127, 127).astype(np.int8); U = np.clip(np.round(uv[ix] * 65535), 0, 65535).astype(np.uint16); big = n > 65535
        def put(a, d=False):
            if d: a = np.diff(a.astype(np.int32), axis=0, prepend=0).astype(np.int16)
            s.b.extend(a.T.tobytes())          # по столбцам: так лучше сжимается
        s.h[name] = {'o': len(s.b), 'n': n, 'i': int(tri.size), 's': float(sc), 'big': big}; put(P, True); put(N); put(U.view(np.int16), True); put(col[ix].astype(np.uint8)); put(par[ix].astype(np.uint8)); t = tri.reshape(-1).astype(np.int64); dd = np.diff(t, prepend=0); s.b.extend(dd.astype(np.int32 if big else np.int32).tobytes()); return n, len(tri)
    def save(s, f, meta):
        h = json.dumps({'m': s.h, **meta}, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); raw = struct.pack('<I', len(h)) + h + bytes(s.b); z = gzip.compress(raw, 9, mtime=0); open(f, 'wb').write(z); print(os.path.basename(f), len(raw) // 1024, '→', len(z) // 1024, 'КБ')
def gun(name, N=1024):
    t0 = time.time(); reset(); g = guns.GUNS[name](); o = g.finish(); unwrap(o); bake(o, name, N); me = o.data; co, no, uv = verts(me, True); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1); nf = len(me.polygons); mid = np.empty(nf, np.int32); gid = np.empty(nf, np.int32); me.attributes['mid'].data.foreach_get('value', mid); me.attributes['gid'].data.foreach_get('value', gid)
    M = list(MATS.values()); K = list(MATS); col = np.array([[*[c * 255 for c in m[0]], m[1] * 255] for m in M])[mid].repeat(3, 0); par = np.array([[m[2] * 255, m[3] * 255, SPEC.get(k, 0) * 40, 0] for k, m in zip(K, M)])[mid].repeat(3, 0); par[:, 3] = gid.repeat(3); p = Pack(); grp = gid.repeat(3)
    # экран: свои uv 0..1
    for i, k in enumerate(g.G):
        q = grp == i
        if not q.any(): continue
        U = uv[q]
        if k == 'scr' or (g.scr[6] == k and k != 'body'):
            x0, y0, z0, w, h, tl, _ = g.scr; sq = par[q][:, 2] == 80; c = co[q]; dz = (c[:, 2] - z0) * math.cos(R(tl)) - (c[:, 1] - y0) * math.sin(R(tl)); U = U.copy(); U[sq] = np.stack([(c[sq, 0] - x0) / w + .5, .5 - dz[sq] / h], 1).clip(0, 1)
        r = p.add(k, co[q], no[q], U, col[q], par[q]); print('  ', k, r)
    xf = lambda v: [round(v[0] / 100, 5), round(v[2] / 100, 5), round(-v[1] / 100, 5)]
    p.save(f'{ROOT}/data/g_{name}.gz', {'muzzle': xf(g.muzzle), 'eject': xf(g.eject), 'sight': round(g.sight[2] / 100, 5), 'hold': g.hold, 'left': xf((0, getattr(g, 'yL', 0), 2.9 + getattr(g, 'dzL', 0))) if g.hold == 'clamp' else [0, 0, 0], 'trig': xf(g.piv['trig']), 'scr': g.scr[6]}); print(name, round(time.time() - t0), 'с')
def drone(name, N=1024):
    t0 = time.time(); reset(); g = drones.DRONES[name](); o = g.finish(); unwrap(o); bake(o, name, N); me = o.data; co, no, uv = verts(me, True); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1); nf = len(me.polygons); mid = np.empty(nf, np.int32); gid = np.empty(nf, np.int32); me.attributes['mid'].data.foreach_get('value', mid); me.attributes['gid'].data.foreach_get('value', gid)
    M = list(MATS.values()); K = list(MATS); col = np.array([[*[c * 255 for c in m[0]], m[1] * 255] for m in M])[mid].repeat(3, 0); par = np.array([[m[2] * 255, m[3] * 255, SPEC.get(k, 0) * 40, 0] for k, m in zip(K, M)])[mid].repeat(3, 0); p = Pack(); grp = gid.repeat(3)
    for i, k in enumerate(g.G):
        q = grp == i
        if q.any(): print('  ', k, p.add(k, co[q] - (np.array(g.rc, np.float32) if k == 'mag' else 0), no[q], uv[q], col[q], par[q]))
    xf = lambda v: [round(v[0] / 100, 5), round(v[2] / 100, 5), round(-v[1] / 100, 5)]
    p.save(f'{ROOT}/data/g_{name}.gz', {'rots': [[*xf(r), r[3]] for r in g.rots], 'eye': [*xf(g.eye), g.eye[3] / 100], 'mz': [xf(m) for m in g.mz], 'size': g.size / 100}); print(name, round(time.time() - t0), 'с')
def blade(name, N=1024):
    t0 = time.time(); reset(); g = guns.EXTRA[name](); o = g.finish(); unwrap(o); bake(o, name, N); me = o.data; co, no, uv = verts(me, True); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1); nf = len(me.polygons); mid = np.empty(nf, np.int32); me.attributes['mid'].data.foreach_get('value', mid); M = list(MATS.values()); K = list(MATS); col = np.array([[*[c * 255 for c in m[0]], m[1] * 255] for m in M])[mid].repeat(3, 0); par = np.array([[m[2] * 255, m[3] * 255, SPEC.get(k, 0) * 40, 0] for k, m in zip(K, M)])[mid].repeat(3, 0); p = Pack(); print('  ', p.add('body', co, no, uv, col, par)); p.save(f'{ROOT}/data/g_{name}.gz', {}); print(name, round(time.time() - t0), 'с')
def sleeve(w, e, n=48, m=84, seed=1):
    rs = np.random.RandomState(seed); d = (e - w).astype(float); L = np.linalg.norm(d); d /= L; a = np.cross(d, [0, 0, 1]); a /= np.linalg.norm(a); b = np.cross(d, a); ph = rs.rand(9) * 6.28; V_ = []
    for i in range(m):
        t = i / (m - 1); s = t * L
        for j in range(n):
            q = 2 * math.pi * j / n; r = 3.12 + 1.55 * t ** .8; f = sum(math.sin(s * (.55 + k * .28) + ph[k] + math.sin(q * (1 + k % 3) + ph[k] * 2) * (1.1 + .3 * k)) * (.16 / (1 + k * .35)) for k in range(6)); f = abs(f) ** .8 * (1 if f > 0 else -.6); r += f * (.45 + .55 * min(1, s / 4)) * 1.55 + .13 * math.exp(-s / 7) * math.sin(s * 2.5 + 1.1 * math.sin(q + ph[7]) + .6 * math.sin(3 * q + ph[8])); r *= (.90 + .10 * min(1, s / .8)); V_.append(w + d * (s - .2) + (a * math.cos(q) + b * math.sin(q)) * r)
    V_ = np.array(V_); F = np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); c = V_[F].mean(1); nn = np.cross(V_[F[:, 1]] - V_[F[:, 0]], V_[F[:, 2]] - V_[F[:, 0]]); ax = w + d * ((c - w) @ d)[:, None]
    if (nn * (c - ax)).sum() < 0: F = F[:, ::-1]
    N = np.zeros_like(V_); nn = np.cross(V_[F[:, 1]] - V_[F[:, 0]], V_[F[:, 2]] - V_[F[:, 0]])
    for k in range(3): np.add.at(N, F[:, k], nn)
    return V_, F, N / np.linalg.norm(N, axis=1, keepdims=True)
def occl(P, N, trees, rays=56, dist=7):
    rs = np.random.RandomState(3); D = rs.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); out = np.empty(len(P))
    for i in range(len(P)):
        n = N[i]; h = 0; p = Vector((P[i] + n * .06).tolist()); w = 0
        for d in D:
            q = d + n * 1.02; q /= np.linalg.norm(q) + 1e-9; w += 1; v = Vector(q.tolist())
            for t in trees:
                r = t.ray_cast(p, v, dist)
                if r[0] is not None: h += 1 - (r[3] / dist) ** 1.5 * .8; break
        out[i] = 1 - h / w
    return out
def simplify(v, f, ratio):
    me = bpy.data.meshes.new('h'); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; t = o.modifiers.new('t', 'TRIANGULATE'); dg = bpy.context.evaluated_depsgraph_get(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V_ = np.array([x.co for x in q.vertices], np.float32); F = np.array([x.vertices for x in q.polygons]); bpy.data.objects.remove(o); return V_, F
def hand_all():
    t0 = time.time(); p = Pack(); meta = {'wrist': {}, 'elbow': {}}
    H = {k: hands.build(k, .115) for k in hands.POSES}
    for k in H:
        reset(); v, f, F, w, e = H[k]; v, f = simplify(v, f, .115); eps = .05; g = np.stack([F((v + np.eye(3, dtype=np.float32)[i] * eps)[None])[0][0] - F((v - np.eye(3, dtype=np.float32)[i] * eps)[None])[0][0] for i in range(3)], 1); N = g / np.linalg.norm(g, axis=1, keepdims=True); z = hands.zones(F, v); sv, sf, sn = sleeve(w, e, seed={'R': 5, 'S': 9, 'C': 14}[k]); P = np.concatenate([v, sv]); NN = np.concatenate([N, sn]); T_ = np.concatenate([f, sf + len(v)]); Z = np.concatenate([z, np.full(len(sv), 5)])
        tr = [BVHTree.FromPolygons(P.tolist(), T_.tolist())]; off = np.zeros(3)
        if k in 'RS': g_ = guns.Gun('x'); guns.grip(g_); guns.guard(g_); g_.box(-1.4, 1.4, -1.5, 19, -.9, 4.2); o_ = g_.finish(); q = o_.data; tr.append(BVHTree.FromPolygons([x.co for x in q.vertices], [x.vertices for x in q.polygons]))
        if k == 'R': pass
        if k == 'S': r = H['R']; tr.append(BVHTree.FromPolygons(r[0].tolist(), r[1].tolist()))
        if k == 'C': g_ = guns.Gun('x'); guns.hguard(g_, -9, 12, z=0, slots=False); q = g_.finish().data; tr.append(BVHTree.FromPolygons([x.co for x in q.vertices], [x.vertices for x in q.polygons]))
        A = occl(P, NN, tr); print(k, len(P), 'вершин, тень', A.min().round(2), A.mean().round(2), np.bincount(Z))
        ZC = np.array([[.105, .110, .122, .80], [.20, .175, .15, .62], [.050, .052, .058, .46], [.8, .8, .8, .60], [.078, .081, .090, .82], [.155, .17, .165, .93]]) * 255; ZP = np.array([[0, 0], [0, 0], [0, 0], [0, 191], [0, 0], [0, 90]]); col = ZC[Z]; par = np.stack([ZP[Z][:, 0], ZP[Z][:, 1], np.array([200, 220, 100, 180, 180, 240])[Z], np.clip(A, 0, 1) * 255], 1)
        # гладим раскраску по соседям, чтобы граница не была пилой
        for _ in range(1):
            S = np.zeros((len(P), 8)); c = np.zeros(len(P)); B = np.concatenate([col, par], 1)
            for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(S, T_[:, a], B[T_[:, b]]); np.add.at(c, T_[:, a], 1)
            B2 = B * .6 + S / np.maximum(c, 1)[:, None] * .4; keep = np.array([2, 4, 5, 6]); col[:, :4] = B2[:, :4]; par[:, 1] = B2[:, 5]; par[:, 3] = B2[:, 7]
        q = T_.reshape(-1); r = p.add(k, P[q], NN[q], np.zeros((len(q), 2)), np.round(col[q]), np.round(par[q])); print('  ', r); xf = lambda v: [round(float(v[0]) / 100, 4), round(float(v[2]) / 100, 4), round(float(-v[1]) / 100, 4)]; meta['wrist'][k] = xf(w); meta['elbow'][k] = xf(e)
    p.save(f'{ROOT}/data/hands.gz', meta); print('руки', round(time.time() - t0), 'с')
if __name__ == '__main__':
    for n in sys.argv[1:] or [*guns.GUNS, 'hands']: hand_all() if n == 'hands' else drone(n) if n in drones.DRONES else blade(n) if n in guns.EXTRA else gun(n)
