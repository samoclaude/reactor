# Герои, пылесос, ключ, предметы, кот, дверь — по частям, чтобы двигались. python tools/build_props.py [preview]
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from kit import *
reset(); sc = bpy.context.scene
PARTS = {}      # имя → (объект, опора, сборка)
CUR = {'asm': None, 'before': set()}
def begin(): CUR['before'] = set(o.name for o in sc.collection.objects)
def part(name, pivot=(0, 0, 0), asm='x', rough=.85, off=(0, 0, 0)):
    """всё, что добавлено после begin(), становится одной частью с опорой pivot"""
    obs = [o for o in sc.collection.objects if o.name not in CUR['before'] and o.type == 'MESH']; apply_all(obs); ob = join(obs, name) if len(obs) > 1 else obs[0]; ob.name = name
    me = ob.data
    PARTS[name] = (ob, pivot, asm, off); begin(); return ob
def R(ob, r):      # шероховатость в альфа-канал
    a = ob.data.color_attributes['Col'].data; v = np.empty(len(a) * 4, np.float32); a.foreach_get('color', v); v[3::4] = r; a.foreach_set('color', v); return ob
def blob(name, x, y, z, rx, ry, rz, col, n=22, r=.85): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(8, n * 2 // 3), radius=1); [setattr(v, 'co', Vector((v.co.x * rx, v.co.y * rz, v.co.z * ry))) for v in bm.verts]; ob = new_obj(name, bm); ob.location = G(x, y, z); return R(finish(ob, col, angle=180), r)
def elathe(name, x, y, z, prof, col, sx=1, sz=1, n=26, r=.85, ang=60):
    ob = lathe(name, x, y, z, prof, col, n); [setattr(v, 'co', Vector((v.co.x * sx, v.co.y * sz, v.co.z))) for v in ob.data.vertices]; ob['sm'] = ang; return R(ob, r)
def limb(name, a, b, r0, r1, col, n=14, r=.85, cap0=True):
    """конечность: капсула от a к b"""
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

SKIN, SKIN2, HAIR = '#f0b98c', '#e59f74', '#1f1a1c'
def human(pre, top, hem, pants, slip, slip2, accent):
    begin(); A = pre
    # туловище: худи
    elathe('t', 0, .40, 0, [(0, -.07), (.15, -.075), (.185, -.06), (.19, -.03), (.186, -.012), (.198, .0), (.208, .05), (.207, .14), (.2, .22), (.186, .29), (.158, .35), (.115, .395), (.085, .41), (0, .415)], top, 1.0, .84, 28)
    elathe('hm', 0, .40, 0, [(.186, -.066), (.194, -.06), (.197, -.035), (.193, -.012), (.186, -.008)], hem, 1.0, .84, 28)
    # карман-кенгуру
    bm = bmesh.new(); N = 8; rows = []
    for j in range(5):
        v = j / 4; y = .425 + v * .115; w = .125 - (.05 * max(0, v - .35) / .65); row = []
        for i in range(N + 1): u = i / N * 2 - 1; x = u * w; zz = .84 * math.sqrt(max(0, .208 ** 2 - x * x)) + .013 * (1 - max(abs(u) ** 6, abs(v * 2 - 1) ** 6)); row.append(bm.verts.new(G(x, y, zz)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(N): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    R(finish(new_obj('pk', bm), accent if pre == 'a' else hem, angle=180), .85)
    for k in (-1, 1): tb('st', [(k * .045, .775, .115), (k * .05, .72, .158), (k * .047, .655, .178)], .0075, '#fff4e2', 6); blob('ste', k * .047, .65, .179, .011, .014, .011, '#fff4e2', 7)
    if pre == 'a': # капюшон лежит на плечах
        tb('hd', [(0, .775, .125), (.1, .79, .09), (.15, .805, -.01), (.115, .80, -.12), (0, .785, -.165), (-.115, .80, -.12), (-.15, .805, -.01), (-.1, .79, .09)], .05, top, 10, closed=True); blob('hd2', 0, .74, -.15, .125, .075, .05, top, 14)
    part(A + '_body', (0, .40, 0), A)
    # голова
    H = (0, 1.09, 0); blob('h', 0, H[1], 0, .292, .272, .27, SKIN, 28, .6)
    for k in (-1, 1): blob('ear', k * .285, H[1] - .02, 0, .04, .058, .034, SKIN2, 12, .6)
    blob('nose', 0, H[1] - .045, .268, .03, .024, .026, SKIN2, 12, .5)
    for k in (-1, 1): blob('chk', k * .168, H[1] - .085, .205, .04, .024, .02, '#ee8f78', 12, .7)
    if pre == 'a':   # кепка козырьком назад, чёлка в вырезе, наушники
        bm = bmesh.new(); n, m = 36, 9; rows = []; rim = []
        def cp(ph, a): return (.305 * math.sin(ph) * math.sin(a), H[1] + .047 + .262 * math.cos(ph), .287 * math.sin(ph) * math.cos(a) - .006)
        def pm(a): return 1.70 - .56 * ((1 + math.cos(a)) / 2) ** 1.15
        for j in range(m + 1): rows.append([bm.verts.new(G(*cp(j / m * pm(a), a))) for a in [2 * math.pi * i / n for i in range(n)]] if j else [bm.verts.new(G(0, H[1] + .31, -.006))])
        for p, q in zip(rows, rows[1:]):
            for i in range(n):
                k = (i + 1) % n
                if len(p) == 1: bm.faces.new((p[0], q[i], q[k]))
                else: bm.faces.new((p[i], p[k], q[k], q[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = R(finish(new_obj('cap', bm), accent, angle=180), .8); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .014; s.offset = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s')
        tb('rim', [(lambda c: (c[0] * 1.03, c[1], c[2] * 1.03))(cp(pm(a), a)) for a in [2 * math.pi * i / 18 for i in range(18)]], .016, '#d9662a', 8, closed=True); cy('cbtn', 0, H[1] + .318, -.006, .024, .014, '#d9662a', n=12, bev=.005)
        for i in range(6): a = i * math.pi / 3 + math.pi / 6; tb('seam', [(lambda c: (c[0] * 1.02, c[1] + .012, c[2] * 1.02))(cp(t * pm(a), a)) for t in (.12, .4, .7, .98)], .0045, '#e0732f', 4)
        blob('pat', 0, H[1] + .215, .232, .05, .034, .012, '#fff1dc', 12)
        # козырёк назад
        bm = bmesh.new(); L = []; K = 14
        for i in range(K + 1):
            a = math.pi * (.2 + .6 * i / K); x, z = math.cos(a), -math.sin(a); inn = Vector((x * .296, H[1] + .03, z * .285)); w = .17 * math.sin(math.pi * (i / K)) ** .55; out_ = Vector((x * (.296 + w * .75), H[1] + .0 - w * .22, z * (.285 + w))); L.append([bm.verts.new(G(*inn)), bm.verts.new(G(*((inn + out_) / 2 + Vector((0, .012, 0))))), bm.verts.new(G(*out_))])
        for p, q in zip(L, L[1:]):
            for i in range(2): bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = R(finish(new_obj('peak', bm), '#d9662a', angle=180), .8); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02; s.offset = 0; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s')
        r2 = random.Random(4)
        for i in range(9): u = (i - 4) / 4; blob('fr', u * .17, H[1] + .142 - abs(u) * .022 + (i % 2) * .008, .243 - abs(u) * .045, .03, .036, .024, HAIR, 8, .55).rotation_euler[1] = -.3 + u * .6
        for k in (-1, 1): blob('sb', k * .262, H[1] + .02, .075, .024, .06, .03, HAIR, 8, .6)
        for k in (-1, 1): blob('hb', k * .2, H[1] - .06, -.17, .08, .09, .07, HAIR, 10, .6)
        blob('hb', 0, H[1] - .07, -.215, .14, .085, .05, HAIR, 12, .6)
        tb('band', [(-.318, H[1] + .02, -.01), (-.29, H[1] + .2, -.01), (-.16, H[1] + .325, -.01), (0, H[1] + .358, -.01), (.16, H[1] + .325, -.01), (.29, H[1] + .2, -.01), (.318, H[1] + .02, -.01)], .021, '#23222b', 9, .45)
        for k in (-1, 1):
            c = cy('cup', k * .325, H[1] - .02, -.005, .082, .05, '#23222b', n=20, axis='x', bev=.016, rough=.45); cy('cup2', k * .353, H[1] - .02, -.005, .052, .012, accent, n=18, axis='x', bev=.004, rough=.5)
    else:            # капюшон надет, чёлка
        bm = bmesh.new(); n, m = 34, 16; rows = []
        for j in range(m + 1):
            ph = .0 + (j / m) * math.pi * .93; ring = []
            for i in range(n):
                a = 2 * math.pi * i / n; dx, dy, dz = math.sin(ph) * math.sin(a), math.cos(ph), math.sin(ph) * math.cos(a); pt = .03 * max(0, dy) ** 6; ring.append(bm.verts.new(G(dx * .335, H[1] + .012 + dy * (.318 + pt), dz * .318 - .022 - .03 * max(0, dy))))
            rows.append(ring if j else [bm.verts.new(G(0, H[1] + .012 + .355, -.052))])
        for p, q in zip(rows, rows[1:]):
            for i in range(n):
                k = (i + 1) % n
                if len(p) == 1: bm.faces.new((p[0], q[i], q[k]))
                else: bm.faces.new((p[i], p[k], q[k], q[i]))
        dl = [f for f in bm.faces if (lambda c: -c.y > .055 and ((c.x / .222) ** 2 + ((c.z - H[1] + .02) / .222) ** 2) < 1)(f.calc_center_median())]; bmesh.ops.delete(bm, geom=dl, context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = R(finish(new_obj('hood', bm), top, angle=180), .85); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .024; s.offset = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s')
        tb('rim', [(.236 * math.sin(a), H[1] - .02 + .238 * math.cos(a), .232 - .028 * abs(math.sin(a)) ** 2 + .012 * math.cos(a)) for a in [2 * math.pi * i / 16 for i in range(16)]], .024, hem, 9, closed=True)
        r2 = random.Random(9)
        for i in range(9): u = (i - 4) / 4; blob('fr', u * .15, H[1] + .15 - abs(u) * .045 - (i % 2) * .012, .236 - abs(u) * .03, .034, .062, .026, HAIR, 9, .5).rotation_euler[1] = -.35 + u * .55
    part(A + '_head', (0, .80, 0), A)
    # лицо: глаза, брови, рты
    for k, nm in ((-1, 'L'), (1, 'R')):
        blob('e', k * .1, H[1] + .012, .262, .036, .05, .018, '#17131a', 16, .12); blob('eg', k * .1 - .011, H[1] + .032, .279, .0115, .0135, .006, '#ffffff', 8, .2); part(A + '_eye' + nm, (k * .1, H[1] + .012, .262), A + 'f')
        o = limb('b', (k * .1 - .034, H[1] + .098, .262), (k * .1 + .034, H[1] + .098, .262), .0115, .0115, HAIR, 8, .6); part(A + '_brow' + nm, (k * .1, H[1] + .098, .262), A + 'f')
    M = (0, H[1] - .118, .243); 
    tb('m', [(-.05, M[1] + .012, .238), (-.025, M[1] - .008, .25), (0, M[1] - .014, .254), (.025, M[1] - .008, .25), (.05, M[1] + .012, .238)], .0075, '#7a2f2a', 7); part(A + '_mSmile', M, A + 'f')
    tb('m', [(-.036, M[1] - .012, .242), (-.018, M[1] + .002, .25), (0, M[1] + .005, .253), (.018, M[1] + .002, .25), (.036, M[1] - .012, .242)], .0075, '#7a2f2a', 7); part(A + '_mSad', M, A + 'f')
    blob('m', 0, M[1] - .006, .236, .046, .04, .02, '#5a1d22', 16, .5); blob('mt', 0, M[1] - .026, .245, .028, .018, .013, '#e8697a', 10, .5); bx('tt', -.024, .24, .024, .2565, M[1] + .006, M[1] + .017, '#ffffff', .004, 1, rough=.4); part(A + '_mOpen', M, A + 'f')
    # руки
    for k, nm in ((-1, 'L'), (1, 'R')):
        s = (k * .185, .735, 0); e = (k * .185, .575, 0); w = (k * .185, .445, 0)
        limb('u', s, e, .066, .058, top); part(A + '_arm' + nm, s, A); limb('f', e, (k * .185, .465, 0), .058, .052, top); elathe('cf', k * .185, .43, 0, [(.045, 0), (.056, .006), (.056, .03), (.05, .036)], hem, n=14)
        blob('hand', k * .185, .395, .004, .048, .054, .044, SKIN, 14, .6); limb('th', (k * .185 - k * .028, .41, .022), (k * .185 - k * .05, .388, .036), .017, .015, SKIN, 8, .6); part(A + '_fore' + nm, e, A)
    # ноги и тапки
    for k, nm in ((-1, 'L'), (1, 'R')):
        h = (k * .092, .385, 0); kn = (k * .095, .225, 0); an = (k * .095, .09, 0)
        limb('th', h, kn, .085, .07, pants); part(A + '_leg' + nm, h, A); limb('s', kn, an, .07, .058, pants); elathe('cuff', k * .095, .072, 0, [(.045, 0), (.06, .006), (.06, .03), (.052, .036)], hem if pre == 'b' else accent, n=14)
        blob('sock', k * .095, .06, .0, .045, .04, .05, '#fff8ee', 12)
        # тапок
        bx('sole', k * .095 - .062, -.075, k * .095 + .062, .165, 0, .032, slip2, .014, 2, rough=.8); 
        bm = bmesh.new(); N = 12; rr = []
        for j in range(6):
            t = j / 5; z = .02 + t * .145; w = .062 * (1 - .32 * t ** 3); hh = .078 * (1 - t ** 2.2 * .72); rr.append([bm.verts.new(G(k * .095 + w * math.cos(a), .028 + hh * math.sin(a), z)) for a in [math.pi * i / N for i in range(N + 1)]])
        for p, q in zip(rr, rr[1:]):
            for i in range(N): bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
        c = bm.verts.new(G(k * .095, .03, .172)); [bm.faces.new((rr[-1][i], rr[-1][i + 1], c)) for i in range(N)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = R(finish(new_obj('tp', bm), slip, angle=180), .85); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .01; s.offset = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s'); blob('pom', k * .095, .108, .075, .024, .022, .024, slip2, 8)
        part(A + '_shin' + nm, kn, A)
human('a', '#34313f', '#25232d', '#3a3745', '#ff8a3d', '#fff1dc', '#ff8a3d')
human('b', '#2fc0e2', '#1f93b8', '#c9ccd6', '#2fc0e2', '#ffffff', '#2fc0e2')

# ---------- пылесос
begin(); elathe('b', 0, 0, 0, [(0, .025), (.355, .025), (.385, .045), (.4, .065), (.4, .105), (.392, .13), (.365, .15), (.33, .157), (0, .16)], '#f3f5f7', n=48, r=.35, ang=35)
bm = bmesh.new(); N = 22; L = []
for i in range(N + 1): a = -1.35 + 2.7 * i / N; L.append([bm.verts.new(G(math.sin(a) * r, y, math.cos(a) * r)) for r, y in ((.395, .035), (.42, .05), (.424, .085), (.415, .115), (.396, .122))])
for p, q in zip(L, L[1:]):
    for i in range(4): bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); R(finish(new_obj('bump', bm), '#2a2d38', angle=60), .4)
cy('tur', 0, .155, -.17, .085, .05, '#2a2d38', n=26, bev=.012, rough=.35); cy('tur2', 0, .203, -.17, .06, .008, '#e9ecef', n=22, bev=.003, rough=.4)
elathe('gr', 0, .158, 0, [(.3, 0), (.304, .004), (.312, .004), (.316, 0)], '#c4cad2', n=44)
bx('scr', -.17, .075, .17, .275, .15, .168, '#12141c', .03, 3, rough=.18)
# вантуз-таран: палка сбоку, примотана скотчем
limb('stk', (.245, .2, -.26), (.245, .2, .5), .017, .017, '#d9a566', 10); bm = bmesh.new()
ob = elathe('cup', 0, 0, 0, [(0, 0), (.03, .0), (.04, .03), (.055, .05), (.085, .075), (.092, .11), (.085, .115), (.07, .08), (0, .06)], '#d63a2c', n=24, r=.45); ob.rotation_euler = (math.pi / 2, 0, 0); ob.location = G(.245, .2, .47)
for z in (-.12, .12): elathe('tape', 0, 0, 0, [(.021, -.028), (.025, -.024), (.025, .024), (.021, .028)], '#ffd23f', n=12, r=.5).rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects[-1].location = G(.245, .2, z); bx('tp2', .2, z - .026, .29, z + .026, .157, .164, '#ffd23f', .003, 1, rough=.5)
part('bot_body', (0, 0, 0), 'bot')
elathe('ring', 0, .158, 0, [(.33, -.004), (.335, .006), (.352, .003), (.356, -.008)], '#ffffff', n=48); part('bot_ring', (0, 0, 0), 'botx')
for k, nm in ((-1, 'L'), (1, 'R')):
    cy('bc', k * .27, .012, .27, .03, .02, '#2a2d38', n=12, bev=.004)
    for i in range(3): a = i * 2.094; tb('br', [(k * .27, .018, .27), (k * .27 + .07 * math.cos(a), .014, .27 + .07 * math.sin(a)), (k * .27 + .14 * math.cos(a + .25), .006, .27 + .14 * math.sin(a + .25))], .009, '#ffb02e', 5, r2=.004)
    part('bot_brush' + nm, (k * .27, 0, .27), 'botx')
tb('ant', [(0, 0, 0), (0, .12, -.004), (0, .26, -.014)], .006, '#8d97a0', 6); part('bot_ant', (0, 0, 0), 'botx')
bm = bmesh.new(); V = [bm.verts.new(G(*p)) for p in ((0, .15, -.01), (0, .265, -.014), (0, .21, -.16))]; bm.faces.new(V); f2 = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); [f.normal_flip() for f in f2['geom'] if isinstance(f, bmesh.types.BMFace)]; R(finish(new_obj('flag', bm), '#ffffff', smooth=False), .8); part('bot_flag', (0, 0, 0), 'botx')

# ---------- ключ
begin(); tb('kr', [(.115 * math.cos(a), .43 + .1 * math.sin(a), 0) for a in [2 * math.pi * i / 12 for i in range(12)]], .032, '#ffc62e', 10, .28, closed=True); limb('ks', (0, .33, 0), (0, .03, 0), .028, .028, '#ffc62e', 12, .28)
for y, w in ((.05, .1), (.12, .075)): bx('kt', 0, -.022, w, .022, y - .022, y + .022, '#ffc62e', .008, 2, rough=.28)
elathe('kc', 0, .3, 0, [(.028, -.02), (.046, -.012), (.046, .012), (.028, .02)], '#ffb01e', n=16, r=.28); tb('kl', [(.08, .5, 0), (.13, .53, .01), (.15, .48, .012), (.12, .46, .005)], .006, '#c9ccd6', 5, .3, closed=True)
bx('tag', .09, -.004, .23, .02, .33, .47, '#e2352f', .022, 3, rough=.5); part('key', (0, .27, 0), 'key')
# ---------- тапок отдельно
begin(); bx('sole', -.075, -.15, .075, .15, 0, .036, '#fff1dc', .016, 2); bm = bmesh.new(); N = 12; rr = []
for j in range(6): t = j / 5; z = -.0 + t * .145; w = .076 * (1 - .3 * t ** 3); hh = .09 * (1 - t ** 2.2 * .7); rr.append([bm.verts.new(G(w * math.cos(a), .03 + hh * math.sin(a), z)) for a in [math.pi * i / N for i in range(N + 1)]])
for p, q in zip(rr, rr[1:]):
    for i in range(N): bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
c = bm.verts.new(G(0, .035, .152)); [bm.faces.new((rr[-1][i], rr[-1][i + 1], c)) for i in range(N)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = R(finish(new_obj('tp', bm), '#c9414b', angle=180), .85); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .012; s.offset = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s'); blob('pom', 0, .12, .06, .032, .03, .032, '#fff1dc', 10); part('slipper', (0, .05, 0), 'slipper')
# ---------- чай в подстаканнике
begin(); elathe('gl', 0, 0, 0, [(.062, .06), (.068, .19), (.064, .19), (.06, .17)], '#f3d9b0', n=22, r=.15); cy('tea', 0, .06, 0, .06, .112, '#c4641c', n=22, bev=0, rough=.12); elathe('hl', 0, 0, 0, [(0, 0), (.06, 0), (.066, .008), (.056, .02), (.069, .035), (.071, .11), (.066, .115), (.06, .03)], '#d9a441', n=22, r=.3); tb('hn', [(.068, .1, 0), (.12, .105, 0), (.13, .06, 0), (.068, .035, 0)], .011, '#d9a441', 7, .3); cy('lem', .012, .165, .01, .03, .008, '#ffe14d', n=14, bev=.002); limb('sp', (-.02, .1, 0), (-.052, .25, .01), .006, .007, '#d5dbe2', 6, .25); part('tea', (0, .09, 0), 'tea')
# ---------- дымовая граната
begin(); cy('sg', 0, .01, 0, .055, .17, '#6f7d5c', n=22, bev=.012, rough=.55); cy('sg2', 0, .1, 0, .0565, .028, '#f3ead6', n=22, bev=0); cy('sgt', 0, .18, 0, .036, .03, '#3a3f38', n=16, bev=.006, rough=.5); bx('lv', .02, -.012, .044, .012, .19, .216, '#c4cad2', .004, 1, rough=.35); tb('lv2', [(.03, .21, 0), (.066, .19, 0), (.07, .09, 0)], .009, '#c4cad2', 6, .35); tb('ring', [(-.05 + .032 * math.cos(a), .205 + .032 * math.sin(a), 0) for a in [2 * math.pi * i / 8 for i in range(8)]], .006, '#d9a441', 6, .3, closed=True); part('smoke', (0, .1, 0), 'smoke')
# ---------- мыло
begin(); bx('soap', -.1, -.065, .1, .065, .0, .075, '#ff9fc0', .03, 4, rough=.3); elathe('sr', 0, .073, 0, [(.0, .0), (.05, .001), (.055, .004), (.0, .003)], '#ff86b0', .9, .62, n=20, r=.35)
for x, y, z, r in ((-.09, .09, .04, .035), (-.05, .12, -.02, .027), (.085, .085, -.045, .031), (.1, .06, .055, .022), (.02, .105, .05, .021)): blob('bb', x, y, z, r, r, r, '#f4fbff', 10, .15)
part('soap', (0, .05, 0), 'soap')
# ---------- посылка
begin(); bx('box', -.26, -.2, .26, .2, 0, .32, '#c89b62', .012, 2); bx('tp', -.262, -.04, .262, .04, .03, .322, '#e9dcc0', .004, 1); bx('lb', -.2, .2, -.02, .204, .14, .25, '#ffffff', .002, 1); [bx('ln', -.185, .204, -.06 - i * .03, .206, .22 - i * .025, .227 - i * .025, '#8a8f9c', 0, 0) for i in range(3)]; bx('plus', .06, .2, .2, .205, .175, .205, '#2fbf6b', .003, 1); bx('plus', .115, .2, .145, .205, .12, .26, '#2fbf6b', .003, 1); part('parcel', (0, 0, 0), 'parcel')
# ---------- мяч
begin(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.17); ob = R(finish(new_obj('ball', bm), '#ffffff', angle=180), .5); g = (1 + 5 ** .5) / 2; I = [Vector(v).normalized() for v in [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(a * g, 0, b) for a in (-1, 1) for b in (-1, 1)]]; cl = ob.data.color_attributes['Col'].data
for p in ob.data.polygons:
    c = p.center.normalized(); d = max(c.dot(i) for i in I)
    for li in p.loop_indices: cl[li].color = (*lin('#1b1830'), .5) if d > .952 else (*lin('#d9dee6'), .5) if d > .94 else (1, 1, 1, .5)
part('ball', (0, 0, 0), 'ball')
# ---------- кот: буханкой
begin(); GI, GI2, WH = '#e8893a', '#c96a22', '#fff4e4'; elathe('cb', 0, 0, 0, [(0, 0), (.13, .0), (.165, .04), (.17, .1), (.14, .165), (.08, .2), (0, .208)], GI, .92, 1.35, n=24)
for z, w in ((-.1, .135), (-.03, .142), (.04, .135)): tb('str', [(-w, .115, z), (-w * .62, .178, z), (0, .203, z), (w * .62, .178, z), (w, .115, z)], .014, GI2, 6)
for k in (-1, 1): blob('pw', k * .055, .022, .215, .042, .024, .04, WH, 10)
blob('chs', 0, .085, .175, .085, .075, .06, WH, 14); part('cat_body', (0, 0, 0), 'cat')
h = (0, .235, .185); blob('ch', *h, .118, .1, .1, GI, 20); blob('mz', 0, h[1] - .03, h[2] + .075, .058, .04, .04, WH, 12)
for k in (-1, 1): ob = elathe('er', k * .068, h[1] + .06, h[2] - .01, [(.042, 0), (.024, .04), (0, .075)], GI, 1, .55, n=10); ob.rotation_euler[1] = k * .28; blob('ec', k * .045, h[1] + .008, h[2] + .092, .019, .024, .008, '#8bd15a', 10, .15); blob('ep', k * .045, h[1] + .008, h[2] + .099, .007, .019, .004, '#14121a', 8, .15); [tb('ws', [(k * .05, h[1] - .028 + j * .006, h[2] + .1), (k * .13, h[1] - .032 + j * .02, h[2] + .1)], .0022, '#fffaf2', 4) for j in (-1, 1)]
blob('ns', 0, h[1] - .014, h[2] + .113, .012, .008, .007, '#e8697a', 8, .4); [tb('hs', [(x, h[1] + .096 - abs(x) * .3, h[2] + .012), (x * .9, h[1] + .072 - abs(x) * .2, h[2] + .058)], .009, GI2, 5) for x in (-.035, 0, .035)]; part('cat_head', (0, .17, .13), 'cat')
tb('tl', [(0, .03, 0), (.06, .028, -.03), (.14, .03, -.01), (.2, .034, .06)], .026, GI, 8, r2=.02); blob('te', .205, .034, .066, .024, .022, .03, GI2, 9); part('cat_tail', (0, 0, 0), 'catx')
# ---------- дверь
begin(); w, hh = 1.22, 1.6; bx('d', 0, -.03, w, .03, .012, hh, '#fbf3e4', .012, 2, rough=.55)
for y0, y1 in ((.14, .66), (.8, 1.44)):
    bx('pn', .14, .024, w - .14, .036, y0, y1, '#eadcc4', .012, 2, rough=.6); bx('pn2', .19, .028, w - .19, .042, y0 + .05, y1 - .05, '#fbf3e4', .012, 2, rough=.55)
bx('pl', w - .13, .03, w - .06, .04, .66, .86, '#d9a441', .006, 1, rough=.3); tb('hn', [(w - .095, .8, .036), (w - .095, .8, .085), (w - .17, .8, .09), (w - .22, .795, .09)], .015, '#d9a441', 8, .3); bx('wc', w / 2 - .15, .04, w / 2 + .15, .046, 1.02, 1.22, '#2b2547', .03, 3, rough=.5)
part('door', (0, 0, 0), 'door')
begin(); bx('sb', -.86, -.09, .86, .09, 0, .36, '#231f38', .05, 4, rough=.5); part('sign', (0, 0, 0), 'sign')
begin(); elathe('tpr', 0, -.05, 0, [(.02, 0), (.055, 0), (.055, .1), (.02, .1)], '#fffdf8', n=16); part('roll', (0, 0, 0), 'roll')
begin(); bx('ph', -.034, -.006, .034, .006, 0, .13, '#14161d', .006, 2, rough=.25); part('phone', (0, .065, 0), 'phone')

# ---------- затенение в углах (AO) — в цвет вершин
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.light_settings.distance = .22
asms = sorted(set(v[2] for v in PARTS.values()))
for a in asms:
    grp = [v[0] for v in PARTS.values() if v[2] == a or v[2].rstrip('fx') == a or a.rstrip('fx') == v[2]]; mine = [v[0] for v in PARTS.values() if v[2] == a]
    for v in PARTS.values(): v[0].hide_render = v[0] not in grp
    for o in mine:
        ca = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = ca; o.data.attributes.active_color_name = 'AO' if hasattr(o.data.attributes, 'active_color_name') else ''
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
        n = len(o.data.loops); A = np.empty(n * 4, np.float32); o.data.color_attributes['AO'].data.foreach_get('color', A); C = np.empty(n * 4, np.float32); o.data.color_attributes['Col'].data.foreach_get('color', C); A = A.reshape(-1, 4)[:, :3].mean(1); vi = np.empty(n, np.int32); o.data.loops.foreach_get('vertex_index', vi); s = np.bincount(vi, A); c = np.bincount(vi); A = (s / np.maximum(c, 1))[vi]
        k = .42 + .58 * np.clip(A * 1.1, 0, 1); C = C.reshape(-1, 4); C[:, :3] *= k[:, None] ** np.array([.8, 1.0, 1.05])[None]; o.data.color_attributes['Col'].data.foreach_set('color', C.reshape(-1))
out = {}; tot = 0
for n, (o, pv, a, off) in PARTS.items():
    P = pack_mesh(o); (q, ix), = P.values(); q = q.copy(); q[:, 0] -= pv[0]; q[:, 1] -= pv[1]; q[:, 2] -= pv[2]; out[n + '__v'] = q; out[n + '__i'] = ix; out[n + '__p'] = np.array(pv, np.float32); tot += len(ix) // 3
np.savez_compressed('build/props.npz', **out); print('частей', len(PARTS), 'треугольников', tot)
if len(sys.argv) > 1:
    for v in PARTS.values(): v[0].hide_render = False
    m = MATS['plain']; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfPrincipled'); vc = nt.nodes.new('ShaderNodeAttribute'); vc.attribute_name = 'Col'; nt.links.new(vc.outputs['Color'], d.inputs['Base Color']); nt.links.new(vc.outputs['Alpha'], d.inputs['Roughness']); nt.links.new(d.outputs[0], o.inputs[0])
    SH = {'b': (.75, 0), 'bf': (.75, 0), 'bot': (1.7, .15), 'botx': (1.7, .15), 'key': (2.4, .1), 'slipper': (2.85, .3), 'tea': (2.85, -.15), 'smoke': (3.15, -.15), 'soap': (3.2, .3), 'parcel': (3.75, -.1), 'ball': (3.75, .5), 'cat': (4.35, .1), 'catx': (4.35, .1), 'door': (-1.75, -.3), 'sign': (-1.1, -.9), 'roll': (4.4, .6), 'phone': (4.6, .6)}
    for v in PARTS.values(): dx, dz = SH.get(v[2], (0, 0)); v[0].location += G(dx, .17 if v[2] == 'ball' else (1.7 if v[2] == 'sign' else 0), dz)
    PARTS['a_mOpen'][0].hide_render = PARTS['a_mSad'][0].hide_render = PARTS['b_mSmile'][0].hide_render = PARTS['b_mSad'][0].hide_render = True
    fl = bmesh.new(); bmesh.ops.create_grid(fl, x_segments=1, y_segments=1, size=12); f = new_obj('fl', fl); finish(f, '#8a86a6', smooth=False)
    wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .8, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .6
    l = bpy.data.lights.new('l', 'AREA'); l.energy = 260; l.size = 2; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = G(-1, 4, 3.5); lo.rotation_euler = (G(1, 0, 0) - G(-1, 4, 3.5)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.cycles.use_denoising = True; sc.cycles.samples = 24
    for nm, p, t, fv, wh in (('all', (1.3, 3.4, 6.2), (1.4, .5, 0), 34, (1300, 620)), ('two', (.4, 1.5, 3.2), (.38, .72, 0), 30, (900, 900))): co.location = G(*p); co.rotation_euler = (G(*t) - G(*p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fv * (1.6 if nm == 'all' else 1)); sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.filepath = f'/tmp/work/props_{nm}.png'; bpy.ops.render.render(write_still=True)
