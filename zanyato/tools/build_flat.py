# Квартира: геометрия, свет, запекание. Запуск: python tools/build_flat.py <режим> ; режим: preview | bake
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(__file__))
from kit import *
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'; TEX = 'build/tex'; OUT = os.environ.get('OUT', 'build')
RES = int(os.environ.get('RES', '1024')); SPP = int(os.environ.get('SPP', '32'))
reset(); D = json.load(open(f'{TEX}/decal.json')); rnd = random.Random(5)
def duv(n, flip=False): x, y, w, h = D['reg'][n]; e = 1.5; a, b, c, d = (x + e) / D['w'], (x + w - e) / D['w'], 1 - (y + h - e) / D['h'], 1 - (y + e) / D['h']; return ((a, c), (b, c), (b, d), (a, d))
W1, W0 = 1.05, 2.35; CAP = '#fff1d8'
C = dict(kit='#86a98c', cor='#dcb98f', liv='#5a4c86', liv2='#4a3e73', trim='#fff4e2', wood='#a5673a', dark='#231f38', cream='#f2e6cf', brass='#d9a441', steel='#c4ccd4', white='#fbf7f2')

# ---------- основание, полы
box('slab', -8.3, -4.8, 8.3, 4.72, -0.5, -0.004, '#2b2547', .09, 3)
def floor(n, x0, z0, x1, z1, m, sc, col='#ffffff', y=0.0): o = quad(n, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], col, m); world_uv(o, sc); return o
floor('f_kit', -8, -4.5, -2.5, 4.5, 'kitchen', 1.12); floor('f_cor', -2.5, -1.7, 2.5, 4.5, 'wood', 2.1); floor('f_liv', 2.5, -4.5, 8, 4.5, 'wood', 2.1); floor('f_bath', -2.5, -4.5, 2.5, -1.7, 'bathfloor', 1.7)
for x in (-2.5, 2.5):
    for a, b in ((-1.25, .2), (2.25, 3.75)): box('thr', x - .1, a, x + .1, b, 0, .012, C['brass'], .004, 1)
box('thr', -.62, -1.8, .62, -1.6, 0, .014, C['brass'], .004, 1)
box('lip', -8.2, 4.5, 8.2, 4.66, -.05, .035, CAP, .015, 2)

