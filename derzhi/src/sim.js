// Физика и правила. Гора — «башня» радиуса R: x идёт по кругу (в метрах), y — высота. Рисует её view.js.
// Здесь нет ничего про экран, поэтому тот же код гоняет тесты в node.
export const K = {
  R: 13, C: Math.PI * 26, dt: 1 / 120, g: 23, run: 4.6, jump: 8.15, hw: .27, H: 1.25, waist: .62,
  L: 5, Lmin: .95, haul: 1.9, grip: 9, launch: 12.6, hay: 11.6, reach: .85,
};
const { abs, sign, sqrt, min, max, hypot, PI, sin } = Math;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const wrap = d => { d %= K.C; return d > K.C / 2 ? d - K.C : d < -K.C / 2 ? d + K.C : d; };
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ease = u => u * u * (3 - 2 * u);
const NOIN = { x: 0, jump: false, hold: false, haul: false };

export function hero(i, x, y) {
  return { i, x, y, vx: 0, vy: 0, dir: 1, g: null, on: false, hold: 0, grip: -1, st: 1, gl: -1, glt: 0, coy: 0, buf: 0, pj: false, ph: false, cut: false, stun: 0, how: '', inv: 0, air: 0, dragged: 0, hang: false, haul: false, apples: 0, saves: 0, falls: 0, hopT: 0, grab: 0, far: 0 };
}
// level: { plats, grips, apples, flags, rams, ices, winds, eagles, top, zones }
export function newWorld(level, o = {}) {
  const w = {
    T: 0, time: 0, run: false, lv: level, mode: o.mode || 'flags', solo: !!o.solo, own: [true, true], host: true, flag: 0, done: false, doneT: 0, ev: [], eid: 0,
    plats: level.plats.map(p => ({ ...p, cx: p.x, cy: p.y, dx: 0, dy: 0, e: 0, tilt: p.k === 'saw' ? (p.t0 || -1) : 0, tt: p.k === 'saw' ? (p.t0 || -1) : 0, crack: 0, gone: 0, press: 0 })),
    rams: level.rams.map((r, i) => ({ ...r, i, x: (r.x0 + r.x1) / 2, vx: 0, s: 'walk', t: 0, d: 1 })), ices: level.ices.map(c => ({ ...c, s: 0, t: 0, y: c.y0 })),
    apples: level.apples.map(a => ({ ...a, by: -1 })), eagle: { s: 'off', t: 0, tg: 0, x: 0, y: 0, z: 0, id: -1, cool: 4 }, gust: 0, wind: 0,
    rope: { L: K.L, taut: false, d: 1, pull: 0, was: false }, ep: 0, act: 0, tot: { falls: 0, saves: 0 }, best: 0,
  };
  const f = level.flags[0]; w.h = [hero(0, f.x - .7, f.y), hero(1, f.x + .7, f.y)]; w.h[1].dir = -1; for (const p of w.h) p.g = w.plats[f.p];
  w.plats.forEach((p, i) => { p.i = i; }); place(w, 0); for (const p of w.plats) p.dx = p.dy = 0;
  return w;
}
export const emit = (w, k, o) => { w.ev.push({ k, ...o }); };

