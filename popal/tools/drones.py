# Дроны для режима «Дроны». Морда смотрит в -Y (в игре это сторона игрока), Z вверх, сантиметры.
import math
from kit import *
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
RZ = lambda a: Matrix.Rotation(R(a), 4, 'Z'); RX = lambda a: Matrix.Rotation(R(a), 4, 'X'); RY = lambda a: Matrix.Rotation(R(a), 4, 'Y'); SZ = lambda k: Matrix.Scale(k, 4, (0, 0, 1))
def duct(g, x, y, z, r=8.4, h=3.4, mat='paint2', struts=3, a0=30):
    """кольцо винта со ступицей и растяжками"""
    k = h / 3.4; P = [(-1.7 * k, r - .85), (-1.7 * k, r - .35), (-1.0 * k, r + .05), (.5 * k, r + .1), (1.4 * k, r - .1), (1.85 * k, r - .5), (1.6 * k, r - .92), (.6 * k, r - 1.05), (-.8 * k, r - 1.0)]
    g.lathe(P, mat=mat, n=40, axis='z', at=(x, y, z), ang=24); g.lathe([(1.5 * k, r - .42), (1.78 * k, r - .3), (1.98 * k, r - .5), (1.85 * k, r - .72)], mat='acc', n=40, axis='z', at=(x, y, z))
    hr = max(1.3, r * .19); g.lathe([(-1.5 * k, 0), (-1.5 * k, hr * .8), (-1.1 * k, hr), (.2 * k, hr), (.45 * k, hr * .85), (.45 * k, 0)], mat='dark', n=18, axis='z', at=(x, y, z))
    for i in range(struts): o = g.prof([(hr * .7, -1.25 * k), (r - .7, -1.35 * k), (r - .7, -.75 * k), (hr * .7, -.35 * k)], .34 + r * .03, mat='dark', bev=.06); g.move(o, T(x, y, z) @ RZ(a0 + i * 360 / struts))
def rotor(g, x, y, z, r, n=3, h=3.4):
    """один винт: в игре его ставят во все кольца"""
    k = h / 3.4; hr = max(1.3, r * .19)
    for i in range(n): o = g.sect([(-r * .11, -.05), (r * .11, -.09), (r * .11, .03), (-r * .11, .09)], hr * .6, r - 1.25, mat='black', grp='mag', bev=0, end=(.62, .8)); g.move(o, T(x, y, z + .75 * k) @ RZ(i * 360 / n) @ RY(17))
    g.lathe([(.45 * k, 0), (.45 * k, hr * .82), (.8 * k, hr * .8), (1.15 * k, hr * .5), (1.28 * k, 0)], mat='acc', grp='mag', n=14, axis='z', at=(x, y, z)); g.rc = (x, y, z)