# ---------- стены
def wall(n, x0, z0, x1, z1, h, col, m='plain', y0=0.0): return box(n, x0, z0, x1, z1, y0, h, col, 0, 0, m)
wall('wb_k', -8.2, -4.72, -2.5, -4.5, W0, C['kit']); wall('wb_l', 2.5, -4.72, 8.2, -4.5, W0, C['liv'])
o = wall('wb_b', -2.5, -4.72, 2.5, -4.5, 1.62, '#ffffff', 'bathwall'); world_uv(o, 1.12); wall('wb_b2', -2.5, -4.72, 2.5, -4.5, W0, '#ffd9cf', y0=1.62); box('trimb', -2.4, -4.5, 2.4, -4.47, 1.6, 1.66, C['white'], .01, 1)
def side(n, x0, x1, col):
    prof = [(-4.72, 0), (4.5, 0), (4.5, .32), (2.6, .62), (-.6, 1.5), (-3.2, W0), (-4.72, W0)]; bm = bmesh.new(); a = [bm.verts.new(G(x0, y, z)) for z, y in prof]; b = [bm.verts.new(G(x1, y, z)) for z, y in prof]; bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(prof)): j = (i + 1) % len(prof); bm.faces.new((a[j], a[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ob = new_obj(n, bm); finish(ob, col, smooth=False)
    c = [(-4.466, W0), (-3.2, W0), (-.6, 1.5), (2.6, .62), (4.5, .32)]; bm = bmesh.new(); e = .03; L = []
    for z, y in c: L.append([bm.verts.new(G(x0 - e, y, z)), bm.verts.new(G(x1 + e, y, z)), bm.verts.new(G(x1 + e, y + .05, z)), bm.verts.new(G(x0 - e, y + .05, z))])
    for p, q in zip(L, L[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((p[i], p[j], q[j], q[i]))
    bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj(n + 'c', bm), CAP, smooth=False)
side('ws_k', -8.2, -8.0, C['kit']); side('ws_l', 8.0, 8.2, C['liv'])
box('capb', -8.23, -4.75, 8.23, -4.47, W0, W0 + .05, CAP, .012, 1)
for sx in (-1, 1):
    room = C['kit'] if sx < 0 else C['liv']
    for a, b in ((-4.5, -1.25), (.2, 2.25), (3.75, 4.5)):
        x = 2.5 * sx; X0, X1 = sorted((x, x + .1 * sx)); wall('wp_o', X0, a, X1, b, W1, room); X0, X1 = sorted((x, x - .1 * sx))
        if a < -4: o = wall('wp_b', X0, a, X1, -1.7, W1, '#ffffff', 'bathwall'); world_uv(o, 1.12); wall('wp_i', X0, -1.7, X1, b, W1, C['cor'])
        else: wall('wp_i', X0, a, X1, b, W1, C['cor'])
        box('capp', x - .125, a - .025, x + .125, b + .025, W1, W1 + .05, CAP, .012, 1); box('sk', x + .1 * sx if sx > 0 else x - .12, a, x + .12 if sx > 0 else x - .1, b, 0, .09, C['trim'], .006, 1)
        if a > -4: X0, X1 = sorted((x - .1 * sx, x - .12 * sx)); box('sk', X0, a, X1, b, 0, .09, C['trim'], .006, 1)
for a, b in ((-2.5, -.7), (.7, 2.5)):
    o = wall('wf_i', a, -1.8, b, -1.7, W1, '#ffffff', 'bathwall'); world_uv(o, 1.12); wall('wf_o', a, -1.7, b, -1.6, W1, C['cor']); box('capf', max(a, -2.372), -1.825, min(b, 2.372), -1.575, W1, W1 + .05, CAP, .012, 1); box('sk', a, -1.6, b, -1.58, 0, .09, C['trim'], .006, 1)
for a, b in ((-3.2, -2.6), (2.6, 3.35), (5.75, 6.1)): box('sk', a, -4.5, b, -4.48, 0, .09, C['trim'], .006, 1)
# дверная коробка туалета
for x in (-.7, .62): box('jamb', x, -1.86, x + .08, -1.54, 0, 1.66, C['trim'], .015, 2)
box('lint', -.76, -1.88, .76, -1.52, 1.62, 1.74, C['trim'], .02, 2)

# ---------- кухня
box('toe', -7.12, -4.5, -3.23, -3.92, 0, .09, '#2b2a33', .005, 1); box('cab', -7.15, -4.5, -3.2, -3.88, .09, .86, C['cream'], .012, 1)
n = 7; wd = 3.95 / n
for i in range(n):
    x = -7.15 + i * wd; box('dr', x + .02, -3.885, x + wd - .02, -3.85, .13, .82, '#fbf1dc', .012, 2); box('hd', x + (wd - .1 if i % 2 == 0 else .06), -3.85, x + (wd - .06 if i % 2 == 0 else .1), -3.815, .5, .72, C['brass'], .008, 2)
box('top', -7.17, -4.5, -3.17, -3.82, .86, .92, '#4c6b62', .012, 2); box('splash', -7.15, -4.5, -3.2, -4.48, .92, 1.38, '#f0dfc0', .004, 1)
for i in range(1, 9): box('sl', -7.15 + i * .44 - .006, -4.482, -7.15 + i * .44 + .006, -4.474, .92, 1.38, '#d3bf9c', 0, 0)
box('sink', -5.95, -4.32, -5.2, -3.95, .915, .93, '#aab4bd', .02, 2); box('sinkh', -5.88, -4.26, -5.27, -4.0, .925, .934, '#59636d', .02, 2); tube('tap', [(-5.57, .92, -4.38), (-5.57, 1.16, -4.38), (-5.57, 1.22, -4.3), (-5.57, 1.17, -4.2)], .018, C['steel'], 8)
box('hob', -4.55, -4.36, -3.75, -3.92, .92, .932, '#17171f', .01, 2)
for x in (-4.33, -3.97):
    for z in (-4.25, -4.04): cyl('br', x, .932, z, .075, .006, '#4a4a58', n=20, bev=.002, seg=1)
lathe('kettle', -4.33, .94, -4.22, [(0, 0), (.1, 0), (.125, .03), (.115, .1), (.07, .15), (.03, .165), (.03, .18), (.018, .2), (0, .205)], '#d8402f', 22); tube('kh', [(-4.44, 1.05, -4.22), (-4.42, 1.2, -4.22), (-4.33, 1.24, -4.22), (-4.24, 1.2, -4.22), (-4.22, 1.05, -4.22)], .012, '#2b2a33', 8); tube('ks', [(-4.24, 1.0, -4.18), (-4.16, 1.03, -4.14), (-4.13, 1.09, -4.12)], .018, '#d8402f', 8, r2=.011)
cyl('pot', -3.97, .938, -4.04, .1, .11, C['steel'], n=22); cyl('potl', -3.97, 1.048, -4.04, .104, .014, '#8d97a0', n=22, bev=.006); ball('potk', -3.97, 1.07, -4.04, .016, '#2b2a33', n=8)
box('hood', -4.6, -4.5, -3.7, -4.1, 1.52, 1.62, C['steel'], .012, 2); box('hood2', -4.35, -4.5, -3.95, -4.2, 1.62, W0, C['steel'], .01, 1, taper=.12)
for a, b in ((-7.15, -6.25), (-3.6, -3.2)):
    box('ucab', a, -4.5, b, -4.16, 1.45, 2.12, C['cream'], .012, 1); k = 2 if b - a > .5 else 1
    for i in range(k): u = (b - a) / k; box('ud', a + i * u + .015, -4.17, a + (i + 1) * u - .015, -4.14, 1.48, 2.09, '#fbf1dc', .01, 2); box('uh', a + i * u + (u - .08 if i == 0 else .05), -4.14, a + i * u + (u - .05 if i == 0 else .08), -4.115, 1.52, 1.68, C['brass'], .006, 1)
box('led', -7.1, -4.44, -6.3, -4.41, 1.435, 1.45, '#ffd9a0', .003, 1, emit=5)
# окно кухни
def win(x0, x1, y0, y1, z=-4.5):
    quad('win', [(x0, y0, z + .012), (x1, y0, z + .012), (x1, y1, z + .012), (x0, y1, z + .012)], '#ffffff', 'decal', duv('window'), emit=-1.2); t = .05
    for a in ((x0 - t, x1 + t, y0 - t, y0), (x0 - t, x1 + t, y1, y1 + t), (x0 - t, x0, y0, y1), (x1, x1 + t, y0, y1), ((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1)): box('wf', a[0], z, a[1], z + .05, a[2], a[3], C['white'], .01, 1)
    box('sill', x0 - .1, z, x1 + .1, z + .16, y0 - .08, y0 - .045, C['white'], .012, 2)
win(-6.05, -4.75, 1.26, 2.06)
cyl('fp', -5.85, 1.215, -4.4, .055, .09, '#c9684a', r2=.068, n=16); [ball('fl', -5.85 + rnd.uniform(-.06, .06), 1.34 + rnd.uniform(-.02, .06), -4.4 + rnd.uniform(-.03, .05), .045, rnd.choice(['#4c8f4a', '#5da356', '#e2503e', '#e2503e']), n=8) for _ in range(9)]
[ball('ap', -5.0 + i * .085, 1.255, -4.4, .038, c, n=10) for i, c in enumerate(('#d8402f', '#e8a13c', '#d8402f'))]
# холодильник
box('fr', -7.98, -4.48, -7.2, -3.78, .03, 1.86, '#79c2b3', .07, 4); box('frl', -7.975, -3.8, -7.205, -3.74, .06, .68, '#8bd1c2', .03, 3); box('frt', -7.975, -3.8, -7.205, -3.74, .72, 1.83, '#8bd1c2', .03, 3); box('fh1', -7.32, -3.74, -7.27, -3.69, .8, 1.22, C['steel'], .015, 2); box('fh2', -7.32, -3.74, -7.27, -3.69, .36, .62, C['steel'], .015, 2)
for x, y, c in ((-7.8, 1.6, '#ffd23f'), (-7.66, 1.52, '#ff6b5a'), (-7.82, 1.4, '#5aa9ff'), (-7.6, 1.66, '#fff'), (-7.7, 1.28, '#c46bff')): box('mg', x, -3.742, x + .075, -3.728, y, y + .075, c if len(c) > 4 else '#ffffff', .01, 1)
quad('note', [(-7.86, .98, -3.735), (-7.58, .98, -3.735), (-7.58, 1.2, -3.735), (-7.86, 1.2, -3.735)], '#fff7df', 'plain')
# стол, чай, баурсаки
tx0, tz0, tx1, tz1 = -6.15, -1.55, -4.25, -.45; box('tt', tx0, tz0, tx1, tz1, .745, .8, C['wood'], .025, 3)
for x in (tx0 + .1, tx1 - .1):
    for z in (tz0 + .1, tz1 - .1): cyl('tl', x, 0, z, .025, .75, '#7d4a26', r2=.04, n=12, bev=0)
box('tap', tx0 + .12, tz0 + .1, tx1 - .12, tz1 - .1, .68, .745, '#8a5530', .006, 1)
quad('run', [(-5.75, .803, -.78), (-4.65, .803, -.78), (-4.65, .803, -1.22), (-5.75, .803, -1.22)], '#ffffff', 'decal', duv('kilim'))
def teapot(x, y, z, s, col, ang=0):
    L = [lathe('tp', x, y, z, [(0, 0), (.07 * s, 0), (.115 * s, .05 * s), (.12 * s, .1 * s), (.085 * s, .155 * s), (.045 * s, .17 * s), (.03 * s, .185 * s), (.022 * s, .21 * s), (0, .215 * s)], col, 20), tube('ts', [(x + .1 * s, y + .06 * s, z), (x + .17 * s, y + .1 * s, z), (x + .2 * s, y + .17 * s, z)], .024 * s, col, 8, r2=.013 * s), tube('th', [(x - .1 * s, y + .13 * s, z), (x - .18 * s, y + .14 * s, z), (x - .18 * s, y + .06 * s, z), (x - .1 * s, y + .045 * s, z)], .012 * s, col, 8)]; parent_rot(L, x, z, ang)
def bowl(x, y, z, r, col, tea='#8a4a1c'): lathe('bw', x, y, z, [(0, 0), (r * .5, 0), (r * .55, .012), (r * .95, .05), (r, .062), (r * .93, .062), (r * .5, .02)], col, 18); cyl('tea', x, y + .044, z, r * .84, .004, tea, n=18, bev=0)
teapot(-5.2, .803, -1.0, 1.15, '#f7efe2', .5); bowl(-5.55, .803, -.82, .062, '#fff8ea'); bowl(-4.85, .803, -1.18, .062, '#fff8ea')
lathe('dish', -5.62, .803, -1.16, [(0, 0), (.09, 0), (.15, .03), (.155, .036), (.1, .012), (0, .01)], '#2c8c8c', 22)
[ball('bs', -5.62 + rnd.uniform(-.075, .075), .835 + (i > 6) * .035, -1.16 + rnd.uniform(-.075, .075), .034, rnd.choice(['#e0a04a', '#d8933c', '#e8ae5c']), sy=.85, n=9) for i in range(11)]
lathe('frb', -4.62, .803, -.8, [(0, 0), (.07, 0), (.13, .05), (.135, .055), (.08, .015), (0, .01)], '#c9684a', 20); [ball('fr', -4.62 + .06 * math.cos(i * 2.1), .858, -.8 + .06 * math.sin(i * 2.1), .042, c, n=10) for i, c in enumerate(('#e2352f', '#e2352f', '#9cc441'))]
def chair(x, z, ang, col):
    L = [box('cs', x - .2, z - .19, x + .2, z + .19, .42, .47, col, .02, 2), box('cb', x - .19, z + .165, x + .19, z + .2, .62, .9, col, .03, 3)]
    L += [box('cp', x + k * .16 - .014, z + .17, x + k * .16 + .014, z + .198, 0, .88, '#7d4a26', .006, 1) for k in (-1, 1)] + [box('cl', x + k * .16 - .014, z - .175, x + k * .16 + .014, z - .147, 0, .43, '#7d4a26', .006, 1) for k in (-1, 1)]; parent_rot(L, x, z, ang)
chair(-5.65, -.62, 0, '#e0a63a'); chair(-4.75, -.6, .12, '#e0a63a'); chair(-5.62, -1.4, math.pi, '#2f8088'); chair(-4.72, -1.38, math.pi + .1, '#2f8088')
quad('kr', [(-6.3, .006, -2.72), (-4.4, .006, -2.72), (-4.4, .006, -3.55), (-6.3, .006, -3.55)], '#ffffff', 'decal', duv('kilim'))
# тумба слева
box('sb', -8, .72, -7.52, 2.48, .1, .82, '#c28549', .015, 2); box('sbt', -8, .7, -7.5, 2.5, .82, .855, '#8a5530', .01, 2); [box('sl', -7.95, z, -7.57, z + .05, 0, .1, '#5f3a1e', .005, 1) for z in (.8, 2.35)]
for i in range(3):
    for j in range(2): z = .75 + i * .575; y = .14 + j * .34; box('sd', -7.525, z, -7.5, z + .55, y, y + .31, '#d69a5b', .01, 2); ball('sk', -7.49, y + .155, z + .275, .018, C['brass'], n=8)
box('mw', -7.95, .85, -7.6, 1.4, .857, 1.15, '#e9ecef', .015, 2); box('mwg', -7.605, .88, -7.592, 1.22, .89, 1.12, '#1c2230', .006, 1); box('mwl', -7.6, 1.26, -7.59, 1.37, 1.06, 1.1, '#57ffb0', .002, 1, emit=3)
cyl('cp', -7.75, .857, 2.2, .07, .11, '#5aa9c9', r2=.085, n=16); lathe('cact', -7.75, .95, 2.2, [(0, 0), (.055, .02), (.065, .1), (.055, .18), (.02, .225), (0, .23)], '#4c9a5a', 12); ball('cf', -7.75, 1.185, 2.2, .025, '#ff7aa8', n=8)
[box('bk', -7.93 + .0, 1.6 + i * .055, -7.7, 1.645 + i * .055, .857, .857 + h, c, .004, 1) for i, (h, c) in enumerate(((.22, '#c9414b'), (.26, '#2f6f9f'), (.2, '#e8b04a'), (.24, '#3b8f6b'), (.21, '#7a4fa3')))]
# корзина с бельём
bx, bz = -4.45, 2.05; lathe('bsk', bx, 0, bz, [(0, .01), (.33, .01), (.35, .03), (.4, .4), (.415, .43), (.39, .43), (.37, .36)], '#d9b27a', 26)
for i in range(5): y = .07 + i * .075; r = .355 + (y / .43) * .05; tube('bw', [(bx + r * math.cos(a), y, bz + r * math.sin(a)) for a in [k * math.pi / 6 for k in range(12)]], .013, '#b98a50' if i % 2 else '#c69a60', 5, closed=True)
[pillow('cl', bx + dx, .43 + dy, bz + dz, .42, .32, .16, c, (rx, a, 0), 7) for dx, dy, dz, c, rx, a in ((-.1, 0, .08, '#ff8a5a', .2, .4), (.12, .01, -.07, '#5ac3e0', -.2, 1.2), (.03, .05, .1, '#fff3df', .1, 2.2), (-.08, .05, -.12, '#8f6bd1', -.1, .1))]
# картина над столиком — плакат на боковой стене
def wallpic(x, z0, z1, y0, y1, reg, sx): # на боковой стене, лицом внутрь
    pts = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)] if sx < 0 else [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]; return quad('wp', pts, '#ffffff', 'decal', duv(reg))
box('pf', -8, -2.5, -7.965, -1.75, .95, 1.75, C['wood'], .01, 1); wallpic(-7.96, -2.46, -1.79, .99, 1.71, 'poster', -1)

# ---------- туалет
def tub():
    x0, x1, z0, z1, h = -2.38, -.95, -4.44, -3.62, .58
    bm = bmesh.new(); N = 40
    def ring(k, y): 
        L = []
        for i in range(N):
            a = 2 * math.pi * i / N; e = 4.0; c, s = math.cos(a), math.sin(a); r = (abs(c) ** e + abs(s) ** e) ** (-1 / e); L.append(bm.verts.new(G((x0 + x1) / 2 + c * r * (x1 - x0) / 2 * k[0], y, (z0 + z1) / 2 + s * r * (z1 - z0) / 2 * k[1])))
        return L
    R = [ring((.9, .84), 0), ring((.96, .94), .12), ring((1, 1), h - .05), ring((1, 1), h), ring((.98, .965), h + .015), ring((.91, .85), h), ring((.88, .8), h - .12)]
    for a, b in zip(R, R[1:]):
        for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj('tub', bm), C['white'], angle=60)
    bm = bmesh.new(); w = [bm.verts.new(v) for v in [G((x0 + x1) / 2 + c * r * .64, h - .085, (z0 + z1) / 2 + s * r * .335) for c, s, r in [(math.cos(a), math.sin(a), (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25) for a in [2 * math.pi * i / N for i in range(N)]]]]; f = bm.faces.new(w); f.normal_update(); 
    if f.normal.z < 0: f.normal_flip()
    finish(new_obj('water', bm), '#7fd6e8', smooth=False); r2 = random.Random(2)
    for i in range(30): a = r2.random() * 6.28; q = r2.random() ** .5; ball('fo', (x0 + x1) / 2 + math.cos(a) * q * .56, h - .07, (z0 + z1) / 2 + math.sin(a) * q * .27, r2.uniform(.045, .1), '#ffffff', sy=.7, n=8)
tub(); tube('btap', [(-2.36, .62, -4.03), (-2.36, .8, -4.03), (-2.28, .84, -4.03), (-2.2, .8, -4.03)], .018, C['steel'], 8)
ball('dk', -1.35, .6, -3.95, .075, '#ffd23f', sy=.8, sz=.8, n=14); ball('dkh', -1.3, .69, -3.93, .048, '#ffd23f', n=12); ball('dkb', -1.245, .685, -3.915, .02, '#ff8a2a', sy=.5, n=8)
# раковина и зеркало
lathe('ped', -.38, 0, -4.27, [(.13, 0), (.1, .05), (.075, .3), (.1, .66)], C['white'], 20); lathe('bas', -.38, .62, -4.24, [(0, 0), (.1, .01), (.22, .12), (.27, .19), (.275, .21), (.25, .21), (.18, .12), (0, .08)], C['white'], 28); tube('stp', [(-.38, .82, -4.43), (-.38, .96, -4.43), (-.38, .98, -4.36), (-.38, .94, -4.3)], .014, C['steel'], 8)
cyl('mrf', -.38, 1.38, -4.485, .27, .03, C['brass'], n=32, axis='z', bev=.01); cyl('mr', -.38, 1.38, -4.466, .24, .006, '#cfeaf2', n=32, axis='z', bev=0, emit=.25)
box('ml', -.62, -4.5, -.14, -4.44, 1.74, 1.79, '#fff4dc', .015, 2, emit=6)
cyl('cup', -.17, .83, -4.34, .028, .07, '#5ac3e0', n=12); [box('tb', -.18 + i * .02, -4.35, -.172 + i * .02, -4.342, .87, 1.0, c, .002, 1) for i, c in enumerate(('#ff6b5a', '#ffd23f'))]
# стиралка
box('wm', .2, -4.45, .78, -3.88, .02, .82, C['white'], .03, 3); cyl('wmr', .49, .42, -3.875, .2, .03, C['steel'], n=30, axis='z', bev=.01); cyl('wmg', .49, .42, -3.857, .155, .02, '#2b3550', n=30, axis='z', bev=.008); [ball('wmc', .49 + .08 * math.cos(a), .4 + .07 * math.sin(a), -3.86, .05, c, sz=.3, n=8) for a, c in ((.3, '#ff8a5a'), (2.2, '#5ac3e0'), (4.2, '#ffd23f'))]; box('wmp', .24, -3.885, .74, -3.872, .7, .78, '#dfe5ea', .005, 1); cyl('wmk', .66, .74, -3.87, .03, .02, '#8d97a0', n=14, axis='z', bev=.004); box('wml', .28, -3.872, .44, -3.866, .72, .76, '#57ffb0', .002, 1, emit=3)
[cyl('bt', .3 + i * .1, .82, -4.3, r, h, c, n=12) for i, (r, h, c) in enumerate(((.035, .2, '#ff6b9c'), (.03, .16, '#5a8dff'), (.04, .13, '#8bd15a')))]
# унитаз
sx, sz = 1.38, -3.55
box('tank', sx - .24, -4.46, sx + .24, -4.2, .42, .86, C['white'], .04, 3); box('tankl', sx - .26, -4.47, sx + .26, -4.18, .86, .91, C['white'], .02, 3); cyl('btn', sx, .91, -4.32, .035, .014, C['steel'], n=16, bev=.005)
def bowlobj():
    bm = bmesh.new(); N = 32; R = []
    for y, w, d, zc in ((0, .15, .2, -3.86), (.04, .15, .2, -3.86), (.16, .11, .17, -3.84), (.28, .15, .24, -3.79), (.37, .2, .32, -3.74), (.405, .205, .33, -3.735)):
        R.append([bm.verts.new(G(sx + math.cos(a) * w, y, zc + math.sin(a) * d * (1.0 if math.sin(a) > 0 else .85))) for a in [2 * math.pi * i / N for i in range(N)]])
    for a, b in zip(R, R[1:]):
        for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj('bowl', bm), C['white'], angle=60)
    bm = bmesh.new(); R = []
    for y, k in ((.405, .97), (.415, 1.02), (.44, 1.02), (.452, .97)): R.append([bm.verts.new(G(sx + math.cos(a) * .215 * k, y, -3.735 + math.sin(a) * .335 * k * (1.0 if math.sin(a) > 0 else .85))) for a in [2 * math.pi * i / N for i in range(N)]])
    for a, b in zip(R, R[1:]):
        for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(new_obj('lid', bm), '#ffb02e', angle=50)
bowlobj()
quad('bmat', [(.85, .007, -2.35), (1.9, .007, -2.35), (1.9, .007, -3.12), (.85, .007, -3.12)], '#ffffff', 'decal', duv('bathmat'))
def roll(x, y, z, r=.055, h=.1): cyl('tpr', x, y, z, r, h, '#fffdf8', n=18, bev=.012); cyl('tpc', x, y + h - .001, z, r * .38, .004, '#c9a47a', n=12, bev=0)
for i, (dx, lv) in enumerate(((-.12, 0), (0, 0), (.12, 0), (-.06, 1), (.06, 1), (0, 2))): roll(2.12 + dx * .95, lv * .1, -4.28)
for i, (dx, lv) in enumerate(((-.06, 0), (.06, 0), (0, 1))): roll(2.12 + dx * .95, lv * .1, -4.13)
cyl('plr', 2.2, .02, -3.35, .075, .07, '#c33a2f', r2=.045, n=18, bev=.01); cyl('pls', 2.2, .08, -3.35, .014, .4, '#d9a86a', n=8, bev=0)
box('twr', 1.75, -4.5, 2.3, -4.47, 1.34, 1.37, C['steel'], .008, 1); box('tw', 1.82, -4.475, 2.2, -4.44, .92, 1.38, '#53c2c4', .015, 2); box('tw2', 1.82, -4.478, 2.2, -4.436, .98, 1.02, '#fff6ea', .003, 1)
quad('bp', [(.95, 1.72, -4.49), (1.29, 1.72, -4.49), (1.29, 2.2, -4.49), (.95, 2.2, -4.49)], '#ffffff', 'decal', duv('poster')) if False else None

# ---------- коридор
box('bn', -.85, 1.35, .85, 1.9, .27, .4, '#1f8a86', .05, 4); [ball('bb', -.55 + i * .55, .405, 1.625, .022, C['brass'], sy=.5, n=8) for i in range(3)]; box('bnf', -.82, 1.38, .82, 1.87, .22, .28, '#7d4a26', .01, 1)
for x in (-.74, .74):
    for z in (1.44, 1.81): cyl('bl', x, 0, z, .018, .23, '#7d4a26', r2=.028, n=10, bev=0)
box('sr1', 1.35, 4.12, 2.4, 4.48, .05, .08, C['wood'], .006, 1); box('sr2', 1.35, 4.12, 2.4, 4.48, .34, .37, C['wood'], .006, 1); [box('srs', x, 4.12, x + .03, 4.48, 0, .37, '#7d4a26', .005, 1) for x in (1.35, 2.37)]
def shoe(x, y, z, col, sole='#fff', a=0): L = [box('ss', x - .045, z - .13, x + .045, z + .13, y, y + .03, '#ffffff' if len(sole) < 5 else sole, .014, 2), box('su', x - .04, z - .12, x + .04, z + .11, y + .025, y + .085, col, .03, 3), box('sh', x - .036, z - .12, x + .036, z - .02, y + .06, y + .125, col, .022, 2)]; parent_rot(L, x, z, a)
for i, (c, l) in enumerate((('#ff8a3d', '#ffffff'), ('#2b2a33', '#ffffff'), ('#35c9e8', '#ffffff'), ('#d8402f', '#2b2a33'))):
    for k in (0, .1): shoe(1.48 + i * .24 + k, .372, 4.3, c, l, 0.08 if k else -.06)
quad('mat', [(-.38, .008, 4.36), (1.08, .008, 4.36), (1.08, .008, 3.66), (-.38, .008, 3.66)], '#ffffff', 'decal', duv('mat')); quad('drug', [(-.95, .006, -.72), (.95, .006, -.72), (.95, .006, -1.5), (-.95, .006, -1.5)], '#ffffff', 'decal', duv('kilim'))
# док пылесоса у левой перегородки
box('dkb', -2.38, 3.8, -2.24, 4.24, 0, .34, '#e9ecef', .03, 3); box('dkp', -2.3, 3.72, -1.5, 4.32, 0, .014, '#3b4152', .006, 2); box('dkl', -2.238, 3.92, -2.23, 4.12, .24, .27, '#57ffb0', .002, 1, emit=5)

# ---------- зал
quad('rug', [(3.3, .008, -.75), (6.4, .008, -.75), (6.4, .008, -3.3), (3.3, .008, -3.3)], '#ffffff', 'decal', duv('rug'))
lx, lz = 4.85, -2.1; cyl('lt', lx, .26, lz, .74, .05, '#b0713d', n=44, bev=.018, seg=3); cyl('ltr', lx, .309, lz, .66, .004, '#c98a50', n=44, bev=0); [cyl('ltl', lx + .5 * math.cos(a), 0, lz + .5 * math.sin(a), .05, .27, '#7d4a26', r2=.035, n=12, bev=0) for a in (.785, 2.356, 3.927, 5.498)]
teapot(lx - .05, .312, lz - .1, 1.25, '#2f6fb0', 2.4); [bowl(lx + .42 * math.cos(a), .312, lz + .42 * math.sin(a), .07, '#fff8ea') for a in (.6, 2.0, 3.5, 5.2)]
lathe('d2', lx + .22, .312, lz + .2, [(0, 0), (.1, 0), (.17, .035), (.175, .04), (.11, .012), (0, .01)], '#f1dfb8', 24); [ball('bs', lx + .22 + rnd.uniform(-.09, .09), .35 + (i > 8) * .036, lz + .2 + rnd.uniform(-.09, .09), .037, rnd.choice(['#e0a04a', '#d8933c', '#e8ae5c']), sy=.85, n=9) for i in range(14)]
lathe('d3', lx - .3, .312, lz + .25, [(0, 0), (.05, 0), (.085, .04), (.06, .015), (0, .01)], '#c9414b', 18); [ball('cd', lx - .3 + rnd.uniform(-.04, .04), .345, lz + .25 + rnd.uniform(-.04, .04), .018, c, n=7) for c in ('#ffd23f', '#5aa9ff', '#ff6b9c', '#8bd15a', '#ff8a2a')]
# көрпе вокруг столика
def korpe(x0, z0, x1, z1, col, reg):
    box('kp', x0, z0, x1, z1, .008, .075, col, .03, 3); w = .05; a, b, c, d = duv(reg); y = .077; P = [(x0 + w, y, z1 - w), (x1 - w, y, z1 - w), (x1 - w, y, z0 + w), (x0 + w, y, z0 + w)]; quad('kp2', P, '#ffffff', 'decal', (a, b, c, d) if x1 - x0 > z1 - z0 else (b, c, d, a))
korpe(3.75, -3.4, 5.95, -2.98, '#1d5f5c', 'kilim'); korpe(3.42, -2.8, 3.86, -1.3, '#1d5f5c', 'kilim'); korpe(5.84, -2.8, 6.28, -1.3, '#1d5f5c', 'kilim')
pillow('kpp', 3.95, .15, -3.2, .5, .34, .2, '#e0503e', (0, .2, 0)); pillow('kpp', 5.75, .15, -3.2, .5, .34, .2, '#2f8a6b', (0, -.25, 0))
# телевизор и ковёр на стене
quad('wr', [(3.45, .72, -4.485), (5.75, .72, -4.485), (5.75, 2.12, -4.485), (3.45, 2.12, -4.485)], '#ffffff', 'decal', duv('wallrug')); box('wrr', 3.4, -4.5, 5.8, -4.46, 2.11, 2.14, C['brass'], .01, 1)
box('ts', 3.55, -4.48, 5.65, -4.07, .1, .46, '#8a5530', .012, 2); box('tst', 3.53, -4.5, 5.67, -4.05, .46, .5, '#6b3f22', .01, 2); [box('tsd', 3.6 + i * .69, -4.072, 4.23 + i * .69, -4.055, .14, .42, '#a5673a', .008, 1) for i in range(3)]; [cyl('tsl', x, 0, -4.27, .025, .1, '#4a2c18', n=8, bev=0) for x in (3.7, 5.5)]
box('tv', 3.98, -4.36, 5.22, -4.31, .58, 1.31, '#16161e', .02, 2); quad('tvs', [(4.02, .62, -4.303), (5.18, .62, -4.303), (5.18, 1.27, -4.303), (4.02, 1.27, -4.303)], '#ffffff', 'decal', duv('tv'), emit=1.7); box('tvf', 4.4, -4.42, 4.8, -4.24, .5, .52, '#16161e', .006, 1); box('tvn', 4.55, -4.36, 4.65, -4.32, .5, .6, '#16161e', .006, 1)
box('con', 5.28, -4.36, 5.42, -4.14, .5, .56, '#f4f6f8', .012, 2); box('gp', 3.72, -4.25, 3.86, -4.17, .5, .535, '#2b2f3a', .015, 2)
# торшер
cyl('flb', 2.95, 0, -4.2, .15, .03, '#2b2a33', n=22); cyl('flp', 2.95, .03, -4.2, .014, 1.36, C['brass'], n=8, bev=0); lathe('fls', 2.95, 1.36, -4.2, [(.21, 0), (.145, .3)], '#ffcf8a', 26, emit=2.6); cyl('flt', 2.95, 1.65, -4.2, .143, .01, '#fff0cc', n=26, bev=0, emit=4)
# компьютерный стол
box('dt', 6.1, -4.5, 8, -3.75, .72, .77, '#2b2f3a', .012, 2); [box('dl', x, -4.45, x + .06, -3.8, 0, .72, '#1b1e27', .008, 1) for x in (6.14, 7.88)]; box('dled', 6.1, -3.752, 8, -3.745, .725, .74, '#ff3fb4', .002, 1, emit=4.5)
box('mon', 6.62, -4.3, 7.5, -4.26, .93, 1.44, '#101016', .015, 2); quad('ms', [(6.65, .96, -4.254), (7.47, .96, -4.254), (7.47, 1.41, -4.254), (6.65, 1.41, -4.254)], '#ffffff', 'decal', duv('pc'), emit=1.5); box('mst', 7.0, -4.34, 7.12, -4.3, .77, 1.0, '#101016', .006, 1); box('msb', 6.88, -4.4, 7.24, -4.2, .77, .782, '#101016', .006, 1)
box('kb', 6.7, -4.02, 7.22, -3.86, .77, .79, '#20232e', .008, 1); [box('kk', 6.72 + i * .042, -4.0 + j * .036, 6.755 + i * .042, -3.973 + j * .036, .79, .8, ('#ff3fb4', '#a05bff', '#4a7bff', '#35c9e8')[(i + j) % 4], 0, 0, emit=.8) for i in range(11) for j in range(4)]; box('mp', 7.27, -4.06, 7.6, -3.8, .77, .775, '#101016', .003, 1); ball('ms', 7.42, .785, -3.93, .035, '#f4f6f8', sy=.6, sz=1.5, n=10)
box('pcb', 7.62, -4.4, 7.92, -3.92, .77, 1.27, '#14161d', .02, 2); box('pcg', 7.67, -3.922, 7.87, -3.914, .82, 1.22, '#6b3fff', .004, 1, emit=2.4); [cyl('pcf', 7.77, .92 + i * .17, -3.91, .06, .006, '#35e0ff', n=18, axis='z', bev=0, emit=3) for i in range(2)]
box('hs', 6.3, -4.2, 6.36, -4.1, .77, 1.05, '#2b2f3a', .01, 1); tube('hsb', [(6.24, .92, -4.15), (6.25, 1.06, -4.15), (6.33, 1.1, -4.15), (6.41, 1.06, -4.15), (6.42, .92, -4.15)], .014, '#ff8a3d', 8); [ball('hsc', x, .92, -4.15, .045, '#ff8a3d', sx=.55, n=10) for x in (6.24, 6.42)]
for x, r in ((6.35, 'poster2'), (7.45, 'poster')): quad('ps', [(x, 1.5, -4.49), (x + .5, 1.5, -4.49), (x + .5, 2.2, -4.49), (x, 2.2, -4.49)], '#ffffff', 'decal', duv(r))
box('nled', 6.15, -4.5, 7.95, -4.48, 1.44, 1.455, '#ff3fb4', .002, 1, emit=5) if False else None
# кресло
gx, gz = 7.05, -3.28; L = [box('gs', gx - .24, gz - .23, gx + .24, gz + .23, .42, .52, '#23262f', .045, 3), box('gb', gx - .22, gz + .17, gx + .22, gz + .28, .54, 1.2, '#23262f', .05, 4), box('gb2', gx - .09, gz + .265, gx + .09, gz + .292, .6, 1.14, '#ff8a3d', .012, 1), box('gh', gx - .12, gz + .12, gx + .12, gz + .19, .98, 1.12, '#ff8a3d', .03, 3)] + [box('ga', gx + k * .27 - .03, gz - .13, gx + k * .27 + .03, gz + .15, .66, .7, '#3a3f4d', .015, 2) for k in (-1, 1)] + [box('gap', gx + k * .27 - .015, gz - .02, gx + k * .27 + .015, gz + .04, .5, .67, '#3a3f4d', .005, 1) for k in (-1, 1)] + [cyl('gc', gx, .1, gz, .03, .33, '#8d97a0', n=10, bev=0)]
for i in range(5): a = i * 1.2566; L += [box('gl', gx - .02, gz - .02, gx + .02, gz + .28, .06, .1, '#3a3f4d', .01, 1)]; parent_rot([L[-1]], gx, gz, a); L += [ball('gw', gx + .27 * math.sin(-a), .035, gz + .27 * math.cos(-a), .035, '#14161d', n=8)]
parent_rot(L, gx, gz, -.75)
# диван
x0, x1, z0, z1 = 3.6, 6.1, -.35, .6; box('so', x0 + .02, z0 + .02, x1 - .02, z1 - .02, .07, .3, '#d8952a', .05, 3)
for k in range(2): a = x0 + .2 + k * (x1 - x0 - .4) / 2; box('sc', a + .008, z0 - .02, a + (x1 - x0 - .4) / 2 - .008, z1 - .22, .27, .5, '#efae3a', .07, 4)
box('sbk', x0 + .04, z1 - .25, x1 - .04, z1 - .012, .2, .56, '#d8952a', .08, 4); [box('sa', a, z0, a + .21, z1, .08, .54, '#e19e2f', .07, 4) for a in (x0, x1 - .21)]
for x in (x0 + .12, x1 - .12):
    for z in (z0 + .1, z1 - .1): cyl('sol', x, 0, z, .02, .08, '#4a2c18', n=8, bev=0)
box('pl', 5.05, -.375, 5.6, .52, .5, .512, '#ffffff', .003, 1, 'decal'); u = duv('plaid'); ob = bpy.data.objects['pl'] if 'pl' in bpy.data.objects else None
for p in ob.data.polygons:
    for li in p.loop_indices: c = ob.data.vertices[ob.data.loops[li].vertex_index].co; ob.data.uv_layers['UVMap'].data[li].uv = (u[0][0] + (c.x / .55 + .5) * (u[1][0] - u[0][0]), u[0][1] + (c.y / .9 + .5) * (u[2][1] - u[0][1]))
# пальма в кадке
px, pz = 7.55, 1.2; lathe('ptp', px, 0, pz, [(0, 0), (.2, 0), (.215, .02), (.27, .36), (.285, .38), (.285, .42), (.25, .42), (.24, .37), (0, .36)], '#e8e0d2', 26); cyl('psl', px, .345, pz, .235, .02, '#4a3222', n=24, bev=0)
def leaf(x, y, z, L, w, ang, el, col):
    bm = bmesh.new(); n = 8; A = []
    for i in range(n + 1):
        t = i / n; e = el - t * 1.25; W = w * math.sin(math.pi * min(1, t * .93 + .07)) ** .8
        if i == 0: p = Vector((0, 0, 0)); 
        else: p = A[-1][3] + Vector((math.cos(e), 0, math.sin(e))) * (L / n)
        up = Vector((-math.sin(e), 0, math.cos(e))); A.append((bm.verts.new(p + Vector((0, W, 0)) + up * W * .3), bm.verts.new(p), bm.verts.new(p + Vector((0, -W, 0)) + up * W * .3), p.copy()))
    for a, b in zip(A, A[1:]): bm.faces.new((a[0], a[1], b[1], b[0])); bm.faces.new((a[1], a[2], b[2], b[1]))
    g = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); [f.normal_flip() for f in g['geom'] if isinstance(f, bmesh.types.BMFace)]; [setattr(v, 'co', v.co - Vector((0, 0, .003))) for v in g['geom'] if isinstance(v, bmesh.types.BMVert)]
    ob = new_obj('lf', bm); ob.location = G(x, y, z); ob.rotation_euler[2] = ang; finish(ob, col, angle=180)
r3 = random.Random(11)
for i in range(17): a = i * 2.4; el = 1.35 - i * .055; leaf(px, .4 + i * .012, pz, .62 + r3.uniform(-.06, .16), .085, a, el, r3.choice(['#3f9a55', '#4fae63', '#348a4c', '#63bd6e']))
# ворота
for z in (2.4, 3.9): tube('gp', [(7.5, 0, z), (7.5, .9, z)], .03, '#ffffff', 8); tube('gd', [(7.5, .9, z), (7.75, .62, z), (7.93, 0, z)], .018, '#ffffff', 6)
tube('gt', [(7.5, .9, 2.4), (7.5, .9, 3.15), (7.5, .9, 3.9)], .03, '#ffffff', 8)
for i in range(11): z = 2.4 + i * .15; tube('gn', [(7.5, .9, z), (7.75, .62, z), (7.93, 0, z)], .006, '#e8eef4', 4)
for t in (.2, .4, .6, .8, 1): x, y = (7.5 + t * 2 * .25, .9 - t * 2 * .28) if t <= .5 else (7.75 + (t - .5) * 2 * .18, .62 - (t - .5) * 2 * .62); tube('gm', [(x, y, 2.4), (x, y, 3.15), (x, y, 3.9)], .006, '#e8eef4', 4)
quad('ptc', [(4.95, .007, 4.12), (7.42, .007, 4.12), (7.42, .007, 2.2), (4.95, .007, 2.2)], '#ffffff', 'decal', duv('pitch'))
for z, c, t in ((3.0, '#5aa9c9', '#8a5a2c'), (3.32, '#ff8a5a', '#bfe6f2')): lathe('cb', -7.72, 0, z, [(.13, 0), (.14, .01), (.115, .055), (.1, .055), (.09, .03), (0, .03)], c, 20); cyl('cbf', -7.72, .03, z, .092, .008, t, n=16, bev=0)
# окно в зале, полка
def winside(z0, z1, y0, y1, x=8.0):
    wallpic(x - .012, z0, z1, y0, y1, 'window', 1); o = bpy.context.scene.collection.objects[-1]; finish(o, '#ffffff', 'decal', smooth=False, emit=-1.2); t = .05
    for a in ((z0 - t, z1 + t, y0 - t, y0), (z0 - t, z1 + t, y1, y1 + t), (z0 - t, z0, y0, y1), (z1, z1 + t, y0, y1), ((z0 + z1) / 2 - .02, (z0 + z1) / 2 + .02, y0, y1)): box('wf', x - .05, a[0], x, a[1], a[2], a[3], C['white'], .01, 1)
    box('sill', x - .16, z0 - .1, x, z1 + .1, y0 - .08, y0 - .045, C['white'], .012, 2)
winside(-2.95, -1.55, .92, 1.68)
box('shf', 7.76, -1.1, 8, -.1, 1.05, 1.085, C['wood'], .008, 1); [box('bk', 7.8, -1.05 + i * .06, 7.98, -1.0 + i * .06, 1.085, 1.085 + h, c, .004, 1) for i, (h, c) in enumerate(((.24, '#c9414b'), (.2, '#e8b04a'), (.26, '#3b8f6b'), (.22, '#2f6f9f'), (.25, '#f1dfb8'), (.21, '#7a4fa3')))]
lathe('cupg', 7.88, 1.085, -.45, [(0, 0), (.06, 0), (.06, .02), (.018, .04), (.018, .1), (.07, .16), (.085, .25), (.075, .25), (.0, .17)], '#ffcf3f', 20)
lathe('cupg', 7.88, 1.085, -.25, [(0, 0), (.045, 0), (.045, .015), (.014, .03), (.014, .075), (.05, .12), (.062, .19), (.055, .19), (.0, .13)], '#d5dbe2', 18)

ALL = [o for o in bpy.context.scene.collection.objects if o.type == 'MESH']; apply_all(ALL)
from collections import Counter
cn = Counter(); [cn.update({o.name.split('.')[0]: len(o.data.polygons)}) for o in ALL]; print(cn.most_common(28)) if MODE == 'bake' else 0
print('объектов', len(ALL), 'граней', sum(len(o.data.polygons) for o in ALL))

# ---------- материалы Blender
def setup_mats(state):
    for n, m in MATS.items():
        nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); vc = nt.nodes.new('ShaderNodeAttribute'); vc.attribute_name = 'Col'; col = vc.outputs['Color']
        if n != 'plain':
            t = nt.nodes.new('ShaderNodeTexImage'); f = f'{TEX}/{n}.png'; t.image = bpy.data.images.load(os.path.abspath(f), check_existing=True); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; A = [i for i in mx.inputs if i.name == 'A' and i.type == 'RGBA'][0]; B = [i for i in mx.inputs if i.name == 'B' and i.type == 'RGBA'][0]; nt.links.new(t.outputs[0], A); nt.links.new(vc.outputs['Color'], B); col = [x for x in mx.outputs if x.type == 'RGBA'][0]
        nt.links.new(col, d.inputs[0]); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(col, e.inputs[0]); a = nt.nodes.new('ShaderNodeAdd' 'Shader'); k = nt.nodes.new('ShaderNodeMath'); 
        # emit > 0 — от сети; < 0 — светит всегда
        if state == 'on': k.operation = 'ABSOLUTE'; nt.links.new(vc.outputs['Alpha'], k.inputs[0])
        else: k.operation = 'MAXIMUM'; q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = -1; nt.links.new(vc.outputs['Alpha'], q.inputs[0]); nt.links.new(q.outputs[0], k.inputs[0]); k.inputs[1].default_value = 0
        nt.links.new(k.outputs[0], e.inputs[1]); nt.links.new(d.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], o.inputs[0])