/* ---------- площадки ---------- */
export function topAt(p, dx) { return p.tilt ? p.cy + p.tilt * .5 * clamp(dx / (p.w / 2), -1, 1) : p.cy; }
function place(w, dt) {
  for (const p of w.plats) {
    if (!p.mv && !p.cond && p.k !== 'saw' && !p.crack && !p.gone && p.k !== 'plate') { p.dx = p.dy = 0; continue; }
    let x = p.x, y = p.y;
    if (p.mv) { const m = p.mv, a = sin((w.T / m.per + (m.ph || 0)) * 2 * PI); const s = m.hard ? clamp(a * 1.6, -1, 1) : a; x += (m.ax || 0) * s; y += (m.ay || 0) * s; }
    if (p.cond) { const on = p.cond.some(id => w.plats[id].press > 0); p.e = clamp(p.e + (on ? dt / (p.up || 1.1) : -dt / (p.dn || 2.2)), 0, 1); const s = ease(p.e); x += (p.ex || 0) * s; y += (p.ey || 0) * s; }
    if (p.k === 'saw') p.tilt += clamp(p.tt - p.tilt, -dt * 9, dt * 9);
    if (p.k === 'plate') { if (p.press > 0) p.press -= dt; p.e = clamp(p.e + (p.press > 0 ? dt * 8 : -dt * 5), 0, 1); }
    if (p.crack > 0) { p.crack -= dt; if (p.crack <= 0) { p.crack = 0; p.gone = p.back || 3.6; emit(w, 'break', { x: p.cx, y: p.cy, p: p.i }); } }
    else if (p.gone > 0) { p.gone -= dt; if (p.gone <= 0) { p.gone = 0; emit(w, 'mend', { x: p.cx, y: p.cy, p: p.i }); } }
    p.dx = x - p.cx; p.dy = y - p.cy; p.cx = x; p.cy = y;
  }
}
const live = p => !p.gone && !(p.cond && p.hid && p.e < .5);
const near = (w, y) => { const L = []; for (const p of w.plats) if (p.cy > y - 9 && p.cy - (p.solid ? p.h : 0) < y + 5) L.push(p); return L; };

/* ---------- человек ---------- */
export const grounded = p => !!p.g || p.on;
export const anchored = p => p.hold > 0;
const helpless = p => p.stun > 0 || p.grab > 0;
function leave(p) { p.g = null; p.on = false; }
function drop(p, t) { if (p.hold === 2) { p.gl = p.grip; p.glt = t || .3; } p.hold = 0; p.grip = -1; }
export function knock(w, p, vx, vy, how, t) { if (p.inv > 0) return false; leave(p); drop(p, .8); p.vx = vx; p.vy = vy; p.stun = t || .65; p.inv = 1.5; p.how = how; emit(w, 'knock', { i: p.i, how, x: p.x, y: p.y }); return true; }

