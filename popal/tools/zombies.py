# Зомби: тело из округлых костей (поле расстояний), одежда — второй слой поверх, потом сетка, тени и привязка к костям.
# python3 tools/zombies.py [hodok begun tolstyak gromila] → data/z_*.gz. Сантиметры, Y вверх, лицом к +Z.
import numpy as np, math, sys, os, json, gzip, struct, time
from skimage.measure import marching_cubes
import fast_simplification as fs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = lambda *a: np.array(a, np.float32)
SKIN, SHIRT, PANTS, SHOE, BONE, EYE, MOUTH, HAIR, ACC = range(9)
BONES = ['hips', 'spine', 'chest', 'head', 'jaw', 'uL', 'fL', 'hL', 'uR', 'fR', 'hR', 'tL', 'sL', 'aL', 'tR', 'sR', 'aR']; B = {n: i for i, n in enumerate(BONES)}
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def cone(p, a, b, r1, r2):
    ba = b - a; l2 = float(ba @ ba); pa = p - a
    if l2 < 1e-6: return np.sqrt((pa * pa).sum(-1)) - r1
    rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2
    if a2 <= 0: return np.sqrt((pa * pa).sum(-1)) - r1 if r1 > r2 else np.sqrt(((p - b) ** 2).sum(-1)) - r2
    y = pa @ ba; z = y - l2; x2 = ((pa * l2 - y[..., None] * ba) ** 2).sum(-1); y2 = y * y * l2; z2 = z * z * l2; k = np.sign(rr) * rr * rr * x2
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1; m1 = np.sign(z) * a2 * z2 > k; m2 = np.sign(y) * a2 * y2 < k; d = np.where(m1, np.sqrt(x2 + z2) * il2 - r2, d); return np.where(m2 & ~m1, np.sqrt(x2 + y2) * il2 - r1, d)
def noise(p, f, s=0): x, y, z = p[..., 0] * f, p[..., 1] * f, p[..., 2] * f; return (np.sin(x * 1.7 + 1.3 * np.sin(y * 1.1 + s) + s) * np.sin(y * 1.9 + 1.1 * np.sin(z * 1.3 + 2 * s)) + .5 * np.sin(z * 3.1 + x * 2.3 + 1.7 * np.sin(y * 2.7 + s) + 3 * s)) / 1.5
class Fig:
    """prims: (материал, кость, a, b, r1, r2, k, сплющивание, центр); neg — вырезы из кожи; cut — рваные края ткани"""
    def __init__(s, J): s.J = J; s.P = []; s.N = []; s.cut = {}; s.fold = {}; s.dark = []; s.eye = []
    def add(s, m, bone, a, b, r1, r2=None, k=2.5, sq=None): s.P.append((m, B[bone], V(*a), V(*b), float(r1), float(r1 if r2 is None else r2), k, None if sq is None else V(*sq))); return s
    def both(s, m, bone, a, b, *q, **w):
        for n, x in (('L', 1), ('R', -1)): s.add(m, bone + n if bone[-1:] not in 'LR' and bone + 'L' in B else bone, (a[0] * x, *a[1:]), (b[0] * x, *b[1:]), *q, **w)
    def raw(s, p, q):
        m, bn, a, b, r1, r2, k, sq = q
        if sq is None: return cone(p, a, b, r1, r2)
        c = (a + b) / 2; return cone(c + (p - c) / sq, c + (a - c) / sq, c + (b - c) / sq, r1, r2) * float(sq.min() ** .5)
    def fields(s, p, only=None):
        F = {}
        for q in s.P:
            m = q[0]
            if only is not None and m not in only: continue
            d = s.raw(p, q); F[m] = d if m not in F else smin(F[m], d, q[6]) if q[6] > 0 else np.minimum(F[m], d)
        for m, f in s.fold.items():
            if m in F: F[m] = F[m] + f(p)
        for m, f in s.cut.items():
            if m in F: F[m] = np.maximum(F[m], f(p))
        if SKIN in F:
            for (a, b, r1, r2, k, sq) in s.N:
                c = (a + b) / 2; d = cone(p, a, b, r1, r2) if sq is None else cone(c + (p - c) / sq, c + (a - c) / sq, c + (b - c) / sq, r1, r2) * float(sq.min() ** .5); F[SKIN] = smax(F[SKIN], -d, k)
            if hasattr(s, 'lids'): F[SKIN] = np.minimum(F[SKIN], s.lids(p))
        return F
    def part(s, head):
        f = Fig(s.J); hb = (B['head'], B['jaw']); f.P = [q for q in s.P if (q[1] in hb) == head]; f.cut, f.fold = s.cut, s.fold
        if head: f.N, f.lids = s.N, s.lids
        elif len(s.N) and s.N[0][0][1] < 120: f.N = s.N[:1]
        return f
    def tot(s, p): F = s.fields(p); return np.minimum.reduce(list(F.values()))
    def bones(s, v):
        D = np.full((len(BONES), len(v)), 1e3, np.float32)
        for q in s.P: D[q[1]] = np.minimum(D[q[1]], s.raw(v, q))
        w = np.exp(-(D - D.min(0)) / 2.0); w[w < .03] = 0; ix = np.argsort(-w, 0)[:4]; w = np.take_along_axis(w, ix, 0); w /= w.sum(0); return ix.T, w.T
