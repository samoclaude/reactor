// «Глаз»: люди в кадре, попал или нет, кто это. Координаты — в высотах экрана от перекрестья: (0, 0) — центр прицела, вниз и вправо плюс.
const now = () => performance.now(), hyp = Math.hypot, SEG = [[5, 7], [7, 9], [6, 8], [8, 10], [11, 13], [13, 15], [12, 14], [14, 16]];
const seg = (x, y, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy || 1e-9, t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l)); return hyp(x - a[0] - dx * t, y - a[1] - dy * t); };
const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.min(a[2], b[2])];
/** мерки тела по точкам */
export function body(k) {
  const ms = mid(k[5], k[6]), mh = mid(k[11], k[12]), to = hyp(ms[0] - mh[0], ms[1] - mh[1]), sw = hyp(k[5][0] - k[6][0], k[5][1] - k[6][1]); let y0 = 9, y1 = -9, x0 = 9, x1 = -9; for (const q of k) if (q[2] > .15) { y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); } const u = Math.max(to, sw * 1.12, (y1 - y0) * .30, .02);
  let hx = 0, hy = 0, w = 0; for (let i = 0; i < 5; i++) { const c = Math.max(0, k[i][2] - .05); hx += k[i][0] * c; hy += k[i][1] * c; w += c; } const head = w > .15 ? [hx / w, hy / w - u * .07, w / 5] : [ms[0], ms[1] - u * .52, k[5][2] * .5]; return { ms, mh, u, sw, head, box: [x0, Math.min(y0, head[1] - u * .3), x1, y1 + u * .1] };
}
/** куда попала точка: {part, d} — d < 0 внутри. tol — поблажка */
export function test(k, B, x, y, tol) {
  const u = B.u, dh = B.head[2] > .06 ? hyp(x - B.head[0], (y - B.head[1]) * .88) - u * .27 : 9; let db = 9; if (Math.max(k[5][2], k[6][2]) > .18) { const low = Math.max(k[11][2], k[12][2]) > .16 ? B.mh : [B.ms[0] + (B.mh[0] - B.ms[0]) * .45, B.ms[1] + (B.mh[1] - B.ms[1]) * .45]; db = seg(x, y, [B.ms[0], B.ms[1] + u * .08], low) - Math.max(B.sw * .56, u * .27); }
  let dl = 9; for (const [a, b] of SEG) if (k[a][2] > .2 && k[b][2] > .2) dl = Math.min(dl, seg(x, y, k[a], k[b]) - u * (a > 10 ? .15 : .11)); if (dh <= u * .03) return { part: 'head', d: dh }; if (db <= tol) return { part: 'body', d: db }; if (dl <= tol) return { part: 'limb', d: dl }; if (dh <= tol) return { part: 'body', d: dh }; return { part: null, d: Math.min(dh, db, dl) };
}
const lerpK = (a, b, t) => a.map((p, i) => [p[0] + (b[i][0] - p[0]) * t, p[1] + (b[i][1] - p[1]) * t, Math.min(p[2], b[i][2])]);
/* ---------- кто это: по цвету одежды ---------- */
const sd = (a, b) => { const q = (p, r, l, c) => p && r ? Math.pow((p[0] - r[0]) / l, 2) * .55 + (Math.pow(p[1] - r[1], 2) + Math.pow(p[2] - r[2], 2)) / (c * c) + Math.pow((p[3] - r[3]) / 30, 2) * .3 : null; const t = q(a[0], b[0], 21, 10), g = q(a[1], b[1], 24, 12); return Math.sqrt(g === null ? t * 1.35 : t + g * .55); };
export class Who {
  constructor() { this.m = new Map(); this.solo = null; }
  clear() { this.m.clear(); } add(id, s) { const L = this.m.get(id) || []; L.push(s); if (L.length > 14) L.splice(1 + Math.floor(Math.random() * 6), 1); this.m.set(id, L); }
  dist(id, s) { const L = this.m.get(id); if (!L || !L.length) return 9; const d = L.map(q => sd(q, s)).sort((a, b) => a - b); return (d[0] + d[Math.min(1, d.length - 1)] + d[Math.min(2, d.length - 1)]) / 3; }
  /** похожи ли двое: меньше 1.1 — путать будем */
  alike(a, b) { const A = this.m.get(a), B = this.m.get(b); if (!A || !B) return 9; let s = 0, n = 0; for (const p of A) for (const q of B) { s += sd(p, q); n++; } return s / n; }
  get on() { return this.m.size > 0; }
  /** раздать имена дорожкам T */
  name(T) { if (!this.on) { for (const t of T) t.who = this.solo; return; } const P = []; for (const t of T) { if (!t.sig) { t.who = t.who === undefined ? null : t.who; continue; } for (const id of this.m.keys()) { const d = this.dist(id, t.sig); t.dd = t.dd || {}; t.dd[id] = t.dd[id] === undefined ? d : t.dd[id] + (d - t.dd[id]) * .35; P.push([t.dd[id], t, id]); } } P.sort((a, b) => a[0] - b[0]); const U = new Set(), I = new Set(), lim = this.m.size === 1 ? 2.4 : 2.7; for (const [d, t, id] of P) { if (U.has(t) || I.has(id)) continue; U.add(t); if (d < lim) { t.who = id; I.add(id); } else t.who = null; } for (const t of T) if (t.sig && !U.has(t)) t.who = null; }
}
export class Eye {
  constructor(cam) { this.cam = cam; this.W = 256; this.H = 128; this.H_ = []; this.T = []; this.nid = 1; this.pend = []; this.busy = false; this.last = 0; this.ms = 90; this.who = new Who(); this.segq = new Map(); this.sid = 1; this.ok = false; this.asp = 2; this.F = 1.7; this.fps = 0; this.scan = null; this.sigs = false; this.tilt = () => 0; this.turn = 0; this.lms = 80; this.lh = .55; this.raw = null; }
  init(on, asp = 2) {
    this.H = asp >= 1.7 ? this.W / 2 : Math.max(96, Math.round(this.W / asp / 32) * 32); return new Promise((y, n) => {
      const bad = m => { if (this.ok) return; if (!this.main) { this.main = 1; if (this.wk && this.wk.terminate) this.wk.terminate(); import('./det.js').then(D => { this.wk = D.local(m => this.wk.onmessage({ data: m })); wire(); }).catch(x => n(x)); return; } n(new Error(m)); }; const wire = () => { this.wk.onerror = e => { e.preventDefault && e.preventDefault(); bad(e.message || 'поток распознавания не запустился'); };
      this.wk.onmessage = e => { const m = e.data; if (m.t === 'load') on && on(m.b); else if (m.t === 'comp') on && on(0, m.k); else if (m.t === 'ready') { this.ok = true; this.ms = m.ms; this.be = m.be; y(m); } else if (m.t === 'sized') { this.W = m.W; this.H = m.H; this.ms = m.ms; this.busy = false; } else if (m.t === 'pose') this.got(m); else if (m.t === 'look') this.looked(m); else if (m.t === 'seg') { const c = this.segq.get(m.id); this.segq.delete(m.id); c && c(m.a, m.n); } else if (m.t === 'err') { if (!this.ok) bad(m.msg); else { this.busy = false; const c = this.segq.get(m.id); if (c) { this.segq.delete(m.id); c(null); } this.err = m.msg; } } };
      this.wk.postMessage({ t: 'init', base: new URL('../', import.meta.url).href, W: this.W, H: this.H }); };
      try { if (/[?&]main=1/.test(location.search)) throw new Error('проверка без потока'); this.wk = new Worker(new URL('./det.js' + (window.BUILD ? '?v=' + window.BUILD : ''), import.meta.url), { type: 'module' }); } catch (e) { return bad(String(e)); } wire();
    });
  }
  /** под экран: соотношение сторон и угол обзора (чтобы оценивать дальность) */
  fit(asp) { this.asp = asp; const v = this.cam.v, q = this.cam.on && v.videoWidth ? this.cam.view() : null; if (!q) return; const vh = this.cam.rot ? v.videoWidth : v.videoHeight, vw = this.cam.rot ? v.videoHeight : v.videoWidth, sh = this.cam.rot ? q.w : q.h, tan = Math.tan(33 * Math.PI / 180) * vh / Math.max(vw, vh); this.F = 1 / (2 * tan * sh * this.cam.z / vh); }
  /** быстрому телефону картинку покрупнее, чтобы видел дальше. Только пока ждём в комнате: перестройка занимает несколько секунд */
  grow() { if (!this.ok || this.busy || this.grown) return; this.grown = 1; const w = this.ms < 24 ? 384 : this.ms < 42 ? 320 : 256; if (w <= this.W) return; this.busy = true; this.wk.postMessage({ t: 'size', W: w, H: Math.round(w * this.H / this.W / 32) * 32 }); }
  /** Два взгляда по очереди. Первый видит всех в кадре по суставам. Если под прицелом он никого не узнал, второй приглядывается к этому месту и ищет человека целиком: со спины, сидя, за столом */
  tick(t) {
    if (!this.ok || this.busy || !this.cam.on || this.paused) return; const two = this.turn && !this.scan, ms = two ? this.lms : this.ms; if (t - this.last < Math.max(66, ms * 1.3)) return; this.last = t; this.busy = true; const at = now(), z = this.cam.z, a = this.tilt(at), sig = this.sigs || !!this.scan || this.who.on, fail = () => { this.busy = false; }; if (two) { const h = this.lh, W = 256; this.cam.level(W, W, h, a).then(im => { if (!im) return fail(); this.g = { h, a, z, at, two: 1 }; this.wk.postMessage({ t: 'look', im, at, sig }, [im]); }).catch(fail); return; }
    const lev = Math.abs(a) > .2; (lev ? this.cam.level(this.W, this.H, 1.12, a).then(im => im && { im, kx: 1.12 * this.W / this.H / this.asp, ky: 1.12 }) : this.cam.grab(this.W, this.H)).then(g => { if (!g) return fail(); this.g = { kx: g.kx, ky: g.ky, z, at, a: lev ? a : 0 }; this.wk.postMessage({ t: 'pose', im: g.im, at, id: 0, sig }, [g.im]); }).catch(fail);
  }
  /** есть ли под прицелом уверенная дорожка первой сети: тогда второй взгляд не нужен */
  sure() { const b = this.under(); return b && !b.q.lk && b.q.s > .3; }
  /** ответ второй сети: рамки в выровненном квадрате */
  looked(m) {
    this.busy = false; this.turn = 0; const t = now(), g = this.g; this.lms += (m.ms - this.lms) * .15; const L = []; let near = false; const c = Math.cos(-g.a), s = Math.sin(-g.a), back = q => { const x = (q[0] - .5) * g.h, y = (q[1] - .5) * g.h; return [x * c - y * s, x * s + y * c, q[2]]; }, into = q => { const x = q[0] * c + q[1] * s, y = -q[0] * s + q[1] * c; return [x / g.h + .5, y / g.h + .5]; };
    for (const p of m.L) { const [x, y, w, h] = p.b, W = this.raw && g.at - this.raw.at < 420 ? this.raw.L.filter(r => { const [u, v] = into(r.B.ms); return u > x && u < x + w && v > y - h * .05 && v < y + h * .75 && r.B.u < h * g.h * 1.1; }).sort((a, b) => b.s - a.s)[0] : null; // первая сеть там же кого-то подозревала — вдвоём они уверены
      if (p.s < (W ? .2 : g.h < .8 ? .35 : .3)) continue; const k = W && W.s > .14 ? W.k : p.k.map(back); L.push({ s: Math.max(.3, p.s), k, B: body(k), sig: p.sig, lk: 1 }); if (x < .56 && x + w > .44 && y < .56 && y + h > .44) near = true; }
    if (!near) this.lh = this.lh < .8 ? 1 : .55; this.join(L, g, t);
  }
  got(m) {
    this.busy = false; const t = now(), g = this.g, A = this.asp; this.ms += (m.ms - this.ms) * .1; if (this.lt) this.fps += (1000 / (t - this.lt) - this.fps) * .1; this.lt = t; const L = [], R = [], c = Math.cos(-g.a), s = Math.sin(-g.a); for (const p of m.L) { const k = p.k.map(q => { const x = (q[0] - .5) * g.kx * A, y = (q[1] - .5) * g.ky; return [x * c - y * s, x * s + y * c, q[2]]; }), B = body(k), e = { s: p.s, k, B, sig: p.sig }; if (B.u < .022) continue; R.push(e); if (p.s < .11 || (p.s < .15 && p.c < .22)) continue; L.push(e); } this.raw = { at: g.at, L: R }; this.join(L, g, t); this.turn = this.sure() ? 0 : 1; if (this.pend.length) this.last = 0;
  }
  /** связать найденных с прошлыми кадрами и ответить на выстрелы, которые ждали */
  join(L, g, t) {
    // слить дубли и связать с прошлыми кадрами
    L.sort((a, b) => b.s - a.s); const K = []; for (const p of L) if (!K.some(q => hyp(p.B.ms[0] - q.B.ms[0], p.B.ms[1] - q.B.ms[1]) < Math.max(p.B.u, q.B.u) * .45)) K.push(p); const F = new Set(this.T); for (const p of K) { let b = null, bd = p.lk ? 1.8 : 1.5; for (const q of F) { const dt = (g.at - q.at) / 1000, d = hyp(p.B.ms[0] - q.B.ms[0] - q.vx * dt, p.B.ms[1] - q.B.ms[1] - q.vy * dt) / Math.max(p.B.u, q.B.u); if (d < bd) { bd = d; b = q; } } if (!b && p.s < .17) continue; if (b) { F.delete(b); const dt = Math.max(.02, (g.at - b.at) / 1000), vx = (p.B.ms[0] - b.B.ms[0]) / dt, vy = (p.B.ms[1] - b.B.ms[1]) / dt; b.vx += (vx - b.vx) * .6; b.vy += (vy - b.vy) * .6; b.k = p.k; b.B = p.B; b.s = p.s; b.at = g.at; b.n++; b.z = g.z; b.lk = p.lk; if (p.lk) { b.vx *= .5; b.vy *= .5; } if (p.sig) b.sig = p.sig; p.id = b.id; p.t = b; } else { const q = { id: this.nid++, k: p.k, B: p.B, s: p.s, at: g.at, vx: 0, vy: 0, n: 1, z: g.z, sig: p.sig, lk: p.lk }; this.T.push(q); p.id = q.id; p.t = q; } }
    this.T = this.T.filter(q => g.at - q.at < 650); const live = K.filter(p => p.t).map(p => p.t); this.who.name(live); const P = K.filter(p => p.t).map(p => ({ id: p.id, k: p.k, B: p.B, s: p.s, who: p.t.who, t: p.t }));
    // кого этот взгляд не заметил, но другой только что видел, тоже считаем на месте
    for (const q of this.T) if (!P.some(p => p.id === q.id) && g.at > q.at && g.at - q.at < (q.lk ? 480 : g.two ? 320 : 0)) P.push({ id: q.id, k: q.k, B: q.B, s: q.s, who: q.who, t: q }); this.H_.push({ at: g.at, P, two: !!g.two }); if (this.H_.length > 14) this.H_.shift();
    if (this.scan) { const c = live.filter(q => q.sig && q.s > .22).sort((a, b) => Math.abs(a.B.ms[0]) - Math.abs(b.B.ms[0]))[0]; if (c && Math.abs(c.B.ms[0]) < c.B.u * 1.6 + .1) { this.scan.n++; this.scan.L.push(c.sig); this.scan.tr = c; } else this.scan.n = Math.max(0, this.scan.n - 1); }
    this.flush(t); this.ongot && this.ongot(live);
  }
  /** где дорожка сейчас (с учётом скорости) */
  at(q, t) { const dt = Math.min(.16, Math.max(0, (t - q.at) / 1000)), z = this.cam.z / (q.z || 1); return { dx: q.vx * dt, dy: q.vy * dt, z }; }
  far(B, z) { return .50 * this.F * z / B.u; }
  /** есть ли кто под прицелом прямо сейчас */
  under(x = 0, y = 0) { const t = now(); let b = null; for (const q of this.T) { if (t - q.at > (q.lk ? 520 : 400) || q.s < .17) continue; const o = this.at(q, t), r = test(q.k, q.B, x / o.z - o.dx, y / o.z - o.dy, q.B.u * .06); if (r.part && (!b || r.d < b.r.d)) b = { q, r }; } return b; }
  /** выстрел: P — точки (разброс), done(массив попаданий по дорожкам). Решает кадр, который был на экране в момент выстрела */
  shot(t, P, done) { const s = { t, P, done }; const A = this.H_[this.H_.length - 1]; if (A && t - A.at < 150) { const R = this.calc(P, A.P.map(p => { const o = this.at(p.t, t); return { ...p, off: [o.dx, o.dy] }; }), -.10); if (R.length && R.some(r => r.sure)) { done(this.calc(P, A.P.map(p => { const o = this.at(p.t, t); return { ...p, off: [o.dx, o.dy] }; }), 0)); return; } } this.pend.push(s); this.last = 0; }
  calc(P, L, strict) { const M = new Map(); for (const [x, y] of P) { let b = null; for (const p of L) { if (p.s < .16) continue; const X = x - (p.off ? p.off[0] : 0), Y = y - (p.off ? p.off[1] : 0), tol = p.B.u * (.10 + strict) + (strict < 0 ? 0 : .006), r = test(p.k, p.B, X, Y, tol); if (r.part && (!b || r.d < b.r.d)) b = { p, r }; } if (b) { const e = M.get(b.p.id) || { id: b.p.id, who: b.p.who, B: b.p.B, k: b.p.k, tr: b.p.t, n: 0, head: 0, body: 0, limb: 0, sure: false }; e.n++; e[b.r.part]++; if (b.r.d < -b.p.B.u * .08) e.sure = true; e.x = x; e.y = y; M.set(b.p.id, e); } } return [...M.values()]; }
  flush(t) { for (let i = 0; i < this.pend.length; i++) { const s = this.pend[i]; let A = null, B = null; if (s.w) { const h = this.H_[this.H_.length - 1]; if (h.two || t - s.t > 800) { this.pend.splice(i--, 1); s.done(this.calc(s.P, h.two && h.at - s.t < 700 ? h.P : [], 0)); } continue; } for (const h of this.H_) { if (h.at <= s.t) A = h; else if (!B) B = h; } if (B && B.at - s.t > 420) B = null; if (!B && t - s.t < 420) continue; let L; if (A && B && s.t - A.at < 400) { const a = (s.t - A.at) / (B.at - A.at); L = B.P.map(b => { const q = A.P.find(p => p.id === b.id); if (!q) return a > .4 ? b : null; const k = lerpK(q.k, b.k, a); return { ...b, k, B: body(k), s: Math.max(q.s, b.s) }; }).filter(Boolean); for (const q of A.P) if (a < .5 && !B.P.some(b => b.id === q.id)) L.push(q); } else if (B) L = B.P; else if (A && s.t - A.at < 260) L = A.P; else L = []; const R = this.calc(s.P, L, 0); if (!R.length && this.lms && !(B && B.two) && t - s.t < 600) { s.w = 1; continue; } /* первый взгляд никого не нашёл — пусть посмотрит второй */ this.pend.splice(i--, 1); s.done(R); } }
  /** силуэт: cb(mask, n, box) — box в высотах экрана от центра */
  mask(B, cb) { const b = B.box, w = b[2] - b[0], h = b[3] - b[1], s = Math.min(2.2, Math.max(w, h) * 1.22 + B.u * .3), x = (b[0] + b[2]) / 2, y = (b[1] + b[3]) / 2; this.cam.crop(x / this.asp + .5, y + .5, s, this.asp).then(im => { const id = this.sid++; this.segq.set(id, (a, n) => cb(a, n, { x, y, s })); this.wk.postMessage({ t: 'seg', id, im }, [im]); setTimeout(() => this.segq.delete(id), 6000); }).catch(() => cb(null)); }
}