LIGHTS = []
def light(kind, x, y, z, col, power, size=.3, target=None, size2=None):
    l = bpy.data.lights.new('l', kind); l.color = lin(col); l.energy = power; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = G(x, y, z); LIGHTS.append(o)
    if kind == 'AREA': l.shape = 'RECTANGLE' if size2 else 'DISK'; l.size = size; l.size_y = size2 or size
    elif kind == 'POINT': l.shadow_soft_size = size
    elif kind == 'SUN': l.angle = size
    if target: v = G(*target) - G(x, y, z); o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
def lights(state):
    for o in LIGHTS: bpy.data.objects.remove(o)
    LIGHTS.clear(); w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); wo = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], wo.inputs[0])
    if state == 'on':
        bg.inputs[0].default_value = (*lin('#8d9be0'), 1); bg.inputs[1].default_value = .34
        light('AREA', -5.2, 2.7, -.6, '#ffcf96', 120, 1.0, (-5.2, 0, -.6)); light('AREA', -5.6, 2.7, 2.7, '#ffd7a6', 52, .9, (-5.6, 0, 2.7)); light('AREA', -4.2, 1.5, -4.2, '#fff0d0', 7, .5, (-4.2, 0, -4.0))
        light('AREA', 0, 2.8, 1.6, '#ffdcae', 95, 1.0, (0, 0, 1.6)); light('AREA', 0, 2.5, -3.2, '#fff6ee', 60, .9, (0, 0, -3.1))
        light('POINT', 2.95, 1.52, -4.15, '#ffb765', 42, .12); light('AREA', 5.0, 2.7, .9, '#ffc98f', 78, 1.1, (5.0, 0, .9)); light('AREA', 5.6, 2.6, 3.4, '#ffd7a6', 40, .9, (5.6, 0, 3.4)); light('AREA', 4.6, .95, -4.2, '#7ee08a', 12, 1.0, (4.6, .6, 0), .6)
        light('AREA', 7.0, .69, -3.7, '#ff4fc0', 13, 1.7, (7.0, 0, -3.1), .1); light('AREA', 7.05, 1.18, -4.2, '#9fd0ff', 9, .7, (7.05, .8, 0), .4)
        light('AREA', -5.4, 1.66, -4.35, '#7fa4ff', 10, 1.2, (-5.4, .4, -1), .7); light('AREA', 7.9, 1.3, -2.25, '#7fa4ff', 12, 1.2, (3, 0, -2), .7)
    else:
        bg.inputs[0].default_value = (*lin('#5e7ae0'), 1); bg.inputs[1].default_value = .2
        light('SUN', 5, 9, -7, '#9db8ff', 1.15, .04, (0, 0, 0)); light('AREA', -5.4, 1.66, -4.35, '#9fbcff', 40, 1.2, (-5.4, 0, -1.5), .7); light('AREA', 7.9, 1.3, -2.25, '#9fbcff', 46, 1.2, (3, 0, -1.6), .7)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 4; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'AUTO'; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
