# Руки в перчатках: объём из округлых костей (поле расстояний), потом сетка. Единицы и оси те же, что у оружия.
import numpy as np, math, sys, os
from skimage.measure import marching_cubes
V = lambda *a: np.array(a, np.float32)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cone(p, a, b, r1, r2):
    """округлый конус между точками"""
    ba = b - a; l2 = float(ba @ ba); rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2; pa = p - a; y = pa @ ba; z = y - l2; x2 = ((pa * l2 - y[..., None] * ba) ** 2).sum(-1); y2 = y * y * l2; z2 = z * z * l2; k = np.sign(rr) * rr * rr * x2
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1; m1 = np.sign(z) * a2 * z2 > k; m2 = np.sign(y) * a2 * y2 < k; d = np.where(m1, np.sqrt(x2 + z2) * il2 - r2, d); return np.where(m2 & ~m1, np.sqrt(x2 + y2) * il2 - r1, d), np.clip(y * il2, 0, 1)
def rbox(p, c, ax, h, r):
    """скруглённый брусок с осями ax (3 строки)"""
    q = np.abs((p - c) @ np.array(ax, np.float32).T) - (np.array(h, np.float32) - r); return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
nrm = lambda v: v / np.linalg.norm(v)
def hand(J, wrist, side, r=1.0, elbow=None, res=.12, web=None, thenar=None):
    """J: пальцы index..pinky и thumb, каждый — список суставов; side: 1 правая, -1 левая"""
    fr = {'index': (1.02, .95, .86, .72), 'middle': (1.04, .97, .88, .74), 'ring': (1.0, .92, .84, .7), 'pinky': (.9, .82, .74, .62), 'thumb': (1.45, 1.2, 1.06, .86)}
    P = np.array([p for f in J.values() for p in f] + [wrist], np.float32); lo = P.min(0) - 2.4; hi = P.max(0) + 2.4; lo -= np.abs(nrm(wrist - P.mean(0))) * 1.0; hi += np.abs(nrm(wrist - P.mean(0))) * 1.0
    n = np.ceil((hi - lo) / res).astype(int); g = np.stack(np.meshgrid(*[np.arange(n[i], dtype=np.float32) * res + lo[i] for i in range(3)], indexing='ij'), -1)
    F = lambda p: field(p, J, wrist, fr, r, web, thenar, elbow)
    d = np.empty(n, np.float32)
    for i in range(0, n[0], 24): d[i:i + 24] = F(g[i:i + 24])[0]
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,) * 3); v = v.astype(np.float32) + lo; f = f[:, ::-1] if np.sum(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f].mean(1) - v.mean(0))) < 0 else f
    return v, f, F