# ---------- «Шмель»: мелкий и шустрый ----------
def shmel():
    g = Gun('shmel'); q = SZ(.82)
    b = g.lathe([(-8.4, 0), (-8.2, 2.7), (-7.0, 4.7), (-4.6, 6.2), (-1.0, 7.0), (3.0, 6.7), (7.0, 5.2), (10.2, 3.0), (11.6, 1.2), (11.8, 0)], mat='paint', n=36, ang=16); g.move(b, q)
    c = []
    for s in (1, -1):
        for i in range(4): w = g.box(-1.2, 1.2, -.24, .24, -2.0, 2.0, bev=0); g.move(w, T(s * 6.9, 2.2 + i * 1.15, .4) @ RX(-22)); c.append(w)     # жабры
    c.append(g.move(g.tube(-1.15, -.85, 9, 6.62, bev=0), q)); c.append(g.box(-.12, .12, -8, 12, 4.95, 8, bev=0)); g.cut(b, c)
    v = g.lathe([(-8.9, 2.9), (-8.3, 4.35), (-6.6, 5.85), (-3.6, 7.05), (-2.7, 7.12), (-2.7, 6.5), (-6.2, 5.2), (-7.8, 3.6), (-8.3, 2.7)], mat='poly', n=36, ang=20); g.move(v, q)   # маска
    for s in (1, -1): w = g.prof([(-6.6, 1.4, .2), (-3.6, 1.9, .2), (-3.5, 2.5, .2), (-6.4, 2.2, .2)], 1.6, x=s * 5.6, mat='glow', bev=.08); g.move(w, T(0, 0, 0))
    g.tube(-10.1, -7.4, 3.35, 2.5, mat='dark', n=36); g.tube(-10.35, -9.95, 3.1, 2.62, mat='acc', n=36); g.lathe([(-9.35, 0), (-9.25, .9), (-8.95, 1.7), (-8.4, 2.3), (-7.8, 2.45), (-7.4, 0)], mat='glow', n=30)
    for a in (45, 135, 225, 315): g.move(g.cyl(-10.2, -9.9, .22, mat='steel', bev=0, n=10), Matrix.Rotation(R(a), 4, 'Y') @ T(2.95, 0, 0))
    D = [(-15.2, -9.4, 3.2), (15.2, -9.4, 3.2), (-15.2, 10.6, 3.9), (15.2, 10.6, 3.9)]
    for (x, y, z) in D:
        L = math.hypot(x, y); a = math.degrees(math.atan2(y, x)) - 90; o = g.sect([(-1.35, -1.0, .3), (1.35, -1.0, .3), (1.0, 1.0, .3), (-1.0, 1.0, .3)], 4.6, L - 7.6, mat='poly', bev=.16, end=(.62, .62)); g.move(o, T(0, 0, z * .42) @ RZ(a) @ RX(4)); o = g.sect([(-.5, .7), (.5, .7), (.42, 1.22), (-.42, 1.22)], 5.4, L - 8.2, mat='acc', bev=.05, end=(.7, .72)); g.move(o, T(0, 0, z * .42) @ RZ(a) @ RX(4)); duct(g, x, y, z, a0=a + 90)
    rotor(g, *D[0], 8.4); g.rots = [(*p, 1) for p in D]
    # пушка снизу
    g.prof([(-4.6, -4.6, .4), (5.2, -4.4, .4), (4.4, -7.0, .6), (-3.8, -7.3, .6)], 4.6, mat='poly', bev=.3, seg=2); g.mz = []
    for s in (1, -1): g.cyl(-10.6, 0, .72, x=s * 1.35, z=-6.3, mat='dark', bev=0, n=20); g.tube(-11.6, -9.6, .98, .5, x=s * 1.35, z=-6.3, mat='steel', n=20); g.cyl(-10.9, -10.5, .5, x=s * 1.35, z=-6.3, mat='glow', bev=0, n=16); g.mz.append((s * 1.35, -11.6, -6.3))
    # хвост и усы
    g.prof([(5.4, 4.0), (12.4, 7.9, .4), (14.0, 7.6, .3), (11.4, 1.2)], .62, mat='paint', bev=.16)
    for s in (1, -1): o = g.cyl(0, 6.2, .13, mat='steel', bev=0, n=8); g.move(o, T(s * 2.4, -3.4, 5.0) @ RZ(s * -24) @ RX(58)); o = g.lathe([(6.0, 0), (6.1, .3), (6.45, .42), (6.8, .3), (6.95, 0)], mat='glow', n=12); g.move(o, T(s * 2.4, -3.4, 5.0) @ RZ(s * -24) @ RX(58))
    g.eye = (0, -9.2, 0, 2.6); g.size = 12; return g