def mesh(F, lo, hi, res, n):
    N = np.ceil((np.array(hi) - lo) / res).astype(int); ax = [np.arange(N[i], dtype=np.float32) * res + lo[i] for i in range(3)]; d = np.empty(N, np.float32)
    for i in range(0, N[0], 16): d[i:i + 16] = F.tot(np.stack(np.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing='ij'), -1))
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,) * 3); v = v.astype(np.float32) + np.array(lo, np.float32); c = v[f].mean(1); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); g = grad(F.tot, c)
    if (nn * g).sum() < 0: f = f[:, ::-1]
    # мелкие ошмётки ткани, которые ни к чему не прикреплены, выкидываем
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; e = np.concatenate([f[:, :2], f[:, 1:]]); k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False); cnt = np.bincount(lab); f = f[cnt[lab[f[:, 0]]] > 60]
    u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3); v, f = fs.simplify(v, f.astype(np.int32), target_reduction=max(0., 1 - n / len(f)), agg=7); return np.asarray(v, np.float32), np.asarray(f)
def grad(F, p, e=.12): return np.stack([F(p + np.eye(3, dtype=np.float32)[i] * e) - F(p - np.eye(3, dtype=np.float32)[i] * e) for i in range(3)], 1)
unit = lambda v: v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
def finish(F0, parts, name, meta):
    F = F0
    P_, N_, C_, A_, BI, BW, I_, o = [], [], [], [], [], [], [], 0
    for i_, (v, f) in enumerate(parts):
        F = F0.part(i_ == 1); F.dark = F0.dark; c = v[f].mean(1); q = F.fields(c); ks = list(q); fm = np.array(ks)[np.argmin(np.stack([q[k] for k in ks]), 0)]
        for a, b in ((0, 1), (1, 2), (2, 0)): pass
        for m in np.unique(fm):
            t = f[fm == m]; u, inv = np.unique(t, return_inverse=True); p = v[u]; g = unit(grad(lambda x: F.fields(x, (m,))[m], p)); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); acc = np.zeros_like(p); inv = inv.reshape(-1, 3)
            for k in range(3): np.add.at(acc, inv[:, k], fn)
            acc = unit(acc); bad = (g * acc).sum(1) < .2; g[bad] = acc[bad]
            ao = np.ones(len(p))
            for h, w in ((.8, .30), (2, .28), (4.5, .22), (9, .16), (16, .10)): ao -= w * np.clip((h - F0.tot(p + g * h)) / h, 0, 1)
            col, rough, role = paint(F, m, p, meta); ix, w = F0.bones(p); wi = np.round(w * 255).astype(int); wi[:, 0] += 255 - wi.sum(1); P_.append(p); N_.append(g); C_.append(np.concatenate([col * 255, rough[:, None] * 255], 1)); A_.append(np.stack([np.full(len(p), m * 20), role * 255, np.zeros(len(p)), np.clip(ao, .04, 1) * 255], 1)); BI.append(ix); BW.append(wi); I_.append(inv + o); o += len(p)
    P_, N_, C_, A_, BI, BW, I_ = [np.concatenate(x) for x in (P_, N_, C_, A_, BI, BW, I_)]; od = I_.reshape(-1); _, fi = np.unique(od, return_index=True); od = od[np.sort(fi)]; mp = np.full(o, -1); mp[od] = np.arange(len(od)); I_ = mp[I_]; P_, N_, C_, A_, BI, BW = [x[od] for x in (P_, N_, C_, A_, BI, BW)]
    sc = 32000 / np.abs(P_).max() * 100; raw = bytearray(); D = lambda a: np.diff(a.astype(np.int32), axis=0, prepend=0).astype(np.int16)
    raw += D(np.round(P_ / 100 * sc)).T.tobytes() + np.clip(np.round(N_ * 127), -127, 127).astype(np.int8).T.tobytes() + np.clip(np.round(C_), 0, 255).astype(np.uint8).T.tobytes() + np.clip(np.round(A_), 0, 255).astype(np.uint8).T.tobytes() + BI.astype(np.uint8).T.tobytes() + BW.astype(np.uint8).T.tobytes(); raw += b' ' * (-len(raw) % 4) + np.diff(I_.reshape(-1).astype(np.int64), prepend=0).astype(np.int32).tobytes()
    h = json.dumps({'n': len(P_), 'i': int(I_.size), 's': float(sc), 'J': {k: [round(float(x) / 100, 4) for x in q] for k, q in F0.J.items()}, 'eye': [[round(float(x) / 100, 4) for x in (*c, r)] for c, r in F0.eye], **meta['out']}, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); z = gzip.compress(struct.pack('<I', len(h)) + h + bytes(raw), 9, mtime=0); open(f'{ROOT}/data/z_{name}.gz', 'wb').write(z); print(name, len(P_), 'вершин', len(I_), 'треуг.', len(z) // 1024, 'КБ', 'материалы', {int(m): int(c) for m, c in zip(*np.unique(A_[:, 0] // 20, return_counts=True))})
def lerp(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[:, None]
def paint(F, m, p, M):
    n1, n2 = noise(p, .16, 1.7), noise(p, .5, 4.1); n = len(p); one = np.ones((n, 1), np.float32); role = np.zeros(n); y = p[:, 1]; soil = V(.20, .145, .095)
    if m == SKIN:
        c = one * V(.52, .62, .45); c = lerp(c, one * V(.40, .52, .42), n1 * .7 + .3); c = lerp(c, one * V(.55, .50, .44), np.clip(n2 - .35, 0, 1) * .8); r = np.full(n, .62)
        for q, rad, k in F.dark: d = np.sqrt(((p - q) ** 2).sum(1)); c = lerp(c, one * V(.27, .22, .30), k * np.exp(-np.maximum(0, d - rad * .55) ** 2 / (rad * .42) ** 2))
        for a, b, r1, r2, k, sq in F.N[-1:] if len(F.N) > 1 else []:
            d = cone(p, a, b, r1, r2); c = lerp(c, one * V(.17, .06, .09), np.clip(1.1 - d * .55, 0, 1)); r = np.where(d < .8, .35, r)
        role[:] = .25
    elif m == SHIRT: c = one * soil; r = np.full(n, .88); role[:] = 1
    elif m == PANTS: c = one * soil; r = np.full(n, .92); role[:] = .5
    elif m == SHOE: c = one * V(.16, .125, .105); r = np.full(n, .58); c = np.where((y < 2.2)[:, None], V(.62, .60, .55), c) if M.get('sneak') else c; role[:] = .75 if M.get('sneak') else 0
    elif m == BONE: c = one * V(.80, .74, .55); c = lerp(c, one * V(.46, .36, .20), np.clip(n2 * .8, 0, 1)); r = np.full(n, .34)
    elif m == EYE: c = np.ones((n, 3)); r = np.full(n, .15)
    elif m == MOUTH: c = one * V(.34, .13, .17); r = np.full(n, .30)
    elif m == HAIR: c = one * V(*M.get('hair', (.13, .11, .10))) * (.8 + .3 * n2[:, None]); r = np.full(n, .72)
    else: c = one * V(*M.get('acc', (.6, .1, .1))) * (.92 + .1 * n1[:, None]); r = np.full(n, M.get('accr', .8))
    if m not in (EYE, MOUTH): # выбрались из земли: снизу и на плечах глина
        k = np.clip(np.maximum(1.0 - y / 34, .0) + .75 * np.clip(noise(p, .11, 9.) - .30, 0, 1) + .35 * np.clip(noise(p, .42, 2.) - .5, 0, 1), 0, .92) * (.45 if m in (BONE, SKIN) and True else 1.); hd = np.minimum(np.sqrt(((p - F.J['wL']) ** 2).sum(1)), np.sqrt(((p - F.J['wR']) ** 2).sum(1))); k = np.maximum(k, np.clip(1.25 - hd / 15, 0, .55)); c = lerp(c, one * soil, k); r = r * (1 - k * .5) + .95 * k * .5; role = np.where((role > .3) | (role == 0), role * (1 - k) if m in (SHIRT, PANTS) else role, role)
    return np.clip(c, 0, 1), np.clip(r, .05, 1), role
# ---------- части ----------
def rag(y0, amp, axis=None, sd=0, up=False):
    """рваный край на высоте y0"""
    def f(p): a = np.arctan2(p[..., 2], p[..., 0] - np.sign(p[..., 0]) * (10 if axis == 'leg' else 0)); e = y0 + amp * (np.abs(((a * (1.7 + .2 * sd) + sd) % 1.) - .5) * 2 - .5) + amp * .5 * np.sin(a * 5 + sd * 2.1); return (e - p[..., 1]) if not up else (p[..., 1] - e)
    return f
def folds(amp, f=.42, sd=1.):
    def g(p): return amp * (noise(p, f, sd) * .6 + .5 * np.abs(noise(p * np.array([1, .55, 1], np.float32), f * .8, sd + 3)) - .25)
    return g
def head(F, H, s=1.0, jw=1.0, lid=(.9, -.4), big=(4.2, 3.5), ears=True, nose=True, gap=(2,), seed=3):
    """голова вокруг точки H (середина между глаз по высоте), s — размер"""
    q = lambda x, y, z: (H[0] + x * s, H[1] + y * s, H[2] + z * s); A = F.add; rs = np.random.RandomState(seed)
    A(SKIN, 'head', q(0, 7.4, -3.5), q(0, 2, -1), 13.0 * s, 12.2 * s, 4 * s); A(SKIN, 'head', q(0, -1, 3.2), q(0, -7.5, 3.6), 10.2 * s, 8.2 * s, 4 * s)
    for x in (1, -1):
        A(SKIN, 'head', q(8.6 * x, 5.3, 7.4), q(1.6 * x, 2.9, 11.2), 2.5 * s, 2.3 * s, 2.2 * s); A(SKIN, 'head', q(8.0 * x, -3.0, 7.0), q(6.2 * x, -4.0, 9.2), 2.8 * s, 2.4 * s, 2.6 * s)
        if ears: A(SKIN, 'head', q(12.2 * x, -1.5, -3), q(14.6 * x, 1.8, -5), 2.0 * s, 2.7 * s, 1.0 * s, (.55, 1, 1))
        A(SKIN, 'jaw', q(8.2 * x, -10.0, .5), q(4.4 * x, -15.6 * jw, 7.6), 3.3 * s, 3.4 * s, 2.2 * s)
    A(SKIN, 'jaw', q(-4.2, -15.6 * jw, 7.8), q(4.2, -15.6 * jw, 7.8), 3.5 * s, None, 2.2 * s)
    if nose: A(SKIN, 'head', q(0, 1.2, 11.2), q(.3, -3.0, 13.6), 1.3 * s, 2.0 * s, 1.4 * s); 
    F.eye = [(V(*q(5.2, 0, 8.6)), big[0] * s), (V(*q(-5.2, 0, 8.9)), big[1] * s)]
    for (c, r) in F.eye: A(EYE, 'head', c, c, r, None, 0); F.N.append((c + V(0, .2, 3.4) * s, c + V(0, .2, 3.4) * s, r + .75 * s, r + .75 * s, 1.0 * s, None)); F.dark.append((c + V(0, -.2, 2.5) * s, r * 1.62, .78))
    def lids(p):
        o = None
        for (c, r), l, x in zip(F.eye, lid, (1, -1)): d = np.sqrt(((p - c) ** 2).sum(-1)); sh = np.abs(d - r - .25 * s) - .38 * s; e = np.maximum(sh, np.minimum((c[1] + l * r * .55 + (p[..., 0] - c[0]) * x * .30) - p[..., 1], 1e3)); e2 = np.maximum(sh, p[..., 1] - (c[1] - r * .62)); e = np.minimum(e, e2); o = e if o is None else np.minimum(o, e)
        return o
    F.lids = lids
    if nose: 
        for x in (1, -1): F.N.append((V(*q(.9 * x + .2, -4.2, 14.6)), V(*q(.7 * x + .2, -3.4, 13.4)), .75 * s, .5 * s, .4 * s, None))
    # рот: полость, язык, кривые зубы
    F.add(MOUTH, 'jaw', q(0, -13.4, 0), q(0, -13.2, 7.4), 2.6 * s, 2.0 * s, 1, (1.25, .55, 1)); F.mouth = q(0, -10.4, 8.5)
    for up, n in ((1, 7), (0, 6)):
        for i in range(n):
            if (i + 10 * (1 - up)) in gap: continue
            t = (i + .5) / n * 2 - 1; an = t * 1.12; r = 7.2 if up else 6.6; h = rs.uniform(2.0, 3.0) if up else rs.uniform(1.7, 2.7); x, z = math.sin(an) * r, 2.6 + math.cos(an) * r + (.6 if up else .4); y = -7.6 if up else -13.6 * (1 + (jw - 1) * .9); w = .92 * rs.uniform(.85, 1.15); A(BONE, 'head' if up else 'jaw', q(x, y, z), q(x + rs.uniform(-.3, .3), y - h if up else y + h, z + rs.uniform(-.1, .35)), w * s, w * .62 * s, 0)
    F.N.append((V(*q(-3.5, -10.7, 8.2)), V(*q(3.5, -10.7, 8.2)), 3.35 * s, 3.35 * s, .9 * s, None))   # вырез рта последним: по нему красится нутро
def tuft(F, at, d, n, l, w, seed, spread=.42, bone='head', mat=HAIR):
    rs = np.random.RandomState(seed); d = np.array(d, float)
    for i in range(n): o = rs.uniform(-1, 1, 3) * spread * 4; e = d + rs.normal(0, .24, 3); e /= np.linalg.norm(e); L = l * rs.uniform(.6, 1.25); a = np.array(at) + o; m = a + e * L * .55; b = m + (e + np.array([0, -.55, 0]) + rs.normal(0, .14, 3)) * L * .5; F.add(mat, bone, a, m, w, w * .7, .5); F.add(mat, bone, m, b, w * .7, .22, .5)
def hand(F, x, W, K, s=1.0, curl=.5):
    """кисть: W запястье, K направление пальцев (единичное)"""
    n = 'hL' if x > 0 else 'hR'; K = np.array(K, float); K /= np.linalg.norm(K); fw = np.array([0, 0, 1.]); fw -= K * (fw @ K); fw /= np.linalg.norm(fw); dn = np.cross(K, fw) * x; dn = dn if dn[1] < 0 else -dn; W = np.array(W, float); A = F.add
    A(SKIN, n, W, W + K * 5.5 * s, 2.5 * s, 2.7 * s, 1.6 * s)
    for i, (o, l) in enumerate(((2.5, 6.6), (.85, 7.6), (-.85, 7.2), (-2.4, 5.6))):
        k = W + K * 5.0 * s + fw * o * s; m = k + (K * l * .5 + dn * curl * 1.0) * s; e = m + (K * l * .42 + dn * curl * 3.2) * s; A(SKIN, n, W + K * 1.5 * s + fw * o * .7 * s, k, 1.75 * s, 1.55 * s, 1.3 * s); A(SKIN, n, k, m, 1.42 * s, 1.22 * s, .5 * s); A(SKIN, n, m, e, 1.22 * s, .92 * s, .4 * s); A(BONE, n, e, e + (K * .8 + dn * curl * 1.1) * s, .78 * s, .28 * s, 0)
    t = W + K * 1.4 * s + fw * 2.2 * s; m = t + (fw * 2.8 + K * 2.0 + dn * .6) * s; e = m + (fw * .8 + K * 2.6 + dn * 1.2) * s; A(SKIN, n, t, m, 1.8 * s, 1.35 * s, 1.0 * s); A(SKIN, n, m, e, 1.35 * s, .95 * s, .4 * s); A(BONE, n, e, e + (K * .9 + dn * .7) * s, .8 * s, .3 * s, 0); F.dark.append((V(*(W + K * 6 * s)), 4.5 * s, .35))
def foot(F, x, A_, s=1.0, shoe=True, big=1.0):
    n = 'aL' if x > 0 else 'aR'; a = np.array(A_, float); o = np.array([.12 * x, 0, 1.]); o /= np.linalg.norm(o); h = a + [0, -a[1] + 3.4 * big, -3.4]; t = h + o * 15.5 * s
    if shoe: F.add(SHOE, n, h, t, 4.4 * big, 4.3 * big, 2, (1, .82, 1)); F.add(SHOE, n, a + [0, -1.5, -1], h + o * 5, 5.0 * big, 4.3 * big, 2.5); F.add(SHOE, n, h + [0, -2.3 * big, 0], t + [0, -2.3 * big, .5], 4.7 * big, 4.7 * big, 0, (1.02, .34, 1))
    else:
        F.add(SKIN, n, h, t - o * 4, 3.2, 3.4, 2, (1, .8, 1)); F.add(SKIN, n, a, h + o * 6, 3.4, 3.0, 2.5)
        for i in range(5): q = t - o * 3 + np.array([(i - 2) * 1.55 * -x, -.8, -abs(i - 1) * .6]); F.add(SKIN, n, q - o * 3, q + o * 2.2, 1.3, 1.15 if i else 1.5, .5); F.add(BONE, n, q + o * 3.0 + [0, .7, 0], q + o * 3.1 + [0, .7, 0], .55, None, 0)
def joints(sh, el, wr, hp, kn, an, hips=84, chest=114, neck=134, head_=148, jaw=(0, 143, 3)): return {'hips': V(0, hips, 0), 'spine': V(0, hips + 13, -1), 'chest': V(0, chest, -2), 'head': V(0, neck, 0), 'jaw': V(*jaw), 'uL': V(*sh), 'uR': V(-sh[0], *sh[1:]), 'fL': V(*el), 'fR': V(-el[0], *el[1:]), 'wL': V(*wr), 'wR': V(-wr[0], *wr[1:]), 'tL': V(*hp), 'tR': V(-hp[0], *hp[1:]), 'sL': V(*kn), 'sR': V(-kn[0], *kn[1:]), 'aL': V(*an), 'aR': V(-an[0], *an[1:])}
def ring(F, m, bone, c, rx, rz, r, n=10, tilt=0, k=1.2, a0=0, a1=2 * math.pi):
    L = [(c[0] + math.sin(a) * rx, c[1] + math.cos(a) * tilt, c[2] + math.cos(a) * rz) for a in np.linspace(a0, a1, n + 1)]
    for a, b in zip(L[:-1], L[1:]): F.add(m, bone, a, b, r, None, k)
# ---------- персонажи ----------
def limbs(F, ar, lg, sl, pl, cuff, hs=1.0, shoes=(1, 1), curl=.5, fb=1.0):
    """ar — толщина рук (плечо, локоть, запястье), lg — ног, sl и pl — запас рукава и штанины, cuff — докуда рукав (доля предплечья)"""
    J = F.J
    for x, n in ((1, 'L'), (-1, 'R')):
        u, f, w = J['u' + n], J['f' + n], J['w' + n]; F.add(SKIN, 'u' + n, u, f, ar[0], ar[1], 4); F.add(SKIN, 'f' + n, f, f + (w - f) * .35, ar[1] * 1.02, ar[1] * 1.04, 2); F.add(SKIN, 'f' + n, f + (w - f) * .35, w, ar[1] * 1.04, ar[2], 2)
        c = cuff[0 if x > 0 else 1]
        if c is not None:
            if c <= 0: F.add(SHIRT, 'u' + n, u, f + (u - f) * -c, ar[0] + sl, ar[1] + sl * 1.2, 4)
            else: F.add(SHIRT, 'u' + n, u, f, ar[0] + sl, ar[1] + sl, 4); F.add(SHIRT, 'f' + n, f, f + (w - f) * c, ar[1] + sl, ar[1] + (ar[2] - ar[1]) * c + sl * 1.1, 2)
        hand(F, x, w, (w - f), hs, curl); h, k, a = J['t' + n], J['s' + n], J['a' + n]; F.add(SKIN, 't' + n, h, k, lg[0], lg[1], 4); F.add(SKIN, 's' + n, k, k + (a - k) * .3, lg[1], lg[1] * 1.02, 2); F.add(SKIN, 's' + n, k + (a - k) * .3, a, lg[1] * 1.02, lg[2], 2); F.add(PANTS, 't' + n, h, k, lg[0] + pl, lg[1] + pl, 4); F.add(PANTS, 's' + n, k, a + (k - a) * .1, lg[1] + pl, lg[2] + pl * 1.9, 2); foot(F, x, a, 1.0 * fb, shoes[0 if x > 0 else 1], fb); F.dark.append((V(*k) + V(0, 0, 4), 5, .4)); F.dark.append((V(*f), 4.5, .4))
def hodok():
    F = Fig(joints((17.5, 126, -2), (33, 104, -3), (45, 84, 1), (9.2, 82, 0), (10.6, 45, 1.5), (11.6, 9, -1.5))); A = F.add; z = (1, 1, .76)
    for m, e in ((SKIN, 0), (SHIRT, 1.3)): A(m, 'hips', (-5, 86, 0), (5, 86, 0), 10.4 + e, None, 5, (1, 1, .85)); A(m, 'spine', (0, 94, .5), (0, 104, 0), 11.6 + e, 12.4 + e, 5, (1, 1, .85)); A(m, 'chest', (-5.5, 116, -1.5), (5.5, 116, -1.5), 12.6 + e, None, 5, z); A(m, 'chest', (-14.5, 126, -2), (14.5, 126, -2), 6.4 + e, None, 5)
    A(SKIN, 'head', (0, 128, -2), (0, 140, 1), 5.8, 5.6, 3); limbs(F, (4.7, 4.0, 2.7), (7.0, 5.2, 3.3), 1.4, 1.5, (.55, .12), shoes=(1, 0)); A(PANTS, 'hips', (-5.5, 84, 0), (5.5, 84, 0), 11.4, None, 5, (1, 1, .86))
    ring(F, SHIRT, 'chest', (0, 131.5, -.5), 7.4, 7.2, 1.7, 12, -2.2); A(ACC, 'chest', (0, 128.4, 7.9), (.2, 126.2, 9.6), 1.9, 1.6, .5, (1, 1, .7)); A(ACC, 'chest', (.2, 125.4, 9.9), (1.0, 113, 10.6), 1.5, 2.4, .5, (1, 1, .34)); A(ACC, 'spine', (1.0, 113, 10.6), (3.4, 98, 12.2), 2.4, 3.0, .5, (1, 1, .32)); ring(F, SHOE, 'hips', (0, 90.5, 0), 11.9, 10.4, 1.5, 12, 0)
    head(F, V(0, 150.5, 3.5), seed=5, gap=(2, 14)); H = V(0, 150.5, 3.5)
    for i, (x, y, zz, d) in enumerate(((11, 5, -8, (.9, .1, -.2)), (-11, 5, -8, (-.9, .15, -.2)), (0, 9, -15, (0, .1, -1)), (6, 17, -2, (.3, 1, .3)), (-3, 19, -4, (-.2, 1, .2)), (3, 16, 5, (.5, .5, .8)))): tuft(F, H + V(x, y, zz), d, 7, 7.5, 1.15, 20 + i)
    for i in range(4): a = H + V(-9.4 + i * 1.5, 9.0 - i * .4 - abs(i - 1.5) * .3, 5.8 + i * 1.3); A(HAIR, 'head', a + V(-.2, 1.5, -.5), a + V(.2, -1.5, .5), .38, None, 0)
    F.fold = {SHIRT: folds(1.0), PANTS: folds(1.15, .36, 2.)}; rg, l1, l2 = rag(77, 5, sd=1), rag(13, 5, 'leg', 2), rag(37, 9, 'leg', 3); hl = [(V(-10, 112, 9), 4.6), (V(12, 98, 5), 3.8), (V(15, 124, 5), 3.2)]; hp = [(V(11, 49, 9), 5.2), (V(-11, 66, 8), 4.2)]
    def cs(p): d = rg(p); [d := np.maximum(d, r + 1.1 * noise(p, .9, i) - np.sqrt(((p - c) ** 2).sum(-1))) for i, (c, r) in enumerate(hl)]; return d
    def cp(p): d = np.where(p[..., 0] > 0, l1(p), l2(p)); [d := np.maximum(d, r + 1.1 * noise(p, .9, i + 5) - np.sqrt(((p - c) ** 2).sum(-1))) for i, (c, r) in enumerate(hp)]; return d
    F.cut = {SHIRT: cs, PANTS: cp}; return F, {'hair': (.15, .12, .10), 'acc': (.55, .10, .12), 'out': {'h': 1.70}}
def begun():
    F = Fig(joints((15.5, 125, -2), (30, 105, -4), (42, 87, 1), (8.2, 83, 0), (9.4, 46, 1.5), (10.2, 9, -1.5))); A = F.add; z = (1, 1, .74)
    for m, e in ((SKIN, 0), (SHIRT, 1.9)): A(m, 'hips', (-4, 87, 0), (4, 87, 0), 8.6 + e, None, 5, (1, 1, .85)); A(m, 'spine', (0, 94, 0), (0, 105, -.5), 8.8 + e, 10 + e, 5, (1, 1, .85)); A(m, 'chest', (-4.5, 116, -2), (4.5, 116, -2), 10.8 + e, None, 5, z); A(m, 'chest', (-12.5, 125, -2), (12.5, 125, -2), 5.4 + e, None, 5)
    A(SKIN, 'head', (0, 127, -2), (0, 140, 1), 5.0, 5.0, 3); limbs(F, (3.8, 3.3, 2.3), (5.8, 4.3, 2.8), 1.9, 1.5, (.82, .30), shoes=(1, 1), curl=.8); A(PANTS, 'hips', (-4.5, 85, 0), (4.5, 85, 0), 10, None, 5, (1, 1, .86)); H = V(0, 149.5, 3.5); head(F, H, .95, seed=9, lid=(.55, .75), big=(3.8, 4.3), ears=False, gap=(4, 11))
    # капюшон: скорлупа вокруг черепа, спереди вырез; карман и шнурки
    A(SHIRT, 'head', H + V(0, 7.6, -4.6), H + V(0, 0, -3.6), 15.0, 14.2, 4); A(SHIRT, 'head', H + V(0, -6, -4), H + V(0, -14, -3), 12.0, 10.4, 4); ring(F, SHIRT, 'chest', (0, 130, -1), 9.4, 9.2, 3.2, 12, -2.2, 3); A(SHIRT, 'spine', (-6.5, 95, 8.2), (6.5, 95, 8.2), 4.6, None, 1.2, (1, 1.2, .5)); [A(ACC, 'chest', (x, 129, 11.0), (x * 1.15, 114 - 2 * x, 11.4), .95, None, .3) for x in (3.4, -3.4)]; ring(F, SHIRT, 'head', H + V(0, -1.2, 6.2), 11.9, 1.6, 1.9, 20, 15.4, 1.4)
    for i, (x, y, zz, d) in enumerate(((-5, 11, 7, (-.5, -.2, .9)), (1, 13, 7, (.2, -.3, 1)), (6, 11, 6, (.6, -.3, .8)))): tuft(F, H + V(x, y, zz), d, 5, 6.5, 1.35, 40 + i)
    F.fold = {SHIRT: lambda p: folds(1.05)(p) * np.clip((140 - p[..., 1]) / 10, .25, 1), PANTS: folds(1.2, .38, 5.)}; rg, l1, l2 = rag(79, 3, sd=4), rag(15, 5, 'leg', 5), rag(29, 7, 'leg', 7); hl = [(V(8, 109, 9), 4.0), (V(-26, 110, -2), 4.0)]; hp = [(V(-9, 47, 7), 5.4), (V(9, 62, 7), 3.6)]
    def cs(p):
        d = rg(p); q = p - H; face = np.sqrt((q[..., 0] / 10.6) ** 2 + ((q[..., 1] + 1.5) / 14.0) ** 2 + ((q[..., 2] - 13.5) / 15.5) ** 2) - 1; d = np.maximum(d, -face * 10.5)
        for i, (c, r) in enumerate(hl): d = np.maximum(d, r + 1.1 * noise(p, .9, i) - np.sqrt(((p - c) ** 2).sum(-1)))
        return d
    def cp(p): d = np.where(p[..., 0] > 0, l1(p), l2(p)); [d := np.maximum(d, r + 1.1 * noise(p, .9, i + 5) - np.sqrt(((p - c) ** 2).sum(-1))) for i, (c, r) in enumerate(hp)]; return d
    F.cut = {SHIRT: cs, PANTS: cp}; return F, {'hair': (.30, .17, .08), 'acc': (.86, .84, .78), 'sneak': 1, 'out': {'h': 1.68}}
def tolstyak():
    F = Fig(joints((25, 124, -2), (43, 104, -3), (55, 85, 3), (11.5, 76, 0), (13.5, 42, 2), (14.5, 9, -1.5), hips=80, chest=114, neck=133, jaw=(0, 141, 4))); A = F.add
    for m, e in ((SKIN, 0), (SHIRT, 1.2)): A(m, 'hips', (-7, 82, 0), (7, 82, 0), 17 + e, None, 6, (1, 1, .92)); A(m, 'spine', (0, 96, 7), (0, 99, 7), 24.5 + e, None, 8); A(m, 'chest', (-8, 114, 0), (8, 114, 0), 18.5 + e, None, 7, (1, 1, .88)); A(m, 'chest', (-20, 125, -2), (20, 125, -2), 8.6 + e, None, 7); [A(m, 'chest', (x, 112, 13), (x * 1.2, 111, 14), 7.4 + e, None, 5) for x in (9, -9)]
    A(SKIN, 'head', (0, 126, -2), (0, 138, 1), 9.6, 9.6, 5); limbs(F, (8.2, 6.6, 4.4), (11.0, 7.6, 5.0), 1.5, 1.3, (-.22, -.35), 1.18, (1, 1), fb=1.12); A(PANTS, 'hips', (-7, 77, -.5), (7, 77, -.5), 17.6, None, 6, (1, 1, .92)); H = V(0, 149.5, 5); head(F, H, 1.04, 1.06, seed=14, lid=(.2, .35), big=(3.3, 3.8), gap=(1, 5, 12)); A(SKIN, 'jaw', H + V(-7, -14.5, 3), H + V(7, -14.5, 3), 6.0, None, 4); [A(SKIN, 'head', H + V(9 * x, -7, 3), H + V(8 * x, -9, 5), 5.6, None, 4) for x in (1, -1)]
    F.N.insert(0, (V(0, 91, 34), V(0, 91, 31), 1.7, 1.3, 1.6, None)); F.dark.append((V(0, 91, 30), 3.4, .7)); ring(F, SHOE, 'hips', (0, 78.5, 1.5), 19.6, 18.4, 1.7, 16, -4.5); ring(F, SHIRT, 'chest', (0, 131, -.5), 10.6, 10.2, 1.5, 12, -2.4)
    for i, (x, y, zz, d) in enumerate(((3, 20, -3, (.4, 1, .1)), (-4, 20, -4, (-.4, 1, -.1)), (0, 21, 0, (0, 1, .3)))): tuft(F, H + V(x, y, zz), d, 3, 7.5, 1.0, 60 + i)
    F.fold = {SHIRT: folds(.75, .34, 3.), PANTS: folds(1.1, .36, 6.)}; rg, l1, l2 = rag(94, 5, sd=2), rag(15, 5, 'leg', 1), rag(24, 7, 'leg', 4); hl = [(V(-15, 108, 18), 4.4), (V(20, 116, 12), 3.6)]; hp = [(V(14, 46, 11), 5.4)]
    def cs(p): d = rg(p) - np.clip(p[..., 2], -20, 30) * .16; [d := np.maximum(d, r + 1.1 * noise(p, .9, i) - np.sqrt(((p - c) ** 2).sum(-1))) for i, (c, r) in enumerate(hl)]; return d
    def cp(p): d = np.where(p[..., 0] > 0, l1(p), l2(p)); d = np.maximum(d, p[..., 1] - 82 + np.clip(p[..., 2], -20, 30) * .22); [d := np.maximum(d, r + 1.1 * noise(p, .9, i + 5) - np.sqrt(((p - c) ** 2).sum(-1))) for i, (c, r) in enumerate(hp)]; return d
    F.cut = {SHIRT: cs, PANTS: cp}; return F, {'hair': (.16, .13, .11), 'acc': (.8, .7, .2), 'out': {'h': 1.70}}
def gromila():
    F = Fig(joints((29, 125, -3), (50, 98, -4), (64, 70, 4), (12, 74, 0), (15, 41, 3), (16, 9, -1.5), hips=78, chest=112, neck=130, jaw=(0, 135, 11))); A = F.add
    for m, e in ((SKIN, 0), (PANTS, 1.3)):
        A(m, 'hips', (-7, 80, 0), (7, 80, 0), 15 + e, None, 6, (1, 1, .9)); A(m, 'spine', (0, 91, 2), (0, 102, 1), 16.5 + e, 18 + e, 7, (1, 1, .9)); A(m, 'chest', (-11, 115, -2), (11, 115, -2), 19 + e, None, 7, (1, 1, .82))
    [(A(m, 'chest', (-24, 127, -4), (24, 127, -4), 11.5 + e, None, 7), A(m, 'chest', (0, 132, -9), (0, 130, -9), 13 + e, None, 7), [A(m, 'chest', (x, 119, 11), (x * 1.25, 118, 11), 8.5 + e, None, 5) for x in (10, -10)]) for m, e in ((SKIN, 0), (PANTS, 1.5))]; A(SKIN, 'head', (0, 129, -3), (0, 137, 5), 10, 9, 5)
    limbs(F, (10.8, 9.2, 7.6), (11.5, 8.6, 6.0), 1.4, 1.5, (None, None), 1.75, (1, 1), .85, fb=1.25); [A(SKIN, 'f' + n, F.J['f' + n] + (F.J['w' + n] - F.J['f' + n]) * .2, F.J['f' + n] + (F.J['w' + n] - F.J['f' + n]) * .62, 10.6, 10.0, 3) for n in 'LR']; H = V(0, 143.5, 12.5); head(F, H, .92, 1.16, seed=21, lid=(1.25, 1.1), big=(3.3, 3.3), gap=(3, 13)); A(SKIN, 'jaw', H + V(-6, -16.5, 6), H + V(6, -16.5, 6), 5.2, None, 3)
    for x in (1, -1): A(ACC, 'chest', (12.4 * x, 116.5, 20.2), (12.4 * x, 116.5, 20.6), 2.4, None, 0, (1, 1, .6))
    # каска: купол, гребень и козырёк
    A(ACC, 'head', H + V(0, 8.2, -3.4), H + V(0, 6.4, -3.2), 14.6, None, 0); ring(F, ACC, 'head', H + V(0, 6.2, -2.6), 14.4, 15.6, 1.25, 18, .6, .8); A(ACC, 'head', H + V(-6, 6.6, 12.5), H + V(6, 6.6, 12.5), 5.2, None, 1.5, (1, .26, 1)); [A(ACC, 'head', H + V(x, 21.8, -11), H + V(x, 22.2, 3), 1.25, None, 1) for x in (0, 3.6, -3.6)]
    F.fold = {PANTS: folds(1.15, .32, 2.)}; l1, l2 = rag(14, 5, 'leg', 3), rag(22, 7, 'leg', 6); hp = [(V(15, 44, 11), 5.8), (V(-13, 62, 11), 4.8), (V(8, 96, 17), 4.0)]
    def cp(p):
        d = np.where(p[..., 0] > 0, l1(p), l2(p)); bib = np.maximum(p[..., 1] - 119 - 1.5 * noise(p, .5, 2), np.maximum(np.abs(p[..., 0]) - 14, 2 - p[..., 2])); waist = p[..., 1] - 95 - 1.5 * noise(p, .4, 1); st = np.maximum((108 - p[..., 1]) * (p[..., 2] > 0), np.abs(np.abs(p[..., 0]) - 12.4) - 2.9); d = np.maximum(d, np.minimum(np.minimum(bib, waist), st))
        for i, (c, r) in enumerate(hp): d = np.maximum(d, r + 1.1 * noise(p, .9, i + 5) - np.sqrt(((p - c) ** 2).sum(-1)))
        return d
    def ca(p): q = p - H; return np.where(q[..., 1] > -14, np.maximum((5.6 - q[..., 1]), 1.6 - np.sqrt((q[..., 0] - 7 - .8 * np.sin(q[..., 1] * 1.3)) ** 2 + np.minimum(0, q[..., 1] - 12) ** 2 + np.minimum(0, q[..., 2] - 2) ** 2) * 1.6), -9.)
    F.cut = {PANTS: cp, ACC: ca}; return F, {'hair': (.1, .1, .1), 'acc': (.95, .58, .07), 'accr': .38, 'out': {'h': 1.66}}
KINDS = {'hodok': (hodok, 6200, 5600), 'begun': (begun, 5600, 5400), 'tolstyak': (tolstyak, 6200, 5400), 'gromila': (gromila, 8200, 6200)}
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a in KINDS] or KINDS:
        t = time.time(); f, nb, nh = KINDS[n]; F, M = f(); fa = 2 if '--fast' in sys.argv else 1; cy = F.J['head'][1]; b = mesh(F.part(False), (-86, -1.5, -36), (86, cy + 22, 44), .8 * fa, nb); h = mesh(F.part(True), (-26, cy - 3.5, -30), (26, cy + 50, 34), .42 * fa, nh); finish(F, [b, h], n, M); print(round(time.time() - t), 'с')
