# Общее для всех карт: мебель и мелочи, материалы, свет, предпросмотр, запекание. Карта — tools/build_<имя>.py
import sys, os, math, random, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
TEX = 'build/tex'; CAP = '#fff1d8'; rnd = random.Random(5); sc = None; LIGHTS = []; DEC = {}
def begin(decal):
    global sc
    reset(); kit.MATS.clear(); sc = bpy.context.scene; DEC.clear(); DEC.update(json.load(open(f'{TEX}/{decal}.json'))); DEC['mat'] = decal
def duv(n):
    x, y, w, h = DEC['reg'][n]; e = 1.5; W, H = DEC['w'], DEC['h']; a, b, c, d = (x + e) / W, (x + w - e) / W, 1 - (y + h - e) / H, 1 - (y + e) / H; return ((a, c), (b, c), (b, d), (a, d))
def pic(n, pts, reg, emit=0.0, col='#ffffff', turn=0): u = duv(reg); return quad(n, pts, col, DEC['mat'], u[turn:] + u[:turn], emit=emit)
def lay(reg, x0, z0, x1, z1, y=.006, turn=0): return pic(reg, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], reg, turn=turn)                       # на полу
def hang(reg, x0, x1, y0, y1, z, emit=0.0): return pic(reg, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], reg, emit)                        # на задней стене
def hangside(reg, x, z0, z1, y0, y1, sx, emit=0.0): return pic(reg, [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)] if sx < 0 else [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], reg, emit)   # sx<0 — левая стена, лицом вправо
def floor(n, x0, z0, x1, z1, m, sc_, col='#ffffff', y=0.0): o = quad(n, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], col, m); world_uv(o, sc_); return o
def wall(n, x0, z0, x1, z1, h, col, m='plain', y0=0.0, sc_=1.12):
    o = box(n, x0, z0, x1, z1, y0, h, col, 0, 0, m)
    if m != 'plain': world_uv(o, sc_)
    return o
