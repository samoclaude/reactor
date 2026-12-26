# Собирает геометрию, свет и картинки в файлы игры: data/<карта>.js, data/props.js, img/*.webp
# python tools/pack.py props | flat | train | club | yard | tex   (без слов — всё, что запечено)
import numpy as np, base64, json, sys, os, subprocess, cv2
from PIL import Image
def b64(b): return base64.b64encode(b).decode()
def enc_col(c): return np.clip(np.sqrt(np.clip(c, 0, 1)) * 255 + .5, 0, 255).astype(np.uint8)
def mesh(q, ix, lm=False, scale=3500.0, emit=False, uv=True):
    n = len(q); pos = np.clip(np.round(q[:, 0:3] * scale), -32767, 32767).astype('<i2'); nrm = np.clip(np.round(q[:, 3:6] * 127), -127, 127).astype('i1'); col = np.zeros((n, 4), np.uint8); col[:, :3] = enc_col(q[:, 6:9])
    col[:, 3] = np.clip(np.round(128 + q[:, 9] * 20), 0, 255) if emit else np.clip(np.round(q[:, 9] * 255), 0, 255)
    parts = [pos.tobytes(), nrm.tobytes(), col.tobytes()]
    if uv and lm: parts.append((q[:, 10:12].astype('<f4')).tobytes())
    if lm: parts.append(np.clip(np.round(q[:, 12:14] * 65535), 0, 65535).astype('<u2').tobytes())
    big = n > 65535; parts.append(ix.astype('<u4' if big else '<u2').tobytes()); return dict(n=n, i=len(ix), big=int(big), s=scale, u=int(uv)), b''.join(parts)