function control(w, p, q, inp, dt, L) {
  const jd = inp.jump && !p.pj; p.pj = inp.jump; if (jd) p.buf = .13; else p.buf = max(0, p.buf - dt);
  if (p.glt > 0) { p.glt -= dt; if (p.glt <= 0) p.gl = -1; }
  p.stun = max(0, p.stun - dt); p.inv = max(0, p.inv - dt); p.hopT = max(0, p.hopT - dt); p.haul = false;
  if (grounded(p)) { p.coy = .1; p.air = 0; p.st = min(1, p.st + dt * .7); p.hang = false; } else { p.coy = max(0, p.coy - dt); p.air += dt; }
  if (p.grab > 0) return; const x = helpless(p) ? 0 : clamp(inp.x || 0, -1, 1), rope = w.rope; if (abs(x) > .15) p.dir = sign(x);
  // держусь
  if (p.hold === 1 && !p.g) p.hold = 0; const want = inp.hold && !helpless(p);
  if (p.hold && !want) { drop(p); emit(w, 'let', { i: p.i }); }
  if (want && !p.hold) {
    if (p.g) { p.hold = 1; p.vx = 0; const save = rope.taut && !grounded(q) && q.vy < -2.5; emit(w, 'hold', { i: p.i, save }); }
    else if (!p.on) { let b = null, bd = K.reach; for (let k = 0; k < w.lv.grips.length; k++) { const g = w.lv.grips[k]; if (abs(g.y - p.y - 1) > 1.4 || k === p.gl || (q.hold === 2 && q.grip === k)) continue; const d = hypot(wrap(g.x - p.x), g.y - (p.y + 1.12)); if (d < bd) { bd = d; b = k; } } if (b !== null && p.st > .05) { p.hold = 2; p.grip = b; p.vx = p.vy = 0; emit(w, 'grip', { i: p.i, x: w.lv.grips[b].x, y: w.lv.grips[b].y }); } }
  }
  if (p.hold === 2) {
    const g = w.lv.grips[p.grip]; const k = min(1, dt * 22); p.x += wrap(g.x - p.x) * k; p.y += (g.y - 1.22 - p.y) * k; p.vx = p.vy = 0;
    p.st -= dt / (w.solo ? K.grip * 2.2 : K.grip) * (rope.taut && !grounded(q) && !q.hold ? 1.35 : .8);
    const canHaul = !grounded(q) && !q.hold && rope.taut; if (p.st <= 0) { p.st = 0; drop(p, .9); emit(w, 'slip', { i: p.i }); return; }
    if (p.buf > 0 && !(canHaul && !inp.pure)) { p.buf = 0; drop(p, .35); p.vy = K.jump; p.vx = x * K.run; p.cut = false; emit(w, 'jump', { i: p.i, x: p.x, y: p.y }); return; }
    if (inp.haul || (inp.jump && canHaul)) p.haul = true; return;
  }
  if (p.hold === 1) { p.vx = 0; p.vy = 0; p.buf = 0; if (inp.haul || inp.jump) p.haul = true; return; }
  // ходьба
  const ice = p.g && p.g.ice, hangs = rope.taut && !grounded(p) && anchored(q) && (q.y > p.y - .3); p.hang = hangs;
  const pulled = rope.taut && grounded(p) && !grounded(q) && !anchored(q) && q.y < p.y - .5;
  if (helpless(p)) { if (grounded(p)) p.vx *= 1 - min(1, dt * 7); }
  else if (pulled) { // брат сорвался: тащит к краю
    let d = sign(wrap(q.x - p.x)) || 1; if (p.g && abs(wrap(q.x - p.x)) < .5) d = sign(wrap(p.x - p.g.cx)) || 1; p.dragged = d; p.vx += (d * 11 + x * 5) * dt; p.vx = clamp(p.vx, -3.4, 3.4);
  } else if (grounded(p)) { p.dragged = 0; const a = ice ? (x ? 9 : 2.6) : 48; const tv = x * K.run; p.vx += clamp(tv - p.vx, -a * dt, a * dt); }
  else if (hangs) { p.vx += x * 9 * dt; const f = 1 - .12 * dt; p.vx *= f; p.vy *= f; }
  else { p.dragged = 0; if (x) { const tv = x * K.run; if (!(sign(p.vx) === sign(x) && abs(p.vx) > K.run)) p.vx += clamp(tv - p.vx, -22 * dt, 22 * dt); } else p.vx -= clamp(p.vx, -4 * dt, 4 * dt); }
  if (!grounded(p)) p.dragged = 0;
  // прыжок
  if (p.buf > 0 && !helpless(p)) {
    if (p.coy > 0) { const load = q.on; p.vy = K.jump * (load ? .82 : 1) + max(0, p.g ? p.g.dy / dt * .5 : 0); if (p.g) p.vx += clamp(p.g.dx / max(dt, 1e-6), -3, 3) * .8; leave(p); p.coy = p.buf = 0; p.cut = true; emit(w, 'jump', { i: p.i, x: p.x, y: p.y }); }
    else if (hangs && p.hopT <= 0) { p.hopT = 1.1; p.buf = 0; p.vy = max(p.vy, 0) + 5.4; p.vx *= 1.16; emit(w, 'hop', { i: p.i, x: p.x, y: p.y }); }
  }
  if (p.cut && !inp.jump && p.vy > 2.6 && !grounded(p)) { p.vy = 2.6 + (p.vy - 2.6) * .45; p.cut = false; } if (p.vy <= 0) p.cut = false;
}
function move(w, p, q, dt, L) {
  if (p.hold === 2 || p.grab > 0) return; const wd = w.wind; if (wd && p.hold !== 1 && inWind(w, p)) p.vx += wd * (grounded(p) ? (p.g && p.g.ice ? 16 : 52) : 13) * dt * 1;
  if (p.g) { p.x += p.g.dx; p.y = topAt(p.g, wrap(p.x - p.g.cx)); }
  else if (p.on) { p.x = q.x + wrap(p.x - q.x) + (q.x - q.px); p.y = q.y + K.H; }
  const oy = p.y; if (!grounded(p)) p.vy = max(-19, p.vy - K.g * (abs(p.vy) < 1.3 && p.pj && !p.hang ? .62 : 1) * dt);
  let nx = p.x + p.vx * dt, ny = p.y + (grounded(p) ? 0 : p.vy * dt);
  // стены
  for (const s of L) if (s.solid && live(s)) { const top = s.cy, bot = s.cy - s.h; if (p.y < top - .02 && ny + K.H > bot) { const d = wrap(nx - s.cx), lim = s.w / 2 + K.hw; if (abs(d) < lim) { const od = wrap(p.x - s.dx - s.cx); if (abs(od) >= lim - .06) { if (p.y > top - .36 && (abs(p.vx) > .1 || w.rope.taut) && p.vy < 3) { ny = top; p.vy = 0; land(w, p, s); } else { nx = s.cx + sign(d) * lim + (p.x - s.cx - wrap(p.x - s.cx)); if (sign(p.vx) === -sign(d)) p.vx = 0; } } else if (p.y + K.H <= bot + .25 && p.vy > 0) { ny = bot - K.H; p.vy = 0; } else if (!grounded(p)) nx = s.cx + sign(d || 1) * lim + (p.x - s.cx - wrap(p.x - s.cx)); } } }
  p.x = nx;
  if (p.g) { const s = p.g; if (!live(s) || abs(wrap(p.x - s.cx)) > s.w / 2 + .17) { leave(p); p.hold = p.hold === 1 ? 0 : p.hold; if (s.dy < 0) p.vy = 0; } else { p.y = topAt(s, wrap(p.x - s.cx)); touch(w, p, s); return; } }
  if (p.on) { if (abs(wrap(p.x - q.x)) > .46 || q.stun > 0) leave(p); else { p.y = q.y + K.H; p.vy = 0; return; } }
  p.y = ny; if (p.vy > (p.g ? 9 : 1.2) || p.stun > .35) return;
  let best = null, bt = -1e9; for (const s of L) { if (!live(s)) continue; const d = wrap(p.x - s.cx); if (abs(d) > s.w / 2 + .15) continue; const t = topAt(s, d); if (oy >= t - s.dy - .3 && ny <= t + .001 && t > bt) { if (oy < t - s.dy - .02 && p.vy > .6) continue; best = s; bt = t; } }
  if (best) { const v = p.vy; p.y = bt; land(w, p, best, v); return; }
  if (!q.on && (grounded(q) || q.hold) && p.vy <= 0) { const hd = q.y + K.H; if (abs(wrap(p.x - q.x)) < .44 && oy >= hd - .28 && ny <= hd) { p.y = hd; p.vy = 0; p.vx *= .3; p.on = true; p.g = null; emit(w, 'head', { i: p.i, x: p.x, y: p.y }); } }
}
function land(w, p, s, v = p.vy) {
  if (s.k === 'hay') { p.vy = K.hay; p.cut = false; s.sq = 1; emit(w, 'hay', { i: p.i, x: p.x, y: p.y, p: s.i }); return; }
  p.vy = 0; p.g = s; p.on = false; p.how = ''; emit(w, 'land', { i: p.i, v: -v, x: p.x, y: p.y, m: s.m });
  if (s.k === 'saw' && v < -4.6) { const d = wrap(p.x - s.cx); if (d * s.tilt > 0 && abs(d) > s.w * .14) slam(w, s, -sign(d), p.i); }
}
export function slam(w, s, tt, by) { s.tt = tt; for (const o of w.h) if (o.i !== by && o.g === s && wrap(o.x - s.cx) * tt > s.w * .1) { drop(o); leave(o); o.vy = K.launch; o.cut = false; o.coy = 0; emit(w, 'launch', { i: o.i, x: o.x, y: o.y }); } emit(w, 'slam', { x: s.cx, y: s.cy, p: s.i, tt, by }); }
export function touch(w, p, s) {
  if (s.k === 'crack' && !s.crack && !s.gone) { s.crack = s.life || .75; emit(w, 'crack', { x: s.cx, y: s.cy, p: s.i }); }
  if (s.k === 'plate') { if (s.press <= 0) emit(w, 'plate', { x: s.cx, y: s.cy, p: s.i }); s.press = .12; }
  if (s.k === 'saw') { const d = wrap(p.x - s.cx), o = w.h[1 - p.i], od = o.g === s ? wrap(o.x - s.cx) : 0; if (d * s.tilt > 0 && abs(d) > s.w * .2 && !(od * d < 0)) { p.sawT = (p.sawT || 0) + K.dt; if (p.sawT > .7) { s.tt = -sign(d); p.sawT = 0; } } else p.sawT = 0; }
}