def slope(n, x0, x1, prof, col, cap=CAP, e=.03, h=.05):
    """стена вбок: сзади высокая, к камере ниже. prof: [(z,y)…] от задней к передней"""
    P = [(prof[0][0], 0), (prof[-1][0], 0)] + prof[::-1]; bm = bmesh.new(); a = [bm.verts.new(G(x0, y, z)) for z, y in P]; b = [bm.verts.new(G(x1, y, z)) for z, y in P]; bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(P)): j = (i + 1) % len(P); bm.faces.new((a[j], a[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj(n, bm), col, smooth=False)
    if cap:
        bm = bmesh.new(); L = [[bm.verts.new(G(x0 - e, y, z)), bm.verts.new(G(x1 + e, y, z)), bm.verts.new(G(x1 + e, y + h, z)), bm.verts.new(G(x0 - e, y + h, z))] for z, y in prof]
        for p, q in zip(L, L[1:]):
            for i in range(4): j = (i + 1) % 4; bm.faces.new((p[i], p[j], q[j], q[i]))
        bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj(n + 'c', bm), cap, smooth=False)
# ---------- мелочи
def teapot(x, y, z, s, col, ang=0):
    L = [lathe('tp', x, y, z, [(0, 0), (.07 * s, 0), (.115 * s, .05 * s), (.12 * s, .1 * s), (.085 * s, .155 * s), (.045 * s, .17 * s), (.03 * s, .185 * s), (.022 * s, .21 * s), (0, .215 * s)], col, 20), tube('ts', [(x + .1 * s, y + .06 * s, z), (x + .17 * s, y + .1 * s, z), (x + .2 * s, y + .17 * s, z)], .024 * s, col, 8, r2=.013 * s), tube('th', [(x - .1 * s, y + .13 * s, z), (x - .18 * s, y + .14 * s, z), (x - .18 * s, y + .06 * s, z), (x - .1 * s, y + .045 * s, z)], .012 * s, col, 8)]; parent_rot(L, x, z, ang)
def bowl(x, y, z, r, col, tea='#8a4a1c'): lathe('bw', x, y, z, [(0, 0), (r * .5, 0), (r * .55, .012), (r * .95, .05), (r, .062), (r * .93, .062), (r * .5, .02)], col, 18); cyl('tea', x, y + .044, z, r * .84, .004, tea, n=18, bev=0)
def glass(x, y, z, s=1.0): # чай в подстаканнике
    lathe('hl', x, y, z, [(0, 0), (.036 * s, 0), (.04 * s, .006), (.041 * s, .055 * s), (.038 * s, .055 * s)], '#d9a441', 14); cyl('tea', x, y + .02 * s, z, .034 * s, .062 * s, '#c4641c', n=14, bev=0); tube('hh', [(x + .04 * s, y + .045 * s, z), (x + .065 * s, y + .04 * s, z), (x + .04 * s, y + .012 * s, z)], .005 * s, '#d9a441', 5)
def bread(x, y, z, r): lathe('br', x, y, z, [(0, 0), (r * .9, 0), (r, .02), (r * .94, .036), (r * .6, .02), (0, .016)], '#d99a4e', 22); [ball('sd', x + r * .5 * math.cos(a), y + .022, z + r * .5 * math.sin(a), .008, '#f7e2b8', n=6) for a in (0, 1, 2.2, 3.3, 4.4, 5.4)]
def shoe(x, y, z, col, sole='#ffffff', a=0): L = [box('ss', x - .045, z - .13, x + .045, z + .13, y, y + .03, sole, .014, 2), box('su', x - .04, z - .12, x + .04, z + .11, y + .025, y + .085, col, .03, 3), box('sh', x - .036, z - .12, x + .036, z - .02, y + .06, y + .125, col, .022, 2)]; parent_rot(L, x, z, a)
LEAF = 6
def leaf(x, y, z, L, w, ang, el, col):
    bm = bmesh.new(); n = LEAF; A = []
    for i in range(n + 1):
        t = i / n; e = el - t * 1.25; W = w * math.sin(math.pi * min(1, t * .93 + .07)) ** .8; p = Vector((0, 0, 0)) if i == 0 else A[-1][3] + Vector((math.cos(e), 0, math.sin(e))) * (L / n)
        up = Vector((-math.sin(e), 0, math.cos(e))); A.append((bm.verts.new(p + Vector((0, W, 0)) + up * W * .3), bm.verts.new(p), bm.verts.new(p + Vector((0, -W, 0)) + up * W * .3), p.copy()))
    for a, b in zip(A, A[1:]): bm.faces.new((a[0], a[1], b[1], b[0])); bm.faces.new((a[1], a[2], b[2], b[1]))
    g = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); [f.normal_flip() for f in g['geom'] if isinstance(f, bmesh.types.BMFace)]; [setattr(v, 'co', v.co - Vector((0, 0, .003))) for v in g['geom'] if isinstance(v, bmesh.types.BMVert)]
    ob = new_obj('lf', bm); ob.location = G(x, y, z); ob.rotation_euler[2] = ang; finish(ob, col, angle=180)
def plant(x, z, s=1.0, pot='#e8e0d2', n=15, seed=11):
    lathe('ptp', x, 0, z, [(0, 0), (.2 * s, 0), (.215 * s, .02), (.27 * s, .36 * s), (.285 * s, .38 * s), (.285 * s, .42 * s), (.25 * s, .42 * s), (.24 * s, .37 * s), (0, .36 * s)], pot, 22); cyl('psl', x, .345 * s, z, .235 * s, .02, '#4a3222', n=20, bev=0); r = random.Random(seed)
    for i in range(n): leaf(x, (.4 + i * .012) * s, z, (.62 + r.uniform(-.06, .16)) * s, .085 * s, i * 2.4, 1.35 - i * .06, r.choice(['#3f9a55', '#4fae63', '#348a4c', '#63bd6e']))
def toilet(sx, zb, seat='#ffb02e'):
    """унитаз спиной к стене z=zb"""
    k = zb + 4.5; box('tank', sx - .24, -4.46 + k, sx + .24, -4.2 + k, .42, .86, '#fbf7f2', .04, 3); box('tankl', sx - .26, -4.47 + k, sx + .26, -4.18 + k, .86, .91, '#fbf7f2', .02, 3); cyl('btn', sx, .91, -4.32 + k, .035, .014, '#c4ccd4', n=16, bev=.005); N = 28
    def rings(P, col, ang):
        bm = bmesh.new(); R = [[bm.verts.new(G(sx + math.cos(a) * w, y, zc + k + math.sin(a) * d * (1.0 if math.sin(a) > 0 else .85))) for a in [2 * math.pi * i / N for i in range(N)]] for y, w, d, zc in P]
        for a, b in zip(R, R[1:]):
            for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj('bowl', bm), col, angle=ang)
    rings([(0, .15, .2, -3.86), (.04, .15, .2, -3.86), (.16, .11, .17, -3.84), (.28, .15, .24, -3.79), (.37, .2, .32, -3.74), (.405, .205, .33, -3.735)], '#fbf7f2', 60); rings([(.405, .2085, .325, -3.735), (.415, .219, .342, -3.735), (.44, .219, .342, -3.735), (.452, .2085, .325, -3.735)], seat, 50)