def field(p, J, wrist, fr, r, web, thenar, elbow):
    d = None; tips = np.full(p.shape[:-1], 1e3, np.float32); hard = np.full(p.shape[:-1], 1e3, np.float32)
    # ладонь: от запястья к костяшкам
    mc = [J[k][0] for k in ('index', 'middle', 'ring', 'pinky')]; pm = np.mean(mc, 0)
    ax = nrm(pm - wrist); acr = nrm(mc[0] - mc[3]); dor = nrm(np.cross(ax, acr)); C = np.mean([q for k in ('index', 'middle', 'ring', 'pinky') for q in J[k]], 0)
    if (pm - C) @ dor < 0: dor = -dor
    for k, q in enumerate(mc): w = wrist + acr * (1.35 - .9 * k) * 1.0; e, t = cone(p, w, q, 1.72 * r, 1.22 * r); d = e if d is None else smin(d, e, .9)
    for a, b in zip(mc[:-1], mc[1:]): e, t = cone(p, a - ax * .7, b - ax * .7, 1.12 * r, 1.08 * r); d = smin(d, e, .6)
    if thenar is not None:
        for a, b, r1, r2 in thenar: e, t = cone(p, a, b, r1 * r, r2 * r); d = smin(d, e, 1.0)
    if web is not None:
        for a, b, r1, r2 in web: e, t = cone(p, a, b, r1 * r, r2 * r); d = smin(d, e, .8)
    # пальцы: фаланги со складками на сгибах
    for k, L in J.items():
        R_ = fr[k]; fd = None
        for i in range(len(L) - 1):
            e, t = cone(p, L[i], L[i + 1], R_[i] * r, R_[i + 1] * r); ln = np.linalg.norm(L[i + 1] - L[i]); s = t * ln
            for q, a in ((s, i > 0), (ln - s, i < len(L) - 2)):
                if a: e = e + .10 * np.exp(-(q / .10) ** 2) + .05 * np.exp(-((q - .42) / .09) ** 2)
            fd = e if fd is None else smin(fd, e, .16)
        fd = fd + .035 * np.sin(np.clip(t, 0, 1) * 0)          # запас под фактуру
        d = smin(d, fd, .42 if k != 'thumb' else .7)
        e = np.sqrt(((p - L[-1]) ** 2).sum(-1)) - R_[-1] * r * 1.28; tips = np.minimum(tips, np.where(e < .55, fd, 1e3))
    # щитки: костяшки и первые фаланги
    out = dor
    for a, b in zip(mc[:-1], mc[1:]): e, t = cone(p, a + out * .72 * r, b + out * .70 * r, .86 * r, .84 * r); hard = smin(hard, e, .12)
    for q in mc: e = np.sqrt(((p - (q + out * .92 * r + ax * .15)) ** 2).sum(-1)) - .84 * r; hard = smin(hard, e, .10)
    for k in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        L = J[k]; i = 0 if k != 'thumb' else 1; a, b = L[i], L[i + 1]; ce = np.mean(L, 0); m = (a + b) / 2; dr = m - ce; u = nrm(b - a); dr = dr - u * (dr @ u); dr = nrm(dr) if np.linalg.norm(dr) > .05 else out
        rr = fr[k][i] * r; e, t = cone(p, a + (b - a) * (.42 if k != 'thumb' else .25) + dr * rr * .55, a + (b - a) * .80 + dr * rr * .52, rr * .62, rr * .58); hard = np.minimum(hard, e)
    body = d; d = np.minimum(d, hard + .02) if False else smin(d, hard, .10)
    # манжета и ремешок
    wd = nrm((elbow if elbow is not None else wrist - ax * 5) - wrist); s = (p - wrist) @ wd; rad = np.sqrt(np.maximum(((p - wrist) ** 2).sum(-1) - s * s, 0)); sh = np.sqrt(np.maximum(rad ** 2 + (.32 * ((p - wrist) @ dor)) ** 2 * 1.4, 0))
    cf = np.maximum(sh - 2.62 * r - .10 * np.cos(s * 5.2), np.abs(s - 1.35) - 1.75) - .12; d = smin(d, cf, .35)
    st = np.maximum(sh - 2.86 * r, np.abs(s + .1) - .62) - .10; d = np.minimum(d, st)
    return d, body, hard, st, cf, tips
# ---------- позы ----------
def shift(J, o): return {k: [q + o for q in L] for k, L in J.items()}
def right():
    J = {'index': [V(3.05, 2.5, -.75), V(2.75, 6.3, -1.25), V(1.75, 8.35, -1.75), V(.15, 8.95, -2.0)], 'middle': [V(3.25, 1.7, -2.75), V(2.65, 4.9, -4.75), V(.35, 5.35, -5.15), V(-1.75, 4.2, -5.2)], 'ring': [V(3.1, .8, -4.65), V(2.45, 4.1, -6.6), V(.3, 4.65, -6.95), V(-1.75, 3.5, -6.95)], 'pinky': [V(2.75, -.15, -6.35), V(2.15, 3.15, -8.25), V(.25, 3.85, -8.5), V(-1.45, 2.9, -8.5)], 'thumb': [V(-.5, -3.3, -2.1), V(-2.3, .1, -.45), V(-2.55, 3.5, .15), V(-2.4, 6.0, .35)]}
    w = V(1.35, -6.7, -3.9); e = V(5.2, -30, -8.5)
    return J, w, e, [(V(3.0, 2.0, -.8), V(.6, -1.9, -.75), 1.15, 1.05), (V(.6, -1.9, -.75), V(-2.1, -.1, -.5), 1.05, 1.0)], [(V(-.4, -3.6, -2.4), V(-1.4, -1.0, -1.4), 1.75, 1.45), (V(1.8, -4.6, -6.0), V(1.6, -1.6, -7.4), 1.6, 1.35), (V(1.6, -3.2, -3.4), V(1.9, -2.2, -5.4), 1.9, 1.7)]
