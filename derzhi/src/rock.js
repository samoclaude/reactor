// Камень: шум, гора-столб, уступы, луг и дальние хребты. Всё строится на ходу из номера горы.
import { T, srgb } from './gfx.js'; import { K, rng } from './sim.js';
const { sin, cos, abs, min, max, floor, hypot, PI, sqrt, pow } = Math, lerp = (a, b, k) => a + (b - a) * k, cl = v => v < 0 ? 0 : v > 1 ? 1 : v, sm = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const PT = new Uint8Array(512); { const r = rng(77), p = Array.from({ length: 256 }, (_, i) => i); for (let i = 255; i > 0; i--) { const j = r() * (i + 1) | 0;[p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) PT[i] = p[i & 255]; }
const gr = (h, x, y, z) => { h &= 15; const u = h < 8 ? x : y, v = h < 4 ? y : h === 12 || h === 14 ? x : z; return (h & 1 ? -u : u) + (h & 2 ? -v : v); };
export function noise(x, y, z) { const X = floor(x), Y = floor(y), Z = floor(z); x -= X; y -= Y; z -= Z; const a = X & 255, b = Y & 255, c = Z & 255, u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10); const A = PT[a] + b, AA = PT[A] + c, AB = PT[A + 1] + c, B = PT[a + 1] + b, BA = PT[B] + c, BB = PT[B + 1] + c;
  return lerp(lerp(lerp(gr(PT[AA], x, y, z), gr(PT[BA], x - 1, y, z), u), lerp(gr(PT[AB], x, y - 1, z), gr(PT[BB], x - 1, y - 1, z), u), v), lerp(lerp(gr(PT[AA + 1], x, y, z - 1), gr(PT[BA + 1], x - 1, y, z - 1), u), lerp(gr(PT[AB + 1], x, y - 1, z - 1), gr(PT[BB + 1], x - 1, y - 1, z - 1), u), v), w); }