/* ---------- верёвка ---------- */
function ropeStep(w, dt) {
  const r = w.rope, [a, b] = w.h; const dist = () => hypot(wrap(b.x - a.x), b.y - a.y); let d = dist();
  for (const [p, q] of [[a, b], [b, a]]) if (p.haul && p.hold && !(q.hold)) { if (d < r.L - .06) r.L = max(d, r.L - 7 * dt); r.L = max(K.Lmin, r.L - K.haul * dt); r.hauled = .3; q.hauled = .25; }
  r.hauled = max(0, (r.hauled || 0) - dt); for (const p of w.h) p.hauled = max(0, (p.hauled || 0) - dt);
  const hanging = (anchored(a) && !grounded(b)) || (anchored(b) && !grounded(a)); if (!hanging && r.hauled <= 0) r.L = min(K.L, r.L + 4 * dt);
  r.taut = d > r.L - .03; r.d = d; r.pull = 0; if (d <= r.L) { r.was = r.taut && r.was; return; }
  const nx = wrap(b.x - a.x) / d, ny = (b.y - a.y) / d;
  const wt = (p, up) => p.hold || p.grab > 0 ? 0 : grounded(p) ? (up > .25 && anchored(w.h[1 - p.i]) ? 1 : .2) : 1; const wa = wt(a, ny), wb = wt(b, -ny), S = wa + wb;
  const vn = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny; r.pull = max(0, vn);
  if (vn > 3.2 && !r.was) { r.was = true; emit(w, 'taut', { v: vn, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }); for (const [p, q] of [[a, b], [b, a]]) if (p.hold && !grounded(q) && q.y < p.y && q.vy < -4) emit(w, 'save', { by: p.i, i: q.i }); }
  if (S <= 0) return; const ex = min(d - r.L, .25);
  const fix = (p, k, sx) => { if (!w.own[p.i] || !k) return; const gr = grounded(p); const mx = sx * nx * ex * k / S, my = sx * ny * ex * k / S; if (gr && !(my > 0 && k === 1)) { const lim = .035; p.x += clamp(mx, -lim, lim); if (vn > 0) p.vx += clamp(sx * nx * vn * k / S, -2.5, 2.5); } else { if (gr) leave(p); if (p.hang || !gr) { p.x += mx; p.y += my; } else { p.x += mx; p.y += my; } if (vn > 0) { p.vx += sx * nx * vn * k / S; p.vy += sx * ny * vn * k / S; } } };
  const free = (p, q) => grounded(p) && !p.hold && !grounded(q); if (free(a, b) && !b.hold) { fix(a, .2, 1); fix(b, 1, -1); } else if (free(b, a) && !a.hold) { fix(b, .2, -1); fix(a, 1, 1); } else { fix(a, wa, 1); fix(b, wb, -1); }
}
// после верёвки человек мог оказаться в стене — вытолкнуть
function unstick(w, p, L) { if (p.hold === 2 || p.grab > 0) return; for (const s of L) if (s.solid && live(s)) { const d = wrap(p.x - s.cx), lim = s.w / 2 + K.hw; if (abs(d) < lim - .001 && p.y < s.cy - .02 && p.y + K.H > s.cy - s.h + .02) { const up = s.cy - p.y, side = lim - abs(d); if (up < .36) { p.y = s.cy; if (!grounded(p)) land(w, p, s); } else if (side < .8) { p.x += sign(d || 1) * side; if (sign(p.vx) !== sign(d)) p.vx = 0; } } } }