def roll(x, y, z, r=.055, h=.1): cyl('tpr', x, y, z, r, h, '#fffdf8', n=16, bev=.012); cyl('tpc', x, y + h - .001, z, r * .38, .004, '#c9a47a', n=10, bev=0)
def sinkbowl(x, zb): k = zb + 4.5; lathe('ped', x, 0, -4.27 + k, [(.13, 0), (.1, .05), (.075, .3), (.1, .66)], '#fbf7f2', 18); lathe('bas', x, .62, -4.24 + k, [(0, 0), (.1, .01), (.22, .12), (.27, .19), (.275, .21), (.25, .21), (.18, .12), (0, .08)], '#fbf7f2', 26); tube('stp', [(x, .82, -4.43 + k), (x, .96, -4.43 + k), (x, .98, -4.36 + k), (x, .94, -4.3 + k)], .014, '#c4ccd4', 8)
def doorframe(D, trim='#fff4e2', sill='#d9a441'):
    x, z = D['x'], D['z']
    for a in (-.7, .62): box('jamb', x + a, z - .16, x + a + .08, z + .16, 0, 1.66, trim, .015, 2)
    box('lint', x - .76, z - .18, x + .76, z + .18, 1.62, 1.74, trim, .02, 2); box('thr', x - .62, z - .1, x + .62, z + .1, 0, .014, sill, .004, 1)
def loadmap(id): import subprocess; return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', f"import {{MAPS}} from '{os.getcwd()}/src/map.js'; console.log(JSON.stringify(MAPS['{id}']))"]))
# ---------- материалы Blender: такие же, как в игре
def setup_mats(state):
    for n, m in kit.MATS.items():
        nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); vc = nt.nodes.new('ShaderNodeAttribute'); vc.attribute_name = 'Col'; col = vc.outputs['Color']
        if n != 'plain':
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f'{TEX}/{n}.png'), check_existing=True); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; A = [i for i in mx.inputs if i.name == 'A' and i.type == 'RGBA'][0]; B = [i for i in mx.inputs if i.name == 'B' and i.type == 'RGBA'][0]; nt.links.new(t.outputs[0], A); nt.links.new(vc.outputs['Color'], B); col = [x for x in mx.outputs if x.type == 'RGBA'][0]
        nt.links.new(col, d.inputs[0]); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(col, e.inputs[0]); a = nt.nodes.new('ShaderNodeAddShader'); k = nt.nodes.new('ShaderNodeMath')
        if state == 'on': k.operation = 'ABSOLUTE'; nt.links.new(vc.outputs['Alpha'], k.inputs[0])
        else: k.operation = 'MAXIMUM'; q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = -1; nt.links.new(vc.outputs['Alpha'], q.inputs[0]); nt.links.new(q.outputs[0], k.inputs[0]); k.inputs[1].default_value = 0
        nt.links.new(k.outputs[0], e.inputs[1]); nt.links.new(d.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], o.inputs[0])
def light(kind, x, y, z, col, power, size=.3, target=None, size2=None):
    l = bpy.data.lights.new('l', kind); l.color = lin(col); l.energy = power; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = G(x, y, z); LIGHTS.append(o)
    if kind == 'AREA': l.shape = 'RECTANGLE' if size2 else 'DISK'; l.size = size; l.size_y = size2 or size
    elif kind == 'POINT': l.shadow_soft_size = size
    elif kind == 'SUN': l.angle = size
    if target: o.rotation_euler = (G(*target) - G(x, y, z)).to_track_quat('-Z', 'Y').to_euler()
def sky(col, k):
    for o in LIGHTS: bpy.data.objects.remove(o)
    LIGHTS.clear(); w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); wo = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], wo.inputs[0]); bg.inputs[0].default_value = (*lin(col), 1); bg.inputs[1].default_value = k
