// Поиск пути по клеткам — нужен только ботам.
import { MAP } from './map.js';
const C = 0.25, NX = Math.round(MAP.W / C), NZ = Math.round(MAP.D / C);
const ix = x => Math.min(NX - 1, Math.max(0, Math.floor((x + MAP.W / 2) / C)));
const iz = z => Math.min(NZ - 1, Math.max(0, Math.floor((z + MAP.D / 2) / C)));
const cx = i => (i + 0.5) * C - MAP.W / 2, cz = j => (j + 0.5) * C - MAP.D / 2;

function grid(r, robot) {
  const g = new Uint8Array(NX * NZ);
  const boxes = MAP.walls.map(w => ({ x0: w[0], z0: w[1], x1: w[2], z1: w[3] }));
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {
    const x = cx(i), z = cz(j);
    let b = x < -8 + r || x > 8 - r || z < -4.5 + r || z > 4.5 - r;
    for (const w of boxes) { const dx = x - Math.max(w.x0, Math.min(x, w.x1)), dz = z - Math.max(w.z0, Math.min(z, w.z1)); if (dx * dx + dz * dz < r * r) b = true; }
    for (const s of MAP.solids) {
      if (robot && s.under) continue;
      if (s.r) { if ((x - s.x) ** 2 + (z - s.z) ** 2 < (s.r + r) ** 2) b = true; continue; }
      const dx = x - Math.max(s.x0, Math.min(x, s.x1)), dz = z - Math.max(s.z0, Math.min(z, s.z1)); if (dx * dx + dz * dz < r * r) b = true;
    }
    g[j * NX + i] = b ? 1 : 0;
  }
  return g;
}
const G = { runner: grid(0.3, false), robot: grid(0.42, true) };
export function free(kind, x, z) { return !G[kind][iz(z) * NX + ix(x)]; }
function nearestFree(g, i, j) {
  if (!g[j * NX + i]) return [i, j];
  for (let r = 1; r < 8; r++) { let best = null, bd = 1e9; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const p = i + a, q = j + b; if (p < 0 || q < 0 || p >= NX || q >= NZ || g[q * NX + p]) continue; const d = a * a + b * b; if (d < bd) { bd = d; best = [p, q]; } } if (best) return best; }
  return [i, j];
}
const D8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]];
const gs = new Float32Array(NX * NZ), from = new Int32Array(NX * NZ), heapK = new Float32Array(NX * NZ * 4), heapV = new Int32Array(NX * NZ * 4);
let hn = 0;
function push(k, v) { let i = hn++; while (i) { const p = (i - 1) >> 1; if (heapK[p] <= k) break; heapK[i] = heapK[p]; heapV[i] = heapV[p]; i = p; } heapK[i] = k; heapV[i] = v; }
function pop() { const v = heapV[0]; hn--; const k = heapK[hn], w = heapV[hn]; let i = 0; for (;;) { let c = i * 2 + 1; if (c >= hn) break; if (c + 1 < hn && heapK[c + 1] < heapK[c]) c++; if (heapK[c] >= k) break; heapK[i] = heapK[c]; heapV[i] = heapV[c]; i = c; } heapK[i] = k; heapV[i] = w; return v; }
// avoid: {x,z,r,w} — место, которое лучше обойти
export function path(kind, x0, z0, x1, z1, avoid) {
  const g = G[kind];
  const [a, b] = nearestFree(g, ix(x0), iz(z0)), [c, d] = nearestFree(g, ix(x1), iz(z1));
  const s = b * NX + a, t = d * NX + c;
  gs.fill(1e9); from.fill(-1); hn = 0; gs[s] = 0; push(0, s);
  while (hn) {
    const v = pop(); if (v === t) break;
    const i = v % NX, j = (v / NX) | 0, gv = gs[v];
    for (const [p, q, w] of D8) {
      const ni = i + p, nj = j + q; if (ni < 0 || nj < 0 || ni >= NX || nj >= NZ) continue;
      const n = nj * NX + ni; if (g[n]) continue;
      if (p && q && (g[j * NX + ni] || g[nj * NX + i])) continue;
      let cost = w * C;
      if (avoid) { const dd = Math.hypot(cx(ni) - avoid.x, cz(nj) - avoid.z); if (dd < avoid.r) cost *= 1 + avoid.w * (1 - dd / avoid.r); }
      const ng = gv + cost; if (ng < gs[n]) { gs[n] = ng; from[n] = v; push(ng + Math.hypot(ni - c, nj - d) * C, n); }
    }
  }
  if (from[t] < 0 && t !== s) return { len: 1e9, pts: [{ x: x1, z: z1 }] };
  const pts = []; for (let v = t; v !== s && v >= 0; v = from[v]) pts.push({ x: cx(v % NX), z: cz((v / NX) | 0) });
  pts.reverse(); if (pts.length) pts[pts.length - 1] = { x: x1, z: z1 };
  return { len: gs[t], pts };
}
export function sight(kind, x0, z0, x1, z1) {
  const g = G[kind], d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / 0.12);
  for (let i = 1; i < n; i++) { const k = i / n; if (g[iz(z0 + (z1 - z0) * k) * NX + ix(x0 + (x1 - x0) * k)]) return false; }
  return true;
}
// куда идти прямо сейчас: дальняя точка пути, видимая по прямой
export function steer(kind, x, z, pts) {
  let k = 0; for (let i = Math.min(pts.length - 1, 14); i > 0; i--) if (sight(kind, x, z, pts[i].x, pts[i].z)) { k = i; break; }
  return pts[k] || { x, z };
}