export const fbm = (x, y, z, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += noise(x, y, z) * a; x *= 2.03; y *= 2.03; z *= 2.03; a *= .5; } return s; };
const ridge = (x, y, z, o = 4) => { let s = 0, a = .5, p = 1; for (let i = 0; i < o; i++) { const n = 1 - abs(noise(x, y, z)) * 1.6; s += n * n * a * p; p = cl(n * n * 1.4); x *= 2.07; y *= 2.07; z *= 2.07; a *= .5; } return s; };
const mixc = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
// цвета зон: верх, верх светлее, камень, камень светлее, низ
export const PAL = {
  grass: { t: srgb('#4a8f34'), t2: srgb('#97c94c'), r: srgb('#8a6a55'), r2: srgb('#cba784'), d: srgb('#5b4038'), lip: .30 },
  moss: { t: srgb('#2f7a45'), t2: srgb('#7fbf55'), r: srgb('#6a665f'), r2: srgb('#a89f8d'), d: srgb('#3d3b41'), lip: .28 },
  rock: { t: srgb('#c79a52'), t2: srgb('#ecc97a'), r: srgb('#a05a44'), r2: srgb('#dc9468'), d: srgb('#5d3440'), lip: .20 },
  snow: { t: srgb('#e4eefb'), t2: srgb('#ffffff'), r: srgb('#6b7ba6'), r2: srgb('#a5b6da'), d: srgb('#3d4676'), lip: .36 },
  night: { t: srgb('#b9c8f4'), t2: srgb('#f0f4ff'), r: srgb('#4b4a7c'), r2: srgb('#8080b8'), d: srgb('#292a55'), lip: .32 },
};
const ICE = { t: srgb('#8fd3f2'), t2: srgb('#d9f6ff'), r: srgb('#4f8fc4'), r2: srgb('#a4d8f4'), d: srgb('#2c4f8e'), lip: .16 };
export const at = (x, y, r, o) => { const a = x / K.R; return o.set(sin(a) * r, y, cos(a) * r); };
export class Geo { // копилка треугольников
  constructor() { this.p = []; this.c = []; this.e = []; this.i = []; }
  v(x, y, z, c, ao, ro, dt, em = 0) { this.p.push(x, y, z); this.c.push(cl(c[0]) * 255, cl(c[1]) * 255, cl(c[2]) * 255, cl(ao) * 255); this.e.push(ro * 255, em * 255, 0, dt * 255); return this.p.length / 3 - 1; }
  grid(o, w, h, loop) { for (let j = 0; j < h - 1; j++) for (let i = 0; i < (loop ? w : w - 1); i++) { const a = o + j * w + i, b = o + j * w + (i + 1) % w, c = a + w, d = b + w; this.i.push(a, b, d, a, d, c); } }
  done(flip) {
    const g = new T.BufferGeometry(), p = new Float32Array(this.p), n = new Float32Array(p.length), I = this.i; if (flip) for (let k = 0; k < I.length; k += 3) { const t = I[k]; I[k] = I[k + 1]; I[k + 1] = t; }
    for (let k = 0; k < I.length; k += 3) { const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [a, b, c]) { n[q] += x; n[q + 1] += y; n[q + 2] += z; } }
    for (let k = 0; k < n.length; k += 3) { const l = hypot(n[k], n[k + 1], n[k + 2]) || 1; n[k] /= l; n[k + 1] /= l; n[k + 2] /= l; }
    g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(n, 3)); g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(this.c), 4, true)); g.setAttribute('aext', new T.BufferAttribute(new Uint8Array(this.e), 4, true)); g.setIndex(new T.BufferAttribute(p.length / 3 > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); g.computeBoundingSphere(); return g;
  }
}
/* ---------- столб горы ---------- */
export class Mountain {
  constructor(level) { this.s = level.seed % 97; this.top = level.top.y; this.z = level.zones.map(z => z.y); this.lv = level; }
  zone(y) { let k = 0; for (let i = 0; i < this.z.length; i++) if (y >= this.z[i] - 1.5) k = i; return k; }
  pal(y) { const L = ['grass', 'moss', 'rock', 'snow', 'night']; let k = 0, f = 0; for (let i = 1; i < 5; i++) { const q = sm(-4, 4, y - this.z[i]); if (q > 0) { k = i - 1; f = q; if (q >= 1) { k = i; f = 0; } } } const A = PAL[L[k]], B = PAL[L[min(4, k + 1)]]; if (!f) return A; const o = {}; for (const n of ['t', 't2', 'r', 'r2', 'd']) o[n] = mixc(A[n], B[n], f); return o; }
  r(a, y) { // радиус камня под углом a на высоте y
    const s = this.s, cx = cos(a), sx = sin(a), t = y / this.top; let b = 8.7 - 1.7 * sm(.1, 1, t) + 5.5 * sm(1.5, -9, y); const w = y * .19 + fbm(cx * 1.3 + s, y * .03, sx * 1.3, 2) * 2.1, f = w - floor(w); const shelf = sm(.0, .5, f) * (1 - sm(.70, .96, f)); b += (shelf - .5) * 1.7;
    b += (ridge(cx * 1.9 + s, y * .085, sx * 1.9, 4) - .45) * 2.3 + fbm(cx * 5 + s, y * .5, sx * 5, 3) * .7; b = min(b, y < 0 ? 40 : 10.4); const u = (y - this.top + 6) / 5.2; return u > 0 ? b * sqrt(max(0, 1 - min(1, u) ** 2.4)) : b;
  }
  build() { // кольцами по 12 м, чтобы не рисовать всю гору сразу
    const out = [], N = 140, dy = .44, y0 = -9, y1 = this.top - .7, rows = Math.ceil((y1 - y0) / dy), per = 27; const RR = new Float32Array((rows + 1) * N); for (let j = 0; j <= rows; j++) for (let i = 0; i < N; i++) RR[j * N + i] = this.r(i / N * 2 * PI, y0 + j * dy);
    this.RR = RR; this.N = N; this.dy = dy; this.y0 = y0; this.rows = rows;
    for (let b = 0; b < rows; b += per) {
      const G = new Geo(), e = min(rows, b + per); for (let j = b; j <= e; j++) { const y = y0 + j * dy, P = this.pal(y); for (let i = 0; i < N; i++) {
          const a = i / N * 2 * PI, r = RR[j * N + i], up = RR[max(0, j - 1) * N + i] - RR[min(rows, j + 1) * N + i], sl = up / (dy * 2), x = sin(a) * r, z = cos(a) * r; let av = 0; for (const [q, w] of [[-3, 1], [3, 1]]) av += RR[j * N + (i + q + N) % N] * w; for (const q of [-3, 3]) av += RR[min(rows, max(0, j + q)) * N + i]; const ao = cl(.92 + (r - av / 4) * .62);
          const st = sin(y * 2.1 + fbm(x * .2, y * .2, z * .2, 2) * 5) * .5 + .5; let c = mixc(P.r, P.r2, cl(.30 + st * .42 + fbm(x * .5, y * .5, z * .5, 2) * .9)); c = mixc(c, P.d, cl((.6 - ao) * 1.1)); const g = sm(.35, .95, sl + fbm(x * .7, y * .7, z * .7, 2) * .5); c = mixc(c, mixc(P.t, P.t2, cl(.35 + noise(x, y, z) * .8)), g); G.v(x, y, z, c, ao, .95, 1 - g * .8);
        } } G.grid(0, N, e - b + 1, true); const g = G.done(), nn = g.attributes.normal.array; for (let j = b, q = 0; j <= e; j++) for (let i = 0; i < N; i++, q += 3) { // нормали из всей сетки, чтобы не было шва между кольцами
        const da = 2 * PI / N, a = i * da, r = RR[j * N + i], ra = (RR[j * N + (i + 1) % N] - RR[j * N + (i + N - 1) % N]) / (2 * da), j0 = max(0, j - 1), j1 = min(rows, j + 1), ry = (RR[j1 * N + i] - RR[j0 * N + i]) / (dy * (j1 - j0 || 1)), t = -ra / max(r, .5); const nr = 1, x = sin(a) * nr + cos(a) * t, z = cos(a) * nr - sin(a) * t, y = -ry, l = hypot(x, y, z) || 1; nn[q] = x / l; nn[q + 1] = y / l; nn[q + 2] = z / l; }
      g.userData.y = [y0 + b * dy, y0 + e * dy]; out.push(g);
    } return out;
  }
  // места для деревьев на полках горы
  spots(n, r) { const o = []; for (let k = 0; k < n * 30 && o.length < n; k++) { const j = 2 + (r() * (this.rows - 4) | 0), i = r() * this.N | 0, R = this.RR, N = this.N, sl = (R[(j - 1) * N + i] - R[(j + 1) * N + i]) / (this.dy * 2); if (sl < .75) continue; const y = this.y0 + j * this.dy; if (y < -1 || y > this.top - 7) continue; o.push({ a: i / N * 2 * PI, y, r: (R[j * N + i] + R[(j - 1) * N + i]) / 2, sl }); } return o; }
}
/* ---------- уступ ---------- */
const PR = [[.0, 0, 0], [.45, 0, 0], [.8, 0, 0], [.95, -.015, 0], [1.03, -.10, 0], [1.05, -1, 1], [.95, -1.12, 2], [.99, .28, 3], [.93, .5, 3], [.76, .72, 3], [.48, .9, 3], [.0, 1, 3]];
export function island(G, x, y, w, o) { // o: {pal, ice, solid, h, seed, rest}
  const P = o.ice ? ICE : PAL[o.pal], s = o.seed, hw = w / 2 + .1, N = Math.round(18 + w * 3.4), base = G.p.length / 3, dep = o.solid ? o.h : min(2.6, .85 + w * .36), f = 1.2, bk = o.back || 1.35, lip = P.lip; const V = new T.Vector3();
  PR.forEach(([k, py, kind], j) => { for (let i = 0; i < N; i++) {
      const a = i / N * 2 * PI, ca = cos(a), sa = sin(a), e = .5, su = Math.sign(ca) * pow(abs(ca), e), sv = Math.sign(sa) * pow(abs(sa), e); let kk = k, yy = py; const q = noise(su * 1.7 + s, s * .7, sv * 1.7 + s * 1.3);
      if (kind === 1) { yy = -lip * (.75 + .7 * cl(.5 + noise(ca * hw * 1.5 + s, 3.1, sa * 3 + s) * 1.3)); kk += q * .04; } else if (kind === 2) yy = -lip * .82; else if (kind === 3) { if (o.solid) { kk = j === PR.length - 1 ? 0 : j === PR.length - 2 ? .62 : lerp(.98, .86, py); yy = -lip - (o.h - lip) * py - (py > .8 ? .5 : 0); } else yy = -lip - (dep - lip) * py; const d = noise(su * hw * .9 + s, yy * 1.1, sv * 1.4 + s) * .34 + noise(su * hw * 2.3 + s, yy * 2.4, sv * 3 + s) * .14; kk *= 1 + d * (o.solid ? .32 : .55); yy += j < PR.length - 1 ? noise(su * hw * 1.3 + s, 9.1, sv * 2 + s) * .22 : 0; }
      const u = su * hw * kk, v = sv * (sv > 0 ? f : bk) * kk, px = x + u; at(px, 0, K.R + v, V); let c, ao = 1, dt = 0, ro = .95; const n = noise(px * .9 + s, y, v * 1.1);
      if (kind < 2) { c = mixc(P.t, P.t2, cl(.5 + n * .9 + (kind === 1 ? -.35 : 0) + (k > .9 && kind === 0 ? .18 : 0))); ao = kind === 1 ? .78 : 1; dt = .1; if (o.ice) { ro = .12; dt = 0; } } else if (kind === 2) { c = P.d; ao = .32; dt = .6; } else { const st = sin((y + yy) * 5 + n * 5) * .5 + .5; c = mixc(P.r, P.r2, cl(.3 + st * .4 + n * .7)); c = mixc(c, P.d, cl(py * .55)); ao = o.solid ? .9 - .35 * cl(py - .6) : .86 - .42 * py; if (py < .3) ao *= .7; dt = 1; if (o.ice) { ro = .2; dt = .35; } }
      G.v(V.x, y + yy, V.z, c, ao, ro, dt);
    } }); G.grid(base, N, PR.length, true);
}
export function arm(G, x, y, w, R1, P0, s) { // каменная «рука» от уступа к горе
  const P = PAL[P0], M = 9, n = 6, base = G.p.length / 3, V = new T.Vector3(), hw = min(1.5, .35 + w * .22); for (let j = 0; j < n; j++) { const t = j / (n - 1), r = lerp(K.R - .5, R1, t), yy = y - .75 - 1.5 * t * t - .15, a = lerp(.62, 1.25, t) * hw, b = lerp(.34, .95, t); for (let i = 0; i < M; i++) { const q = i / M * 2 * PI, d = 1 + noise(cos(q) * 1.3 + s, t * 3, sin(q) * 1.3 + x) * .6; at(x + cos(q) * a * d, 0, r, V); const c = mixc(mixc(P.r, P.r2, cl(.4 + sin(q) * .3 + noise(x + t * 3, q, s) * .5)), P.d, t * .4); G.v(V.x, yy + sin(q) * b * d, V.z, c, .78 - .3 * t + (sin(q) > .4 ? .15 : -.12), .95, 1); } } G.grid(base, M, n, true);
}
/* ---------- луг внизу и даль ---------- */
export const meadowY = (x, z) => { const r = hypot(x, z); return -2.45 - 7 * sm(24, 80, r) - 26 * sm(70, 170, r) + fbm(x * .06, 2, z * .06, 3) * 2.2 * sm(17, 34, r) + fbm(x * .2, 5, z * .2, 2) * .3; };
export function meadow() {
  const G = new Geo(), N = 96, R = [6, 8, 9.5, 11, 12.5, 14, 15.5, 17, 19, 21, 24, 27, 31, 36, 42, 50, 60, 74, 92, 115, 145, 180, 240, 340]; const A = PAL.grass; R.forEach(r => { for (let i = 0; i < N; i++) { const a = i / N * 2 * PI, x = sin(a) * r, z = cos(a) * r, y = meadowY(x, z), n = fbm(x * .11, 1, z * .11, 3), far = sm(50, 170, r); let c = mixc(A.t, A.t2, cl(.42 + n * 1.5)); c = mixc(c, srgb('#e3d36c'), cl(noise(x * .05, 7, z * .05) * 1.6 - .3) * .6); c = mixc(c, srgb('#4d8a52'), far * .7); G.v(x, y, z, c, r < 9 ? .55 : 1, .95, .1); } }); G.grid(0, N, R.length, true); return G.done(true);
}
export function ranges() { // хребты Заилийского Алатау по кругу
  const out = []; for (const [R0, H, D, sd, base] of [[215, 40, 80, 3, -34], [330, 92, 120, 9, -40], [520, 165, 150, 15, -50]]) { const G = new Geo(), N = 220, M = 11; for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) {
      const t = j / (M - 1), a = i / N * 2 * PI, r = R0 + D * t, cx = cos(a), sx = sin(a), gap = R0 > 300 ? .55 + .45 * sm(-.75, .1, cos(a - 2.6)) : 1; const h = ridge(cx * 3.1 + sd, t * .55, sx * 3.1, 5) * H * sin(cl(t * 1.02) * PI * .62) * 1.25 * gap; const y = base + h, x = sx * r, z = cx * r; const k = h / H, sn = R0 > 300 ? sm(.46, .60, k + noise(x * .03, y * .04, z * .03) * .3 + noise(x * .09, y * .1, z * .09) * .16) : 0; let c = mixc(srgb('#2f5e4b'), srgb('#6a7f6a'), cl(k * 1.3 + noise(x * .02, 1, z * .02) * .4)); c = mixc(c, srgb('#6f7796'), sm(.25, .5, k)); c = mixc(c, srgb('#e9f0fc'), sn); G.v(x, y, z, c, .72 + .28 * cl(k * 1.6), .95, 0);
    } G.grid(0, N, M, true); const g = G.done(true), n = g.attributes.normal.array, c = g.attributes.acol.array; for (let i = 0; i < N * M; i++) { const d = max(0, n[i * 3] * -.62 + n[i * 3 + 1] * .34 + n[i * 3 + 2] * -.70), k = .52 + .5 * d; c[i * 4] *= k; c[i * 4 + 1] *= k * 1.01; c[i * 4 + 2] *= min(1, k * 1.09); n[i * 3] *= .25; n[i * 3 + 2] *= .25; } out.push(g); } return out;
}