/* ---------- опасности ---------- */
export const inWind = (w, p) => { for (const z of w.lv.winds) if (p.y > z.y0 && p.y < z.y1 && abs(wrap(p.x - z.x)) < z.w / 2) return z; return null; };
export function gustAt(T) { const P = 7.2, u = T % P, dir = Math.floor(T / P) % 2 ? -1 : 1; return { dir, warn: u > 3.6 && u < 4.8 ? (u - 3.6) / 1.2 : 0, f: u >= 4.8 ? ease(clamp((u - 4.8) / .25, 0, 1)) * ease(clamp((P - u) / .3, 0, 1)) : 0 }; }
function rams(w, dt) {
  for (const r of w.rams) {
    if (r.y < w.lo - 6 || r.y > w.hi + 6) continue; r.t += dt; const see = w.h.find(p => abs(p.y - r.y) < .7 && wrap(p.x - r.x0) > -.6 && wrap(p.x - r.x1) < .6 && !p.stun);
    if (r.s === 'walk') { r.vx = r.d * 1.1; if (see && r.t > .8) { r.s = 'aim'; r.t = 0; r.d = sign(wrap(see.x - r.x)) || 1; r.vx = 0; emit(w, 'ramaim', { x: r.x, y: r.y }); } }
    else if (r.s === 'aim') { r.vx = 0; if (see && r.t < .45) r.d = sign(wrap(see.x - r.x)) || r.d; if (r.t > .8) { r.s = 'rush'; r.t = 0; emit(w, 'ramgo', { x: r.x, y: r.y }); } }
    else if (r.s === 'rush') { r.vx = r.d * min(7.4, 3 + r.t * 14); if (r.t > 1.5) { r.s = 'walk'; r.t = 0; } }
    else if (r.s === 'dizzy') { r.vx *= 1 - min(1, dt * 6); if (r.t > 2.6) { r.s = 'walk'; r.t = 0; } }
    r.x += r.vx * dt; const a = wrap(r.x - r.x0), b = wrap(r.x1 - r.x); if (a < .5) { r.x += .5 - a; if (r.s === 'rush') { r.s = 'walk'; r.t = -.6; } r.d = 1; } if (b < .5) { r.x -= .5 - b; if (r.s === 'rush') { r.s = 'walk'; r.t = -.6; } r.d = -1; }
    for (const p of w.h) if (w.own[p.i] && abs(wrap(p.x - r.x)) < .72 && p.y < r.y + .95 && p.y > r.y - .5 && !p.grab) {
      if (p.vy < -1 && p.y > r.y + .45) { p.vy = 8.4; p.cut = false; emit(w, 'boing', { i: p.i, x: p.x, y: p.y, r: r.i }); if (r.s !== 'dizzy') { r.s = 'dizzy'; r.t = 0; } }
      else if (r.s === 'rush') { if (p.hold === 1) { r.s = 'dizzy'; r.t = 0; r.vx = -r.d * 3; emit(w, 'block', { i: p.i, x: r.x, y: r.y, r: r.i }); } else if (knock(w, p, r.d * 6.6, 5.6, 'ram')) { r.s = 'walk'; r.t = -1; } }
    }
  }
}
function ices(w, dt) {
  for (const c of w.ices) {
    if (c.y0 < w.lo - 8 || c.y0 > w.hi + 9) continue; c.t += dt;
    if (c.s === 0) { for (const p of w.h) if (p.y < c.y0 && p.y > c.y1 - 1 && abs(wrap(p.x - c.x)) < .85) { c.s = 1; c.t = 0; emit(w, 'icewarn', { x: c.x, y: c.y0 }); break; } }
    else if (c.s === 1) { if (c.t > .62) { c.s = 2; c.t = 0; c.v = 1; } }
    else if (c.s === 2) { c.v += 26 * dt; c.y -= c.v * dt; for (const p of w.h) if (w.own[p.i] && abs(wrap(p.x - c.x)) < .45 && c.y - .7 < p.y + K.H && c.y > p.y) { const d = sign(wrap(p.x - c.x)) || (w.T * 10 % 2 < 1 ? 1 : -1); if (knock(w, p, d * 3.6, 3.4, 'ice')) { c.s = 3; c.t = 0; emit(w, 'icehit', { x: c.x, y: c.y }); } } if (c.s === 2 && c.y - .8 <= c.y1) { c.s = 3; c.t = 0; emit(w, 'icehit', { x: c.x, y: c.y1 }); } }
    else if (c.t > 4) { c.s = 0; c.y = c.y0; c.t = 0; }
  }
}
function eagle(w, dt) { // беркут: тень, крик, хватает того, кто не держится
  const e = w.eagle; e.t += dt; const z = w.lv.eagles.find(q => w.h[0].y > q.y0 && w.h[0].y < q.y1);
  if (e.s === 'off') { if (!z) return; e.cool -= dt; if (e.cool <= 0 && w.host ) { const c = w.h.filter(p => !p.hold && !p.stun); if (!c.length) return; const p = w.solo ? w.h[w.act || 0] : c[(w.T * 7 | 0) % c.length]; e.s = 'aim'; e.t = 0; e.tg = p.i; e.d = w.T * 3 % 2 < 1 ? 1 : -1; emit(w, 'eagle', { x: p.x, y: p.y, tg: p.i, d: e.d }); } return; }
  const p = w.h[e.tg], q = w.h[1 - e.tg];
  if (e.s === 'aim') { const u = clamp(e.t / 1.5, 0, 1), a = 1 - u; e.x = p.x - e.d * a * 9; e.y = p.y + 1.3 + a * a * 7; e.z = a * 5; if (u >= 1) { if (p.hold || p.stun > 0) { e.s = 'miss'; e.t = 0; emit(w, 'eaglemiss', { x: e.x, y: e.y }); } else if (w.own[p.i]) { e.s = 'lift'; e.t = 0; leave(p); drop(p); p.grab = 9; p.vx = p.vy = 0; emit(w, 'eaglegrab', { i: p.i, x: p.x, y: p.y }); } else if (e.t > 2.1) { e.s = 'miss'; e.t = 0; } } }
  else if (e.s === 'lift') {
    const sp = min(3.4, 1.2 + e.t * 2), held = q.hold > 0; let nx = p.x + e.d * sp * .8 * dt, ny = p.y + sp * dt; const D = hypot(wrap(nx - q.x), ny - q.y);
    if (w.own[p.i]) { if (D > K.L && held) { const k = K.L / D; nx = q.x + wrap(nx - q.x) * k + sin(w.T * 40) * .02; ny = q.y + (ny - q.y) * k; e.pull = (e.pull || 0) + dt; } else if (D > K.L) { e.slip = (e.slip || 0) + dt; } p.x = nx; p.y = ny; p.vx = p.vy = 0; }
    if (w.own[q.i] && D > K.L && !held) { leave(q); const k = (D - K.L) / D; q.x += wrap(p.x - q.x) * k; q.y += (p.y - q.y) * k; q.vy = max(q.vy, 0); }
    e.x = p.x; e.y = p.y + 1.35; e.z = 0;
    if (w.own[p.i] && ((e.pull || 0) > 1.3 || (e.slip || 0) > 1.7 || e.t > 5)) { const won = (e.pull || 0) > 1.3; p.grab = 0; p.vx = e.d * 1.5; p.vy = 1; p.air = 0; e.s = 'away'; e.t = 0; e.pull = e.slip = 0; emit(w, 'eagledrop', { i: p.i, won, by: q.i, x: p.x, y: p.y }); } else if (!w.own[p.i] && e.t > 6.5) { e.s = 'away'; e.t = 0; }
  } else { e.x += e.d * 7 * dt; e.y += 5 * dt; e.z += 3 * dt; if (e.t > 1.6) { e.s = 'off'; e.t = 0; e.cool = 7 + (w.T * 3 % 4); } }
}