# ---------- «Жук»: толстый и злой ----------
def zhuk():
    g = Gun('zhuk'); g.prof([(-12.6, .6, .8), (-11.0, 5.2, 1.2), (-3, 7.6, 2), (8.5, 6.6, 2), (14.0, 3.0, 1), (14.4, -1.2, 1), (9.5, -5.2, 1.4), (-6.5, -6.0, 1.4), (-11.8, -3.6, 1)], 17.5, mat='poly', bev=1.1, seg=3, taper=(.80, .84))
    # броня: спина, бока, челюсть
    p = g.prof([(-9.8, 5.7, .5), (-2.8, 8.0, 1.6), (8.8, 7.0, 1.6), (13.6, 3.9, .6), (14.6, 4.9, .5), (9.4, 8.7, 1.6), (-3.2, 9.8, 1.6), (-11.2, 7.0, .6)], 13.6, mat='paint', bev=.42, seg=2, taper=(.82, 1)); g.cut(p, [g.box(-1.6, 1.6, 1.0, 11, 8.1, 12, bev=0), g.box(-9, 9, -.7, -.3, 5, 12, bev=0)]); g.box(-1.5, 1.5, 1.2, 10.4, 6.6, 8.4, mat='dark', bev=.2)
    for i in range(6): o = g.box(-1.3, 1.3, 1.8 + i * 1.4, 2.5 + i * 1.4, 8.0, 8.75, mat='steel', bev=.08); g.move(o, Matrix())
    for s in (1, -1):
        o = g.prof([(-10.8, .4, .6), (-8.6, 4.4, .8), (6.0, 5.2, 1), (12.0, 2.2, .8), (11.4, -2.2, .8), (6.4, -4.0, 1), (-6.6, -4.6, 1), (-9.8, -2.8, .7)], 1.8, x=s * 9.6, mat='paint', bev=.42, seg=2); g.cut(o, [g.box(s * 9.6 - 3, s * 9.6 + 3, -.7, -.3, -9, 9, bev=0)] + [g.move(g.box(-2, 2, -.3, .3, -1.7, 1.7, bev=0), T(s * 10.4, 4.6 + i * 1.5, .6) @ RX(-24)) for i in range(4)])
        for (y, z) in ((-7.6, 1.6), (-7.0, -2.6), (2.0, 3.6), (2.0, -2.8)): g.pin(s * 10.5, y, z, r=.42, h=.18, side=1) if s > 0 else g.pin(10.5, y, z, r=.42, h=.18, side=-1)
        # злые брови
        o = g.sect([(-4.4, -.9, .3), (4.6, -.9, .3), (4.2, 1.1, .4), (-4.0, 1.1, .4)], -1.5, 1.5, mat='paint', bev=.3, seg=2); g.move(o, T(s * 3.6, -12.4, 4.4) @ RY(s * -19) @ RX(24))
        o = g.sect([(-2.4, -1.0, .3), (2.4, -1.0, .3), (1.9, 1.0, .4), (-1.9, 1.0, .4)], -1.3, 1.3, mat='paint', bev=.28, seg=2); g.move(o, T(s * 4.7, -12.2, -3.7) @ RY(s * 34) @ RX(-18))
        o = g.prof([(-12.6, -.5, .1), (-10.6, -.4, .1), (-10.6, .4, .1), (-12.4, .5, .1)], .5, x=s * 6.9, mat='glow', bev=.06)
    g.tube(-14.6, -9.5, 4.7, 3.5, mat='dark', n=32); g.tube(-15.0, -14.4, 4.4, 3.65, mat='steel', n=32); g.lathe([(-13.3, 0), (-13.2, 1.2), (-12.8, 2.3), (-12.1, 3.2), (-11.2, 3.5), (-10.5, 0)], mat='glow', n=24)
    for a in range(0, 360, 45): o = g.box(2.75, 3.75, -.35, .1, -.42, .42, mat='dark', bev=.06); g.move(o, T(0, -13.2, 0) @ Matrix.Rotation(R(a), 4, 'Y'))
    D = [(-24.5, -2.0, 4.4, 1), (24.5, -2.0, 4.4, 1), (-15.0, 20.5, 5.4, .56), (15.0, 20.5, 5.4, .56)]; big = 12.6
    for i, (x, y, z, k) in enumerate(D):
        r = big * k; L = math.hypot(x, y); a = math.degrees(math.atan2(y, x)) - 90; o = g.sect([(-2.4, -1.7, .5), (2.4, -1.7, .5), (1.8, 1.7, .5), (-1.8, 1.7, .5)], 7.5, L - r + .8, mat='dark', bev=.24, end=(.72, .72)); g.move(o, T(0, 0, z * .4) @ RZ(a) @ RX(3 if k == 1 else 2)); duct(g, x, y, z, r=r, h=5.0 * (k ** .5), mat='paint' if k == 1 else 'paint2', struts=4 if k == 1 else 3, a0=a + 90)
        if k == 1:   # наплечник на кольце
            s = 1 if x > 0 else -1; o = g.prof([(-7.5, -2.0, .5), (-6.0, 2.9, .8), (4.6, 2.9, .8), (6.4, -2.0, .5)], 1.5, mat='paint2', bev=.34, seg=2); g.move(o, T(x + s * (r + .2), y, z))
    rotor(g, *D[0][:3], big, n=5, h=5.0); g.rots = D; g.mz = []
    for s in (1, -1):
        x = s * 13.4; g.prof([(-6.5, -2.6, .5), (5.5, -2.4, .5), (4.5, -7.4, .8), (-5.5, -7.8, .8)], 3.4, x=x, mat='poly', bev=.36, seg=2); g.cyl(-17.5, -4, 1.25, x=x, z=-5.4, mat='dark', bev=0, n=24)
        for i in range(4): g.tube(-14.6 + i * 1.7, -13.7 + i * 1.7, 1.75, 1.2, x=x, z=-5.4, mat='steel', n=24)
        g.tube(-19.4, -16.4, 1.7, .95, x=x, z=-5.4, mat='steel', n=24); g.cyl(-18.4, -17.9, .95, x=x, z=-5.4, mat='glow', bev=0, n=20); g.mz.append((x, -19.4, -5.4))
        o = g.cyl(0, 9, .2, mat='steel', bev=0, n=8); g.move(o, T(s * 4.6, 7.5, 7.4) @ RZ(s * -14) @ RX(64)); o = g.lathe([(8.8, 0), (8.9, .4), (9.4, .55), (9.9, .4), (10.1, 0)], mat='glow', n=12); g.move(o, T(s * 4.6, 7.5, 7.4) @ RZ(s * -14) @ RX(64))
    g.eye = (0, -13.2, 0, 3.8); g.size = 17; return g
DRONES = {'shmel': shmel, 'zhuk': zhuk}
if __name__ == '__main__':
    import sys, preview; n, out = sys.argv[1:3]; reset(); g = DRONES[n](); o = g.finish(); print(n, 'вершин', len(o.data.vertices), 'треугольников', len(o.data.polygons)); o.data.materials.clear(); preview.setup(o); f = 1 if n == 'shmel' else 1.55
    preview.shot(out + '_face.jpg', (0, -120 * f, 6), (0, 0, 0), 85); preview.shot(out + '_34.jpg', (-58 * f, -90 * f, 34 * f), (0, 0, -.5), 80); preview.shot(out + '_side.jpg', (-120 * f, 0, 8), (0, 1, 0), 85); preview.shot(out + '_low.jpg', (30 * f, -88 * f, -44 * f), (0, 0, 0), 80)