def camera(x, y, z, tx, ty, tz, fov):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = G(x, y, z); o.rotation_euler = (G(tx, ty, tz) - G(x, y, z)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); sc.camera = o
def render(f, w, h): sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = os.path.abspath(f); sc.render.image_settings.file_format = 'PNG'; sc.cycles.use_denoising = True; bpy.ops.render.render(write_still=True)
if MODE == 'close':
    setup_mats('on'); lights('on')
    for i, c in enumerate(((-5.4, 6.2, 4.6, -5.4, .4, -1.9, 38), (0.2, 4.6, 2.6, .1, .3, -3.0, 40), (5.2, 6.2, 4.4, 5.2, .4, -2.0, 40))): camera(*c); render(f'/tmp/work/close{i}.png', 900, 620)
if MODE == 'preview':
    camera(0, 15.2, 12.3, 0, 0, -.35, 30)
    for s in (sys.argv[2:] or ['on']): setup_mats(s); lights(s); sc.view_settings.view_transform = 'AgX' if False else 'Standard'; render(f'/tmp/work/flat_{s}.png', 1280, 620)

if MODE == 'bake':
    states = sys.argv[2].split(',') if len(sys.argv) > 2 else ['on', 'off']
    # видимое отдельно от того, что камера никогда не увидит (но оно отбрасывает тени и отражает свет)
    cams = [G(*c) for c in ((-11, 7, 9), (11, 7, 9), (0, 16, 13), (0, 5, 14), (-6, 12, 3), (6, 12, 3), (0, 2.6, 5), (0, 14, -1))]
    bpy.ops.object.select_all(action='DESELECT'); hid = []
    for o in ALL:
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); H = []
        for f in bm.faces:
            c, n = f.calc_center_median(), f.normal
            if c.z < .012 and n.z < -.5: H.append(f.index); continue
            if o.name == 'slab' and n.z > .7: H.append(f.index); continue
            if not any((k - c).dot(n) > 0.02 * (k - c).length for k in cams): H.append(f.index)
        if H:
            h2 = o.copy(); h2.data = me.copy(); sc.collection.objects.link(h2); hs = set(H); b2 = bmesh.new(); b2.from_mesh(h2.data); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in hs], context='FACES'); b2.to_mesh(h2.data); b2.free(); hid.append(h2)
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in H], context='FACES'); bm.to_mesh(me)
        bm.free()
    vis = [o for o in ALL if len(o.data.polygons)]; [bpy.data.objects.remove(o) for o in ALL if not len(o.data.polygons)]
    if hid: join(hid, 'hidden')
    F = join(vis, 'flat'); me = F.data; me.uv_layers.new(name='LM'); me.uv_layers.active = me.uv_layers['LM']; print('видимых граней', len(me.polygons), 'площадь', round(sum(p.area for p in me.polygons), 1))
    bpy.ops.object.select_all(action='DESELECT'); F.select_set(True); bpy.context.view_layer.objects.active = F; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=1.6 / RES, shape_method='AABB' if len(me.polygons) > 60000 else 'CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); 
    A = 0
    for p in me.polygons: q = uv[p.loop_start:p.loop_start + p.loop_total]; A += .5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1)))
    print('заполнение развёртки', round(A, 3), 'пикс/м', round(math.sqrt(A * RES * RES / sum(p.area for p in me.polygons)), 1)); me.uv_layers['UVMap'].active_render = True
    P = pack_mesh(F, 'LM'); np.savez_compressed(f'{OUT}/flat_mesh.npz', **{f'{k}__v': v[0] for k, v in P.items()}, **{f'{k}__i': v[1] for k, v in P.items()}); print({k: (v[0].shape, len(v[1]) // 3) for k, v in P.items()})
    import time
    for s in states:
        t = time.time(); setup_mats(s); lights(s); im = bpy.data.images.new('bk_' + s, RES, RES, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)
        for m in MATS.values(): nt = m.node_tree; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn; tn.select = True; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'LM'; nt.links.new(u.outputs[0], tn.inputs[0])
        sc.cycles.use_denoising = False; bpy.ops.object.select_all(action='DESELECT'); F.select_set(True); bpy.context.view_layer.objects.active = F; me.uv_layers.active = me.uv_layers['LM']
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, target='IMAGE_TEXTURES')
        px = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(px); np.save(f'{OUT}/lm_{s}.npy', px.reshape(RES, RES, 4)); print(s, 'запечено за', round(time.time() - t), 'с', 'среднее', px.reshape(-1, 4)[px.reshape(-1, 4)[:, 3] > 0][:, :3].mean(0))