def left_support():
    J = {'index': [V(-4.45, 3.6, -3.3), V(-3.0, 7.0, -5.35), V(-.1, 7.6, -5.75), V(2.35, 6.9, -5.75)], 'middle': [V(-4.6, 2.7, -5.15), V(-3.05, 6.35, -7.15), V(-.1, 6.95, -7.5), V(2.4, 6.2, -7.5)], 'ring': [V(-4.4, 1.7, -6.9), V(-2.9, 5.5, -8.85), V(-.1, 6.15, -9.15), V(2.2, 5.4, -9.15)], 'pinky': [V(-4.0, .6, -8.45), V(-2.6, 4.4, -10.3), V(-.1, 5.05, -10.5), V(1.8, 4.4, -10.5)], 'thumb': [V(-3.7, -2.2, -3.0), V(-3.75, 2.3, -1.75), V(-3.2, 6.1, -1.3), V(-2.55, 9.1, -.85)]}
    w = V(-4.9, -5.9, -6.3); e = V(-9.5, -29, -11.5)
    return J, w, e, [(V(-4.3, 3.2, -3.0), V(-3.8, 1.6, -2.1), 1.1, 1.15)], [(V(-3.9, -2.6, -3.4), V(-3.7, 1.6, -2.3), 1.8, 1.4), (V(-3.6, -3.0, -7.4), V(-3.2, .6, -8.2), 1.7, 1.35), (V(-3.5, -2.0, -5.0), V(-3.0, 1.0, -5.4), 1.7, 1.3)]
def left_clamp():   # начало координат — ось цевья
    z = -2.9; J = {'index': [V(-1.3, 3.55, -1.95 + z + .15), V(2.35, 3.9, -.95 + z + .35), V(3.45, 3.85, 1.35 + z + .1), V(3.05, 3.6, 3.45 + z)], 'middle': [V(-1.15, 1.45, -2.2 + z + .15), V(2.55, 1.7, -1.15 + z + .35), V(3.6, 1.7, 1.25 + z + .1), V(3.1, 1.55, 3.45 + z)], 'ring': [V(-1.3, -.65, -2.15 + z + .15), V(2.35, -.45, -1.15 + z + .35), V(3.45, -.45, 1.15 + z + .1), V(3.05, -.5, 3.15 + z)], 'pinky': [V(-1.6, -2.6, -1.95 + z + .15), V(1.75, -2.45, -1.15 + z + .4), V(3.0, -2.4, .75 + z + .1), V(3.0, -2.4, 2.45 + z)], 'thumb': [V(-5.0, -2.2, -2.9 + z), V(-3.95, .7, .1 + z), V(-3.35, 3.2, 2.5 + z), V(-2.75, 5.0, 4.4 + z)]}
    J = {k: [q + V(0, 0, 0) for q in L] for k, L in J.items()}; w = V(-6.6, -6.4, -5.6 + z); e = V(-13.5, -27, -14 + z)
    return J, w, e, [(V(-1.8, 3.3, -1.9 + z), V(-3.9, 1.0, -.6 + z), 1.15, 1.2)], [(V(-5.2, -2.8, -3.4 + z), V(-4.0, .4, -.5 + z), 1.75, 1.35), (V(-3.6, -4.6, -3.4 + z), V(-2.2, -2.6, -2.2 + z), 1.65, 1.3), (V(-3.9, -2.0, -2.8 + z), V(-2.0, .5, -2.2 + z), 1.8, 1.4)]
POSES = {'R': (right, 1), 'S': (left_support, -1), 'C': (left_clamp, -1)}
def build(k, res=.12):
    f, s = POSES[k]; J, w, e, web, th = f(); v, t, F = hand(J, w, s, elbow=e, web=web, thenar=th, res=res); return v, t, F, w, e
def zones(F, v):
    """0 ткань, 1 кожа ладони, 2 резина, 3 ремешок, 4 манжета"""
    d, body, hard, st, cf, tips = F(v[None])
    z = np.zeros(len(v), int); z[(hard < body - .02)[0]] = 2; z[(tips < .12)[0] & (z == 0)] = 1; z[(cf < body - .03)[0]] = 4; z[(st < .03)[0]] = 3; return z
if __name__ == '__main__':
    for k in POSES: v, t, F, w, e = build(k, .2); print(k, len(v), len(t), v.min(0).round(1), v.max(0).round(1), np.bincount(zones(F, v)))
