# Подвижные модели по частям: сборка, затенение в углах, запись, предпросмотр
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
reset(); sc = bpy.context.scene; PARTS = {}; CUR = {'before': set()}
def begin(): CUR['before'] = set(o.name for o in sc.collection.objects)
def part(name, pivot=(0, 0, 0), asm='x'): obs = [o for o in sc.collection.objects if o.name not in CUR['before'] and o.type == 'MESH']; apply_all(obs); ob = join(obs, name) if len(obs) > 1 else obs[0]; ob.name = name; PARTS[name] = (ob, pivot, asm); begin(); return ob
def R(ob, r): a = ob.data.color_attributes['Col'].data; v = np.empty(len(a) * 4, np.float32); a.foreach_get('color', v); v[3::4] = r; a.foreach_set('color', v); return ob
def blob(name, x, y, z, rx, ry, rz, col, n=22, r=.85): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(8, n * 2 // 3), radius=1); [setattr(v, 'co', Vector((v.co.x * rx, v.co.y * rz, v.co.z * ry))) for v in bm.verts]; ob = new_obj(name, bm); ob.location = G(x, y, z); return R(finish(ob, col, angle=180), r)
def elathe(name, x, y, z, prof, col, sx=1, sz=1, n=26, r=.85, ang=60): ob = lathe(name, x, y, z, prof, col, n); [setattr(v, 'co', Vector((v.co.x * sx, v.co.y * sz, v.co.z))) for v in ob.data.vertices]; ob['sm'] = ang; return R(ob, r)
def limb(name, a, b, r0, r1, col, n=14, r=.85):
    A, B = G(*a), G(*b); d = B - A; L = d.length; bm = bmesh.new(); rings = []; K = 5; prof = [(-r0 * math.cos(i / K * math.pi / 2), r0 * math.sin(i / K * math.pi / 2)) for i in range(K + 1)] + [(L + r1 * math.sin(i / K * math.pi / 2), r1 * math.cos(i / K * math.pi / 2)) for i in range(K + 1)]
    for h, q in prof: rings.append([bm.verts.new((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), h)) for i in range(n)] if q > 1e-4 else [bm.verts.new((0, 0, h))])
    for p, q in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(p) == 1: bm.faces.new((p[0], q[j], q[i]))
            elif len(q) == 1: bm.faces.new((p[i], p[j], q[0]))
            else: bm.faces.new((p[i], p[j], q[j], q[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = new_obj(name, bm); ob.location = A; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y'); return R(finish(ob, col, angle=180), r)
def tb(name, pts, r, col, n=8, rough=.8, **k): return R(tube(name, pts, r, col, n, **k), rough)
def bx(*a, rough=.8, **k): return R(box(*a, **k), rough)
def cy(*a, rough=.8, **k): return R(cyl(*a, **k), rough)
def paint(ob, f):
    """цвет по точкам: f(x, y, z) → '#rrggbb' или None"""
    me = ob.data; ca = me.color_attributes['Col'].data; C = np.empty(len(ca) * 4, np.float32); ca.foreach_get('color', C); C = C.reshape(-1, 4); mw = ob.matrix_world.copy(); bpy.context.view_layer.update(); mw = ob.matrix_world
    for l in me.loops:
        p = mw @ me.vertices[l.vertex_index].co; c = f(p.x, p.z, -p.y)
        if c: C[l.index, :3] = lin(c)[:3]
    ca.foreach_set('color', C.reshape(-1)); return ob
def finish_parts(out_npz, groups, shots, hide=()):
    """groups: какие сборки затеняют друг друга; shots: предпросмотр"""
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.light_settings.distance = .22
    for a in sorted(set(v[2] for v in PARTS.values())):
        mine = [v[0] for v in PARTS.values() if v[2] == a]; grp = [v[0] for v in PARTS.values() if v[2] in groups.get(a, (a,))]
        for v in PARTS.values(): v[0].hide_render = v[0] not in grp
        for o in mine:
            ca = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = ca
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            n = len(o.data.loops); A = np.empty(n * 4, np.float32); o.data.color_attributes['AO'].data.foreach_get('color', A); C = np.empty(n * 4, np.float32); o.data.color_attributes['Col'].data.foreach_get('color', C); A = A.reshape(-1, 4)[:, :3].mean(1); vi = np.empty(n, np.int32); o.data.loops.foreach_get('vertex_index', vi); s = np.bincount(vi, A); c = np.bincount(vi); A = (s / np.maximum(c, 1))[vi]
            k = .42 + .58 * np.clip(A * 1.1, 0, 1); C = C.reshape(-1, 4); C[:, :3] *= k[:, None] ** np.array([.8, 1.0, 1.05])[None]; o.data.color_attributes['Col'].data.foreach_set('color', C.reshape(-1))
    out = {}; tot = 0
    for n, (o, pv, a) in PARTS.items(): (q, ix), = pack_mesh(o).values(); q = q.copy(); q[:, 0] -= pv[0]; q[:, 1] -= pv[1]; q[:, 2] -= pv[2]; out[n + '__v'] = q; out[n + '__i'] = ix; out[n + '__p'] = np.array(pv, np.float32); tot += len(ix) // 3
    np.savez_compressed(out_npz, **out); print('частей', len(PARTS), 'треугольников', tot, {n: len(out[n + '__i']) // 3 for n in PARTS})
    if len(sys.argv) < 2: return
    m = kit.MATS['plain']; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfPrincipled'); vc = nt.nodes.new('ShaderNodeAttribute'); vc.attribute_name = 'Col'; nt.links.new(vc.outputs['Color'], d.inputs['Base Color']); nt.links.new(vc.outputs['Alpha'], d.inputs['Roughness']); nt.links.new(d.outputs[0], o.inputs[0])
    fl = bmesh.new(); bmesh.ops.create_grid(fl, x_segments=1, y_segments=1, size=12); finish(new_obj('fl', fl), '#8a86a6', smooth=False); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .8, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.lights.new('l', 'AREA'); l.energy = 260; l.size = 2; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = G(-1, 4, 3.5); lo.rotation_euler = (G(1, 0, 0) - G(-1, 4, 3.5)).to_track_quat('-Z', 'Y').to_euler(); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.cycles.use_denoising = True; sc.cycles.samples = 24; base = {n: v[0].location.copy() for n, v in PARTS.items()}
    for nm, place, p, t, fv, wh in shots:
        for n, v in PARTS.items():
            q = place.get(v[2]); v[0].hide_render = q is None or n in hide
            if q: v[0].location = base[n] + G(q[0], q[1] if len(q) > 2 else 0, q[-1])
        co.location = G(*p); co.rotation_euler = (G(*t) - G(*p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fv); sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.filepath = f'/tmp/work/p2_{nm}.png'; bpy.ops.render.render(write_still=True)