/* ---------- флажки, яблоки, вершина ---------- */
export function respawn(w, who) {
  const f = w.lv.flags[w.mode === 'flags' ? w.flag : 0]; w.ep++; w.h.forEach((p, i) => { p.x = f.x + (i ? .7 : -.7); p.y = f.y; p.vx = p.vy = 0; drop(p); p.on = false; p.g = w.plats[f.p]; p.stun = p.grab = 0; p.inv = 1.2; p.air = 0; p.st = 1; p.dir = i ? -1 : 1; p.buf = 0; });
  const e = w.eagle; e.s = 'off'; e.cool = 6; e.pull = e.slip = 0; w.rope.L = K.L; w.rope.was = false; w.tot.falls++; if (who >= 0) w.h[who].falls++; emit(w, 'respawn', { who, x: f.x, y: f.y });
}
function rules(w, dt) {
  for (const p of w.h) {
    if (!w.own[p.i]) continue; const cy = p.y + .6;
    for (let k = 0; k < w.apples.length; k++) { const a = w.apples[k]; if (a.by < 0 && abs(a.y - cy) < .85 && abs(wrap(a.x - p.x)) < .62) { a.by = p.i; p.apples++; emit(w, 'apple', { i: p.i, a: k, x: a.x, y: a.y }); } }
  }
  if (w.host) for (let k = w.lv.flags.length - 1; k > w.flag; k--) { const f = w.lv.flags[k]; if (w.h.some(p => p.g && p.g.i === f.p)) { w.flag = k; emit(w, 'flag', { f: k, x: f.x, y: f.y }); break; } }
  const f = w.lv.flags[w.flag], [a, b] = w.h; for (const p of w.h) p.far = max(p.far, p.y); w.best = max(w.best, min(a.y, b.y));
  if (w.host && !w.done) {
    if (w.mode === 'flags'  && min(a.y, b.y) < f.y - 7.4 && w.eagle.s !== 'lift') { const who = a.air >= b.air ? 0 : 1; respawn(w, who); }
    if (w.mode !== 'flags' && min(a.y, b.y) < -3) respawn(w, -1);
    if (a.g && b.g && a.g.top && b.g.top) { w.done = true; emit(w, 'done', {}); }
  }
}