def camera(x, y, z, tx, ty, tz, fov):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = G(x, y, z); o.rotation_euler = (G(tx, ty, tz) - G(x, y, z)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); sc.camera = o
def render(f, w, h): sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = os.path.abspath(f); sc.render.image_settings.file_format = 'PNG'; sc.cycles.use_denoising = True; bpy.ops.render.render(write_still=True)
def run(id, lights, shots, cams=None):
    """режим из командной строки: preview [on,off] | close | bake [on,off]"""
    MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'; states = sys.argv[2].split(',') if len(sys.argv) > 2 else (['on', 'off'] if MODE == 'bake' else ['on']); RES = int(os.environ.get('RES', '2048')); SPP = int(os.environ.get('SPP', '32' if MODE == 'bake' else '20')); OUT = f'build/{id}'; os.makedirs(OUT, exist_ok=True)
    ALL = [o for o in sc.collection.objects if o.type == 'MESH']; apply_all(ALL); print('объектов', len(ALL), 'граней', sum(len(o.data.polygons) for o in ALL), flush=True)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 4; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'AUTO'; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    if MODE != 'bake':
        for s in states:
            setup_mats(s); lights(s)
            for i, (c, wh) in enumerate(shots if MODE == 'close' else shots[:1]): camera(*c); render(f'/tmp/work/{id}_{s}{i if i else ""}.png', *wh)
        return
    # отдельно то, чего камера никогда не увидит: оно только отбрасывает тени и отражает свет
    cams = [G(*c) for c in (cams or ((-11, 7, 9), (11, 7, 9), (0, 16, 13), (0, 5, 14), (-6, 12, 3), (6, 12, 3), (0, 2.6, 5), (0, 14, -1)))]; bpy.ops.object.select_all(action='DESELECT'); hid = []
    for o in ALL:
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); H = []; hidden = o.name.startswith('_')
        for f in bm.faces:
            c, n = f.calc_center_median(), f.normal
            if hidden or (abs(c.z) < .012 and n.z < -.5) or (o.name == 'slab' and n.z > .7) or not any((k - c).dot(n) > 0.02 * (k - c).length for k in cams): H.append(f.index)
        if H:
            h2 = o.copy(); h2.data = me.copy(); sc.collection.objects.link(h2); hs = set(H); b2 = bmesh.new(); b2.from_mesh(h2.data); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in hs], context='FACES'); b2.to_mesh(h2.data); b2.free(); hid.append(h2); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in H], context='FACES'); bm.to_mesh(me)
        bm.free()
    vis = [o for o in ALL if len(o.data.polygons)]; [bpy.data.objects.remove(o) for o in ALL if not len(o.data.polygons)]
    if hid: join(hid, 'hidden')
    F = join(vis, 'flat'); me = F.data; me.uv_layers.new(name='LM'); me.uv_layers.active = me.uv_layers['LM']; print('видимых граней', len(me.polygons), 'площадь', round(sum(p.area for p in me.polygons), 1), flush=True)
    bpy.ops.object.select_all(action='DESELECT'); F.select_set(True); bpy.context.view_layer.objects.active = F; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=1.6 / RES, shape_method='AABB' if len(me.polygons) > 60000 else 'CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); A = 0
    for p in me.polygons: q = uv[p.loop_start:p.loop_start + p.loop_total]; A += .5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1)))
    print('заполнение развёртки', round(A, 3), 'пикс/м', round(math.sqrt(A * RES * RES / sum(p.area for p in me.polygons)), 1), flush=True); me.uv_layers['UVMap'].active_render = True
    P = pack_mesh(F, 'LM'); np.savez_compressed(f'{OUT}/flat_mesh.npz', **{f'{k}__v': v[0] for k, v in P.items()}, **{f'{k}__i': v[1] for k, v in P.items()}); print({k: (v[0].shape, len(v[1]) // 3) for k, v in P.items()}, flush=True)
    for s in states:
        t = time.time(); setup_mats(s); lights(s); im = bpy.data.images.new('bk_' + s, RES, RES, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)
        for m in kit.MATS.values(): nt = m.node_tree; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn; tn.select = True; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'LM'; nt.links.new(u.outputs[0], tn.inputs[0])
        sc.cycles.use_denoising = False; bpy.ops.object.select_all(action='DESELECT'); F.select_set(True); bpy.context.view_layer.objects.active = F; me.uv_layers.active = me.uv_layers['LM']; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, target='IMAGE_TEXTURES')
        px = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(px); np.save(f'{OUT}/lm_{s}.npy', px.reshape(RES, RES, 4)); print(s, 'запечено за', round(time.time() - t), 'с', flush=True)