def js(name, items, extra=''):
    head, blob = {}, b''
    for k, (h, b) in items.items(): h['o'] = len(blob); b += b'\0' * (-len(b) % 4); blob += b; head[k] = h
    os.makedirs('data', exist_ok=True); open(f'data/{name}.js', 'w').write(f'export const head = {json.dumps(head, separators=(",", ":"))};\nexport const blob = "{b64(blob)}";\n' + extra); print(name, len(blob) // 1024, 'КБ')
# что и где лежит: пол для проб света, картинки с повтором, лист наклеек
MAPS = {
  'flat':  dict(W=16, D=9, floor=('kitchen', 'wood', 'bathfloor'), tile=dict(wood=(768, 86), kitchen=(256, 88), bathwall=(256, 88), bathfloor=(256, 88)), decal='decal'),
  'train': dict(W=16, D=6, floor=('lino', 'bathfloor', 'd_train'), tile=dict(lino=(512, 84), bathwall=(256, 88), bathfloor=(256, 88)), decal='d_train'),
  'club':  dict(W=16, D=9, floor=('carpet', 'bathfloor', 'd_club'), tile=dict(carpet=(512, 84), bathwall=(256, 88), bathfloor=(256, 88)), decal='d_club'),
  'yard':  dict(W=16, D=9, floor=('grass', 'soil', 'd_yard'), tile=dict(grass=(768, 84), soil=(384, 84), planks=(512, 84)), decal='d_yard'),
}
def grow(L, m, n):
    v = m.copy()
    for _ in range(n):
        f = v.astype(np.float32); k = np.ones((3, 3), np.float32); num = cv2.filter2D(L * f[..., None], -1, k, borderType=cv2.BORDER_CONSTANT); den = cv2.filter2D(f, -1, k, borderType=cv2.BORDER_CONSTANT); fill = (~v) & (den > .5); L[fill] = num[fill] / den[fill][:, None]; v |= fill
        if v.all(): break
    return L, v
def denoise(L):
    import pyoidn; root = os.path.dirname(pyoidn.__file__) + '/oidn'; t = '/tmp/work/dn%d' % os.getpid()
    open(t + 'i.pfm', 'wb').write(b'PF\n%d %d\n-1.0\n' % (L.shape[1], L.shape[0]) + L.astype('<f4').tobytes()); subprocess.run([root + '/bin/oidnDenoise', '-f', 'RTLightmap', '--hdr', t + 'i.pfm', '-o', t + 'o.pfm'], env={**os.environ, 'LD_LIBRARY_PATH': root + '/lib'}, check=True, stdout=subprocess.DEVNULL)
    raw = open(t + 'o.pfm', 'rb').read(); i = 0
    for _ in range(3): i = raw.index(b'\n', i) + 1
    return np.frombuffer(raw[i:], '<f4').reshape(L.shape).copy()
def pack_map(id):
    C, SRC = MAPS[id], ('build' if id == 'flat' else f'build/{id}'); z = np.load(SRC + '/flat_mesh.npz'); it = {}; info = {}; P = {}; NX, NZ = 64, round(64 * C['D'] / C['W'])
    for k in [k[:-3] for k in z.files if k.endswith('__v')]: it[k] = mesh(z[k + '__v'], z[k + '__i'], lm=True, emit=True, uv=k != 'plain', scale=min(3500.0, 32000 / max(1, np.abs(z[k + '__v'][:, :3]).max())))
    for s in ('on', 'off'):
        a = np.load(f'{SRC}/lm_{s}.npy'); m = a[..., 3] > .5; L = a[..., :3].astype(np.float32); L[~m] = 0; L, v = grow(L, m, 24); L[~v] = L[m].mean(0); L = denoise(L); L[~m] = 0; L, _ = grow(L, m, 12)
        M = max(1.0, min(6.0, float(np.percentile(L[m].max(1), 99.93)))); info[s] = round(M, 4); Image.fromarray((np.sqrt(np.clip(L / M, 0, 1))[::-1] * 255 + .5).astype(np.uint8)).save(f'img/{id}_{s}.webp', quality=92, method=6); print(id, s, 'макс', round(M, 2), os.path.getsize(f'img/{id}_{s}.webp') // 1024, 'КБ')
        RES = a.shape[0]; g = np.zeros((NZ, NX, 3), np.float32); w = np.zeros((NZ, NX), np.float32); top = np.full((NZ, NX), -1.0, np.float32) # пробы света: пол по сетке
        for k in C['floor']:
            if k + '__v' not in z.files: continue
            V = z[k + '__v']; I = z[k + '__i'].reshape(-1, 3)
            for t in I:
                if V[t][:, 1].max() > .06 or V[t][0, 4] < .8: continue
                p = V[t][:, [0, 2]]; u = V[t][:, 12:14]; T = np.array([p[1] - p[0], p[2] - p[0]]).T; det = np.linalg.det(T)
                if abs(det) < 1e-7: continue
                Ti = np.linalg.inv(T); X, Zz = np.meshgrid((np.arange(NX) + .5) / NX * C['W'] - C['W'] / 2, (np.arange(NZ) + .5) / NZ * C['D'] - C['D'] / 2); b0 = Ti[0, 0] * (X - p[0, 0]) + Ti[0, 1] * (Zz - p[0, 1]); b1 = Ti[1, 0] * (X - p[0, 0]) + Ti[1, 1] * (Zz - p[0, 1])
                for j, i in zip(*np.nonzero((b0 >= -.02) & (b1 >= -.02) & (b0 + b1 <= 1.02) & (V[t][:, 1].mean() > top))):
                    uv = u[0] + b0[j, i] * (u[1] - u[0]) + b1[j, i] * (u[2] - u[0]); x, y = int(uv[0] * RES), int(uv[1] * RES); r = max(2, RES // 512); c = a[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]; mm = c[..., 3] > .5
                    if mm.any(): g[j, i] = np.median(c[mm][:, :3], 0); w[j, i] = 1; top[j, i] = V[t][:, 1].mean()
        for _ in range(60):
            if w.all(): break
            k = np.ones((3, 3), np.float32); num = cv2.filter2D(g * w[..., None], -1, k); den = cv2.filter2D(w, -1, k); fl = (w == 0) & (den > 0); g[fl] = num[fl] / den[fl][:, None]; w[fl] = 1
        g = cv2.GaussianBlur(g, (5, 5), 1.1); P[s] = b64(np.clip(np.sqrt(np.clip(g, 0, 4) / 4) * 255, 0, 255).astype(np.uint8).tobytes())
    js(id, it, f'export const light = {{ nx: {NX}, nz: {NZ}, w: {C["W"]}, d: {C["D"]}, scale: {json.dumps(info)}, on: "{P["on"]}", off: "{P["off"]}" }};\nexport const tex = {json.dumps(dict(tile=list(C["tile"]), decal=C["decal"]))};\n')
A = sys.argv[1:] or ['props', 'tex'] + [m for m in MAPS if os.path.exists(f'build/{"" if m == "flat" else m + "/"}lm_off.npy')]; os.makedirs('img', exist_ok=True)
def pics(n, s, q):
    if not os.path.exists(f'build/tex/{n}.png'): return
    im = Image.open(f'build/tex/{n}.png').convert('RGB'); im = im if s is None else im.resize((s, s), Image.LANCZOS); im.save(f'img/{n}.webp', quality=q, method=6)
if 'props' in A:
    # общие части — в props.js, части карты — в p_<карта>.js
    OWN = {'train': ('cart', 'eye', 'pupil', 'lid', 'melon', 'parcel_train', 'door_train'), 'club': ('car_', 'eye', 'pupil', 'lid', 'chair', 'parcel_club', 'door_club'), 'yard': ('goose', 'hen', 'hwing', 'apple', 'parcel_yard', 'door_yard')}; ALL = {}
    for f in ('build/props.npz', 'build/props2.npz'):
        z = np.load(f)
        for k in [k[:-3] for k in z.files if k.endswith('__v')]: q = z[k + '__v']; h, b = mesh(q[:, :10], z[k + '__i'], scale=12000.0 if abs(q[:, :3]).max() < 2.7 else 3500.0); h['p'] = [round(float(v), 4) for v in z[k + '__p']]; ALL[k] = (h, b)
    mine = lambda k, L: any(k == p or k.startswith(p) and p not in ('eye', 'lid', 'pupil', 'apple', 'melon') for p in L); used = set()
    for id, L in OWN.items(): it = {k: (dict(v[0]), v[1]) for k, v in ALL.items() if mine(k, L)}; used |= set(it); js('p_' + id, it)
    js('props', {k: v for k, v in ALL.items() if k not in used})
if 'tex' in A:
    for m in MAPS.values(): [pics(n, *v) for n, v in m['tile'].items()]; pics(m['decal'], None, 90)
for m in MAPS:
    if m in A: pack_map(m)