// один шаг физики. inp — по одному на каждого
export function step(w, inp, dt = K.dt) {
  w.T += dt; if (w.done) w.doneT += dt; if (!w.run && inp.some(k => k && (k.x || k.jump || k.hold))) w.run = true; if (w.run && !w.done) w.time += dt;
  const [a, b] = w.h; w.lo = min(a.y, b.y); w.hi = max(a.y, b.y); const gs = gustAt(w.T); w.gust = gs; w.wind = gs.f * gs.dir;
  place(w, dt); for (const p of w.h) p.px = p.x; const order = a.on ? [1, 0] : [0, 1];
  for (const i of order) { const p = w.h[i], q = w.h[1 - i]; if (!w.own[i]) { if (p.g) touch(w, p, p.g); continue; } const L = near(w, p.y); control(w, p, q, inp[i] || NOIN, dt, L); move(w, p, q, dt, L); }
  ropeStep(w, dt); for (const p of w.h) if (w.own[p.i]) unstick(w, p, near(w, p.y));
  rams(w, dt); ices(w, dt); eagle(w, dt); rules(w, dt);
  for (const e of w.ev) if ((e.k === 'save' || (e.k === 'hold' && e.save)) && !e.seen) { e.seen = 1; if (e.k === 'hold') e.by = e.i; if (w.T - (w.lastSave || -9) > 1.6 && w.own[e.by]) { w.lastSave = w.T; w.h[e.by].saves++; w.tot.saves++; e.ok = 1; } }
}
