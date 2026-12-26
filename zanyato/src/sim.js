// Правила игры «Занято!». Здесь нет ни графики, ни звука: только мир, который шагает по 1/60 секунды.
import { MAP, useMap } from './map.js';
import { path, free } from './nav.js';

const R0 = {
  target: 60,
  run: 4.55, runKey: 4.1, accel: 36, brake: 28, air: 8, jump: 5.25, grav: 17, rr: 0.27, jumpCd: 0.34,
  bot: 4.75, botAcc: 15, botR: 0.4, dash: 9.4, dashT: 0.32, dashCd: 2.5,
  stun: 1.05, inv: 1.35, stomp: 2.2,
  unlock: 1.5, unlockFast: 0.8, unlockFirst: 0.95, tired: 28, knock: 0.5,
  choke: 3.8, chokeCd: 6, keyDelay: 2, keyFar: 5.2,
  batRun: 1 / 34, batIdle: 1 / 90, batDash: 0.055, batCharge: 0.55, low: 0.2,
  slipperV: 11.5, tea: 3.2, smokeR: 1.6, smokeT: 5.5, soapT: 14, soapR: 0.5,
  itemEvery: 6.5, itemMax: 2,
  bonus: 5,
  tackle: 7.6, tackleT: 0.3, tackleCd: 1.3,
  bounce: 0.3, evFirst: 15, evGap: 15, evRnd: 8, hold: 12,
};
export const R = { ...R0 };
// Режимы: что меняется в правилах. Функция получает уже поправленные картой числа.
export const MODES = {
  classic: { name: 'Классика', sub: 'Кто первым насидит своё время' },
  siege: { name: 'Штурм', sub: 'Продержись 12 секунд подряд. Три раза, и победа', siege: true },
  chaos: { name: 'Дурдом', sub: 'Всё быстрее, предметы и случаи без передышки', R: r => ({ itemEvery: 2.3, itemMax: 4, evFirst: 4, evGap: 2.5, evRnd: 3, dashCd: r.dashCd * 0.6, run: r.run * 1.1, runKey: r.runKey * 1.12, bot: r.bot * 1.1, chokeCd: 3.5 }) },
  night: { name: 'Ночь', sub: 'Света нет весь матч, только фонарики', night: true },
  slip: { name: 'Скользко', sub: 'Полы помыли: заносит всех', R: r => ({ accel: 8.5, brake: 2.6, botAcc: r.botAcc * 0.42, bounce: Math.max(0.55, r.bounce) }) },
};
export function setRules(map, mode) { useMap(map); Object.assign(R, R0, MAP.R || {}); const m = MODES[mode] || MODES.classic; if (m.R) Object.assign(R, m.R(R)); return m; }
export const ITEMS = ['slipper', 'tea', 'smoke', 'soap'];
export const DT = 1 / 60;

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

function newPlayer(i) {
  const s = MAP.starts[i];
  return { i, score: 0, streak: 0, x: s.x, z: s.z, y: 0, vx: 0, vz: 0, vy: 0, fx: i ? -1 : 1, fz: 0, ground: true, stun: 0, how: '', inv: 0, item: null, tea: 0, tk: 0, tkCd: 0, jcd: 0, knock: false, slow: false,
    st: { kick: 0, hit: 0, stomp: 0, sit: 0, best: 0, bonus: 0, key: 0, slip: 0, thrown: 0 } };
}
export function newMatch(seed, opts = {}) {
  const mode = MODES[opts.mode] ? opts.mode : 'classic', M = setRules(opts.map || 'flat', mode);
  return {
    map: MAP.id, mode, siege: !!M.siege, night: !!M.night, hold: R.hold,
    seed, target: M.siege ? 3 : opts.target || R.target, t: 0, phase: 'count', pt: 0, turn: 0, sitter: -1, winner: -1,
    p: [newPlayer(0), newPlayer(1)],
    bot: { x: MAP.dock.x, z: MAP.dock.z, vx: 0, vz: 0, fx: 1, fz: 0, dash: 0, cd: 0, stun: 0, how: '', bat: 1, tea: 0, slow: false, charging: false, wall: 0 },
    key: { s: 'none', x: 0, z: 0, y: 0, vx: 0, vz: 0, vy: 0, t: 0, spot: -1 },
    choke: 0, chokeCd: 0,
    door: { open: true, prog: 0 },
    items: [], itemT: 4, nid: 1, fly: [], spots: [],
    event: null, nextEvent: R.evFirst, lastEvent: '', parcel: null,
    ev: [], rnd: rng(seed), flags: Object.assign({ events: true, items: true }, opts.flags),
    remote: null, auth: true, route: null,
  };
}
export const emit = (w, k, d) => { w.ev.push(Object.assign({ k }, d)); };

/* ---------- столкновения ---------- */
function pushBox(b, r, x0, z0, x1, z1) {
  const qx = clamp(b.x, x0, x1), qz = clamp(b.z, z0, z1); let dx = b.x - qx, dz = b.z - qz; const d2 = dx * dx + dz * dz;
  if (d2 >= r * r) return 0;
  let nx, nz, dep;
  if (d2 > 1e-8) { const d = Math.sqrt(d2); nx = dx / d; nz = dz / d; dep = r - d; }
  else { const l = b.x - x0, ri = x1 - b.x, t = b.z - z0, bo = z1 - b.z, m = Math.min(l, ri, t, bo); if (m === l) { nx = -1; nz = 0; dep = l + r; } else if (m === ri) { nx = 1; nz = 0; dep = ri + r; } else if (m === t) { nx = 0; nz = -1; dep = t + r; } else { nx = 0; nz = 1; dep = bo + r; } }
  b.x += nx * dep; b.z += nz * dep;
  const vn = b.vx * nx + b.vz * nz; if (vn < 0) { b.vx -= vn * nx; b.vz -= vn * nz; return -vn; }
  return 0.001;
}
function pushCircle(b, r, x, z, cr) {
  let dx = b.x - x, dz = b.z - z; const rr = r + cr, d = Math.hypot(dx, dz); if (d >= rr) return 0;
  if (d < 1e-5) { dx = 1; dz = 0; } else { dx /= d; dz /= d; }
  b.x = x + dx * rr; b.z = z + dz * rr; const vn = b.vx * dx + b.vz * dz; if (vn < 0) { b.vx -= vn * dx; b.vz -= vn * dz; return -vn; }
  return 0.001;
}
// kind: 'run' — бегун (может быть сверху на низкой мебели), 'bot' — пылесос, 'key' — ключ
export function collide(w, b, r, kind, y) {
  let hit = 0; const H = MAP.D / 2, W = MAP.W / 2;
  if (b.x < -W + r) { hit = Math.max(hit, -b.vx); b.x = -W + r; if (b.vx < 0) b.vx = 0; } if (b.x > W - r) { hit = Math.max(hit, b.vx); b.x = W - r; if (b.vx > 0) b.vx = 0; }
  if (b.z < -H + r) { hit = Math.max(hit, -b.vz); b.z = -H + r; if (b.vz < 0) b.vz = 0; } if (b.z > H - r) { hit = Math.max(hit, b.vz); b.z = H - r; if (b.vz > 0) b.vz = 0; }
  for (const q of MAP.walls) hit = Math.max(hit, pushBox(b, r, q[0], q[1], q[2], q[3]));
  for (const s of MAP.solids) {
    if (kind === 'bot' && s.under) continue;
    if (kind === 'run' && s.h < 0.6 && y > s.h - 0.14) continue;
    hit = Math.max(hit, s.r ? pushCircle(b, r, s.x, s.z, s.r) : pushBox(b, r, s.x0, s.z0, s.x1, s.z1));
  }
  return hit;
}
export function groundAt(x, z, y) {
  let g = 0;
  for (const s of MAP.solids) { if (s.h >= 0.6 || y < s.h - 0.14) continue; const m = 0.1; const on = s.r ? Math.hypot(x - s.x, z - s.z) < s.r + m : x > s.x0 - m && x < s.x1 + m && z > s.z0 - m && z < s.z1 + m; if (on && s.h > g) g = s.h; }
  return g;
}

/* ---------- бегун ---------- */
export function stepRunner(w, p, inp, dt) {
  p.inv = Math.max(0, p.inv - dt); p.tea = Math.max(0, p.tea - dt); p.tkCd = Math.max(0, p.tkCd - dt); if (p.ground) p.jcd = Math.max(0, p.jcd - dt);
  if (p.tk > 0) p.tk -= dt;
  const busy = p.stun > 0;
  if (busy) { p.stun -= dt; if (p.stun <= 0) { p.stun = 0; p.inv = R.inv; p.how = ''; emit(w, 'up', { i: p.i }); } }
  let ix = inp.x || 0, iz = inp.z || 0; const m = Math.hypot(ix, iz); if (m > 1) { ix /= m; iz /= m; }
  const has = w.key.s === 'held';
  let top = has && w.phase === 'play' ? R.runKey : R.run; if (MAP.zones && p.ground && p.y < 0.1) for (const q of MAP.zones) if (p.x > q.x0 && p.x < q.x1 && p.z > q.z0 && p.z < q.z1) top *= q.k; if (p.jcd > 0.16) top *= 0.72; if (p.tea > 0) top *= 1.34; if (p.slow) top *= 0.42;
  if (!busy && p.tk <= 0) {
    const tx = ix * top, tz = iz * top; const a = (p.ground ? (m > 0.05 ? R.accel : R.brake) : R.air * (m > 0.05 ? 1 : 0.2)) * dt;
    let dx = tx - p.vx, dz = tz - p.vz; const d = Math.hypot(dx, dz); if (d > a) { dx *= a / d; dz *= a / d; } p.vx += dx; p.vz += dz;
    if (m > 0.15) { const k = 1 - Math.exp(-16 * dt), l = Math.hypot(ix, iz); p.fx += (ix / l - p.fx) * k; p.fz += (iz / l - p.fz) * k; const f = Math.hypot(p.fx, p.fz) || 1; p.fx /= f; p.fz /= f; }
    if (inp.a) {
      if (w.phase === 'race') { if (p.tkCd <= 0 && p.ground) { p.tk = R.tackleT; p.tkCd = R.tackleCd; const l = m > 0.15 ? m : 1; const ax = m > 0.15 ? ix / l : p.fx, az = m > 0.15 ? iz / l : p.fz; p.vx = ax * R.tackle; p.vz = az * R.tackle; p.fx = ax; p.fz = az; emit(w, 'tackle', { i: p.i }); } }
      else if (p.ground && p.jcd <= 0) { p.vy = R.jump; p.ground = false; p.y += 0.001; emit(w, 'jump', { i: p.i }); }
    }
  } else if (busy && p.ground) { const k = Math.exp(-5 * dt); p.vx *= k; p.vz *= k; }
  p.x += p.vx * dt; p.z += p.vz * dt; if (w.phase === 'play' && p.ground) { const pl = pull(w); if (pl) p.x += pl * (busy ? 4.6 : 3.7) * dt; }
  collide(w, p, R.rr, 'run', p.y);
  const g = groundAt(p.x, p.z, p.y);
  if (p.ground) { if (p.y > g + 0.02) { p.ground = false; } else p.y = g; }
  if (!p.ground) { p.vy -= R.grav * dt; p.y += p.vy * dt; if (p.y <= g && p.vy <= 0) { p.y = g; const v = -p.vy; p.vy = 0; p.ground = true; p.jcd = R.jumpCd; if (v > 1) emit(w, 'land', { i: p.i, v }); } }
}

/* ---------- пылесос ---------- */
export function stepBot(w, b, inp, dt) {
  b.cd = Math.max(0, b.cd - dt); b.tea = Math.max(0, b.tea - dt); b.wall = Math.max(0, b.wall - dt);
  if (b.stun > 0) { b.stun -= dt; const k = Math.exp(-4 * dt); b.vx *= k; b.vz *= k; b.dash = 0; if (b.stun <= 0) { b.stun = 0; b.how = ''; emit(w, 'botup'); } }
  else {
    let ix = inp.x || 0, iz = inp.z || 0; const m = Math.min(1, Math.hypot(ix, iz)); const l = Math.hypot(ix, iz) || 1; ix = ix / l * m; iz = iz / l * m;
    const low = b.bat < R.low; let top = R.bot * (low ? 0.55 : 1); if (b.tea > 0) top *= 1.32; if (b.slow) top *= 0.42; if (w.key.s === 'bot') top *= 0.8;
    if (b.dash > 0) { b.dash -= dt; if (b.dash <= 0) { const v = Math.hypot(b.vx, b.vz) || 1; b.vx *= top / v; b.vz *= top / v; } }
    else {
      const a = R.botAcc * (m > 0.05 ? 1 : 0.9) * dt; let dx = ix * top - b.vx, dz = iz * top - b.vz; const d = Math.hypot(dx, dz); if (d > a) { dx *= a / d; dz *= a / d; } b.vx += dx; b.vz += dz;
      if (inp.a) {
        if (b.cd <= 0 && !low && !b.slow) { const ax = m > 0.2 ? ix / m : b.fx, az = m > 0.2 ? iz / m : b.fz; b.dash = R.dashT; b.cd = R.dashCd; b.vx = ax * R.dash; b.vz = az * R.dash; b.fx = ax; b.fz = az; b.bat = Math.max(0, b.bat - R.batDash); emit(w, 'dash'); }
        else emit(w, 'nodash');
      }
    }
    const v = Math.hypot(b.vx, b.vz); if (v > 0.5) { const k = 1 - Math.exp(-14 * dt); b.fx += (b.vx / v - b.fx) * k; b.fz += (b.vz / v - b.fz) * k; const f = Math.hypot(b.fx, b.fz) || 1; b.fx /= f; b.fz /= f; }
    b.bat = Math.max(0, b.bat - dt * (R.batIdle + R.batRun * Math.min(1, v / R.bot)));
  }
  const pl = pull(w); if (pl) { b.vx += pl * 26 * dt; b.vz *= Math.exp(-3 * dt); } const was = Math.hypot(b.vx, b.vz), ox = b.vx, oz = b.vz;
  b.x += b.vx * dt; b.z += b.vz * dt;
  const hit = collide(w, b, R.botR, 'bot', 0);
  if (hit > 1.6 && b.wall <= 0) {
    b.wall = 0.2; emit(w, 'wall', { v: hit });
    if (b.dash > 0 && hit > 5.5) { b.dash = 0; b.stun = 0.55; b.how = 'bonk'; b.vx = -ox * 0.25; b.vz = -oz * 0.25; emit(w, 'bonk'); }
    else { b.vx += (b.vx - ox) * R.bounce; b.vz += (b.vz - oz) * R.bounce; }
  }
  const dd = Math.hypot(b.x - MAP.dock.x, b.z - MAP.dock.z), ch = dd < 0.55 && b.stun <= 0 && b.bat < (b.charging ? 1 : 0.93);
  if (ch) { b.bat = Math.min(1, b.bat + R.batCharge * dt); if (!b.charging) emit(w, 'charge'); if (b.bat >= 1) emit(w, 'full'); } b.charging = ch;
  return was;
}

/* ---------- то, что решает мир ---------- */
export function fall(w, p, nx, nz, how, sp = 4.4, up = 3) { p.stun = how === 'slip' ? R.stun * 0.95 : R.stun; p.how = how; p.vx = nx * sp; p.vz = nz * sp; p.vy = up; p.ground = false; p.y += 0.01; p.tk = 0; if (how === 'hit' && sp > 0) { p.fx = -nx; p.fz = -nz; } if (w.key.s === 'held') throwKey(w, p.x, p.y + 0.9, p.z, nx, nz); w.door.prog = 0; }
function throwKey(w, x, y, z, nx, nz) {
  const k = w.key, a = (w.rnd() - 0.5) * 1.6, c = Math.cos(a), s = Math.sin(a); let dx = nx * c - nz * s, dz = nx * s + nz * c;
  // ключ отлетает скорее от двери, чем к ней
  const ddx = x - MAP.doorSpot.x, ddz = z - MAP.doorSpot.z, dl = Math.hypot(ddx, ddz) || 1; dx += ddx / dl * 0.7; dz += ddz / dl * 0.7; const l = Math.hypot(dx, dz) || 1; const v = 2.9 + w.rnd() * 1.3;
  k.s = 'air'; k.x = x; k.y = y; k.z = z; k.vx = dx / l * v; k.vz = dz / l * v; k.vy = 3.6; k.t = 0; emit(w, 'keydrop', { x, z });
}
export function stunBot(w, sec, how) { const b = w.bot; b.stun = sec; b.how = how; b.dash = 0; w.bs = { n: ((w.bs && w.bs.n) || 0) + 1, sec, how }; if (w.key.s === 'bot') spit(w, true); }
function spit(w, forced) { const b = w.bot; const a = w.rnd() * 6.283; w.choke = 0; w.chokeCd = R.chokeCd; throwKey(w, b.x, 0.35, b.z, forced ? Math.cos(a) : -b.fx, forced ? Math.sin(a) : -b.fz); emit(w, 'spit'); }

function spawnKey(w) {
  const p = w.p[1 - w.sitter]; const L = MAP.keySpots.map((s, i) => ({ s, i, d: Math.hypot(s.x - p.x, s.z - p.z) })).filter(o => o.i !== w.key.spot && o.d > (w.turn === 1 ? 2.2 : R.keyFar));
  if (!L.length) L.push({ s: MAP.keySpots[0], i: 0, d: 9 });
  if (w.turn === 1) { L.sort((a, b) => a.d - b.d); L.length = Math.min(4, L.length); }          // первая посиделка короче: сел первым — ещё не победил
  const o = L[(w.rnd() * L.length) | 0]; const k = w.key; k.s = 'floor'; k.x = o.s.x; k.z = o.s.z; k.y = 0; k.vx = k.vz = k.vy = 0; k.t = 0; k.spot = o.i; emit(w, 'key', { x: k.x, z: k.z });
}
function stepKey(w, dt) {
  const k = w.key; k.t += dt;
  if (k.s === 'air') {
    k.vy -= 14 * dt; k.x += k.vx * dt; k.z += k.vz * dt; k.y += k.vy * dt; collide(w, k, 0.22, 'key', 0);
    if (k.y <= 0) { k.y = 0; if (k.vy < -2.2) { k.vy *= -0.38; k.vx *= 0.55; k.vz *= 0.55; emit(w, 'clink', { v: 0.6 }); } else { k.s = 'floor'; k.vx = k.vz = k.vy = 0; k.t = 0; if (!free('runner', k.x, k.z)) { let best = null, bd = 9; for (let a = 0; a < 24; a++) for (let r = 0.2; r < 1.4; r += 0.2) { const x = k.x + Math.cos(a / 24 * 6.283) * r, z = k.z + Math.sin(a / 24 * 6.283) * r; if (r < bd && free('runner', x, z)) { bd = r; best = [x, z]; } } if (best) { k.x = best[0]; k.z = best[1]; } } } }
  }
}
export function use(w, i) {
  const p = w.p[i], it = p.item; if (!it) return; const robot = i === w.sitter, b = robot ? w.bot : p; if (b.stun > 0) return; p.item = null;
  if (it === 'slipper') {
    let ax = b.fx, az = b.fz; const T = robot ? w.p[1 - i] : w.bot; const dx = T.x + T.vx * 0.25 - b.x, dz = T.z + T.vz * 0.25 - b.z, d = Math.hypot(dx, dz) || 1; const dot = (dx * ax + dz * az) / d; if (d < 7.5 && dot > (robot ? 0.55 : 0.2)) { ax = dx / d; az = dz / d; }
    w.fly.push({ id: w.nid++, by: i, robot, x: b.x + ax * 0.4, z: b.z + az * 0.4, y: robot ? 0.28 : b.y + 0.75, vx: ax * R.slipperV, vz: az * R.slipperV, vy: robot ? 0.6 : -0.3, t: 0 }); if (!robot) { p.fx = ax; p.fz = az; }
  } else if (it === 'tea') b.tea = R.tea;
  else if (it === 'smoke') w.spots.push({ id: w.nid++, k: 'smoke', by: i, x: b.x, z: b.z, r: R.smokeR, t: 0, life: R.smokeT });
  else if (it === 'soap') w.spots.push({ id: w.nid++, k: 'soap', by: i, x: b.x - b.fx * 0.65, z: b.z - b.fz * 0.65, r: R.soapR, t: 0, life: R.soapT });
  emit(w, 'use', { i, it, robot });
}
export function unlockTime(w) { const t = R.unlock + (R.unlockFast - R.unlock) * clamp(w.p[w.sitter].streak / R.tired, 0, 1); return w.turn === 1 ? Math.min(t, R.unlockFirst) : t; }
export function rate(w) { const o = w.p[1 - w.sitter]; return o && o.knock ? R.knock : 1; }

function interact(w, dt) {
  const s = w.sitter, p = w.p[1 - s], b = w.bot, k = w.key;
  // пылесос против ног
  let dx = p.x - b.x, dz = p.z - b.z, d = Math.hypot(dx, dz) || 1e-4; const nx = dx / d, nz = dz / d;
  if (b.stun <= 0 && p.stun <= 0 && !p.ground && p.vy < 0 && p.y > 0.08 && p.y < 0.5 && d < 0.56) {
    stunBot(w, R.stomp, 'stomp'); p.vy = 4.4; p.y = Math.max(p.y, 0.3); p.st.stomp++; b.vx *= 0.2; b.vz *= 0.2; emit(w, 'stomp', { i: p.i });
  } else if (p.y < 0.2 && p.stun <= 0 && d < R.rr + R.botR + 0.03) {
    const vn = b.vx * nx + b.vz * nz;
    if (b.stun <= 0 && p.inv <= 0 && vn > 1.3) { fall(w, p, nx, nz, 'hit', 3 + Math.min(3.4, vn * 0.35), 3.1); w.p[s].st.hit++; emit(w, 'hit', { i: p.i, v: vn }); if (!w.remote) { b.vx *= 0.35; b.vz *= 0.35; if (b.dash > 0) b.dash = 0; } }
    else { const o = R.rr + R.botR + 0.03 - d; p.x += nx * o; p.z += nz * o; const v = p.vx * nx + p.vz * nz; if (v < 0) { p.vx -= v * nx; p.vz -= v * nz; } collide(w, p, R.rr, 'run', p.y); }
  }
  // ключ
  if (k.s === 'none') { k.t += dt; if (k.t > (w.turn === 1 ? 0.2 : R.keyDelay)) spawnKey(w); }
  else if (k.s === 'floor') {
    if (p.stun <= 0 && Math.hypot(p.x - k.x, p.z - k.z) < 0.62 && p.y < 0.75) { k.s = 'held'; p.st.key++; emit(w, 'gotkey', { i: p.i }); }
    else if (k.t > 0.45 && w.chokeCd <= 0 && b.stun <= 0 && Math.hypot(b.x - k.x, b.z - k.z) < 0.55) { k.s = 'bot'; w.choke = R.choke; emit(w, 'suck'); }
  } else if (k.s === 'bot') { w.choke -= dt; k.x = b.x; k.z = b.z; if (w.choke <= 0) spit(w, false); }
  if (k.s === 'held') { k.x = p.x; k.z = p.z; k.y = p.y; }
  w.chokeCd = Math.max(0, w.chokeCd - dt);
  // дверь
  const D = MAP.doorSpot, at = Math.hypot(p.x - D.x, p.z - D.z) < D.r && p.ground && p.y < 0.1 && p.stun <= 0;
  if (at && k.s === 'held') { const was = w.door.prog; w.door.prog += dt / unlockTime(w); if ((was * 3 | 0) !== (w.door.prog * 3 | 0) || !was) emit(w, 'turn'); if (w.door.prog >= 1) return true; }
  else w.door.prog = Math.max(0, w.door.prog - dt * 1.6);
  const kn = at && k.s !== 'held' && Math.hypot(p.vx, p.vz) < 1.4; if (kn && !p.knock) emit(w, 'knock', { i: p.i }); p.knock = kn;
  // предметы
  if (w.flags.items) { w.itemT -= dt; if (w.itemT <= 0) { w.itemT = R.itemEvery * (0.8 + w.rnd() * 0.5); if (w.items.length < R.itemMax) { const L = MAP.itemSpots.filter(q => !w.items.some(o => o.x === q.x && o.z === q.z) && Math.hypot(q.x - p.x, q.z - p.z) > 1.6 && Math.hypot(q.x - b.x, q.z - b.z) > 1.6); const q = L[(w.rnd() * L.length) | 0]; if (q) { const it = { id: w.nid++, it: ITEMS[(w.rnd() * ITEMS.length) | 0], x: q.x, z: q.z, t: 0 }; w.items.push(it); emit(w, 'item', { id: it.id }); } } } }
  for (let i = w.items.length - 1; i >= 0; i--) {
    const o = w.items[i]; o.t += dt; let who = -1; if (!p.item && p.stun <= 0 && Math.hypot(p.x - o.x, p.z - o.z) < 0.6 && p.y < 0.8) who = 1 - s; else if (!w.p[s].item && b.stun <= 0 && Math.hypot(b.x - o.x, b.z - o.z) < 0.6) who = s;
    if (who >= 0) { w.p[who].item = o.it; w.items.splice(i, 1); emit(w, 'pick', { i: who, it: o.it, x: o.x, z: o.z }); } else if (o.t > 22) w.items.splice(i, 1);
  }
  // тапки в полёте
  for (let i = w.fly.length - 1; i >= 0; i--) {
    const f = w.fly[i]; f.t += dt; const ox = f.vx, oz = f.vz; f.x += f.vx * dt; f.z += f.vz * dt; f.y = Math.max(0.12, f.y + f.vy * dt); let gone = f.t > 1.1;
    if (collide(w, f, 0.14, f.y > 0.95 ? 'bot' : 'key', 0) > 0) { gone = true; emit(w, 'thud', { x: f.x, z: f.z }); }
    if (!gone) {
      if (f.robot) { if (p.stun <= 0 && p.inv <= 0 && Math.hypot(p.x - f.x, p.z - f.z) < 0.5 && Math.abs(p.y + 0.3 - f.y) < 0.55) { const l = Math.hypot(ox, oz); fall(w, p, ox / l, oz / l, 'hit', 3.8, 3); w.p[s].st.hit++; w.p[s].st.thrown++; gone = true; emit(w, 'slap', { i: p.i }); } }
      else if (b.stun <= 0 && Math.hypot(b.x - f.x, b.z - f.z) < 0.62) { stunBot(w, R.stomp * 0.9, 'slap'); b.vx = ox * 0.3; b.vz = oz * 0.3; w.p[1 - s].st.thrown++; gone = true; emit(w, 'slapbot'); }
    }
    if (gone) w.fly.splice(i, 1);
  }
  // дым и мыло
  p.slow = false; b.slow = false;
  for (let i = w.spots.length - 1; i >= 0; i--) {
    const o = w.spots[i]; o.t += dt; if (o.t > o.life) { w.spots.splice(i, 1); continue; }
    const mine = o.by === s;                                   // чьё: сидящего или бегуна
    if (o.k === 'smoke') { if (mine) { if (Math.hypot(p.x - o.x, p.z - o.z) < o.r) p.slow = true; } else if (Math.hypot(b.x - o.x, b.z - o.z) < o.r + 0.1) b.slow = true; }
    else if (o.t > 0.35) {
      if (mine) { if (p.ground && p.y < 0.05 && p.stun <= 0 && p.inv <= 0 && Math.hypot(p.x - o.x, p.z - o.z) < o.r) { const l = Math.hypot(p.vx, p.vz); fall(w, p, l > 0.3 ? p.vx / l : 0, l > 0.3 ? p.vz / l : 1, 'slip', 4, 3.4); w.p[s].st.slip++; w.spots.splice(i, 1); emit(w, 'slip', { i: p.i }); } }
      else if (b.stun <= 0 && Math.hypot(b.x - o.x, b.z - o.z) < o.r + 0.12) { stunBot(w, 1.25, 'spin'); w.p[1 - s].st.slip++; w.spots.splice(i, 1); emit(w, 'spin'); }
    }
  }
  // случаи
  if (w.flags.events) stepEvent(w, dt, p, b);
  return false;
}
// где и когда падают яблоки: считается из одного числа, поэтому у обоих телефонов одинаково
let apA = -1, apL = []; export function apples(a) { if (a !== apA) { apA = a; const r = rng(a + 11); apL = []; for (let i = 0, n = 0; i < 46 && n < 400; n++) { const x = (r() - 0.5) * (MAP.W - 1.4), z = (r() - 0.5) * (MAP.D - 1.4); if (!free('robot', x, z)) continue; apL.push({ t: 1.5 + i * 0.125, x, z }); i++; } } return apL; }
// тормозит поезд: всех, кто стоит на полу, тащит в одну сторону
const BR0 = 0.95, BR1 = 2.15; export function pull(w) { const e = w.event; if (!e || e.type !== 'brake' || e.t < BR0 || e.t > BR1) return 0; return e.a * Math.min(1, (e.t - BR0) / 0.18, (BR1 - e.t) / 0.25); }
function stepEvent(w, dt, p, b) {
  const e = w.event;
  if (!e) {
    w.nextEvent -= dt; if (w.nextEvent > 0) return;
    const L = (MAP.events || ['dark', 'quiet', 'parcel']).filter(x => x !== w.lastEvent && !(w.night && x === 'dark')); const type = L[(w.rnd() * L.length) | 0]; w.lastEvent = type; w.event = { type, t: 0, a: type === 'brake' ? (w.rnd() < 0.5 ? -1 : 1) : (w.rnd() * 1e6) | 0, caught: [false, false] }; emit(w, 'event', { type, a: w.event.a });
    if (type === 'parcel') w.parcel = { x: MAP.parcel.x, z: MAP.parcel.z, t: 0 };
    return;
  }
  e.t += dt; let done = false;
  if (e.type === 'dark') done = e.t > 9;
  else if (e.type === 'brake') done = e.t > 2.6;
  else if (e.type === 'lag') done = e.t > 6;
  else if (e.type === 'apples') {
    for (const q of apples(e.a)) if (e.t >= q.t && e.t - dt < q.t) { emit(w, 'apple', { x: q.x, z: q.z }); if (p.stun <= 0 && p.inv <= 0 && Math.hypot(p.x - q.x, p.z - q.z) < 0.5) { fall(w, p, 0, 0, 'hit', 0, 2.4); emit(w, 'bonked', { i: p.i, x: p.x, z: p.z }); } if (b.stun <= 0 && Math.hypot(b.x - q.x, b.z - q.z) < 0.52) { stunBot(w, 1.3, 'bump'); b.vx *= 0.2; b.vz *= 0.2; emit(w, 'bonked', { i: -1, x: b.x, z: b.z }); } }
    done = e.t > 7.6;
  }
  else if (e.type === 'quiet') {
    if (e.t > 1.5 && e.t - dt <= 1.5) emit(w, 'listen');
    if (e.t > 1.62 && e.t < 3.0) {
      if (!e.caught[1 - w.sitter] && p.stun <= 0 && p.inv <= 0 && (Math.hypot(p.vx, p.vz) > 1 || !p.ground)) { e.caught[1 - w.sitter] = true; fall(w, p, 0, 0, 'bump', 0, 5.2); emit(w, 'bump', { i: p.i, x: p.x, z: p.z }); }
      if (!e.caught[w.sitter] && b.stun <= 0 && (!w.remote || e.t > 2.0) && Math.hypot(b.vx, b.vz) > 1) { e.caught[w.sitter] = true; stunBot(w, 1.7, 'bump'); b.vx = b.vz = 0; emit(w, 'bump', { i: -1, x: b.x, z: b.z }); }
    }
    done = e.t > 3.1;
  } else if (e.type === 'parcel') {
    const q = w.parcel; if (q) { q.t += dt; let who = -1; if (q.t > 0.6) { if (p.stun <= 0 && Math.hypot(p.x - q.x, p.z - q.z) < 0.72) who = 1 - w.sitter; else if (b.stun <= 0 && Math.hypot(b.x - q.x, b.z - q.z) < 0.72) who = w.sitter; }
      if (who >= 0) { const o = w.p[who]; if (w.siege) { const q2 = w.p[w.sitter]; q2.streak = Math.max(0, Math.min(w.hold - 0.5, q2.streak + (who === w.sitter ? R.bonus : -R.bonus))); } else o.score = Math.min(w.target - (who === w.sitter ? 0 : 1), o.score + R.bonus); o.st.bonus++; w.parcel = null; emit(w, 'bonus', { i: who, x: q.x, z: q.z }); } }
    done = !w.parcel || e.t > 12; if (done) w.parcel = null;
  }
  if (done) { emit(w, 'eventend', { type: e.type }); w.event = null; w.nextEvent = R.evGap + w.rnd() * R.evRnd; }
}

/* ---------- кто сидит, кто бежит ---------- */
export function setPhase(w, ph) { w.phase = ph; w.pt = 0; emit(w, 'phase', { ph }); }
function clearRound(w) { w.key.s = 'none'; w.key.t = 0; w.choke = 0; w.chokeCd = 0; w.door.prog = 0; w.fly.length = 0; w.p[0].knock = w.p[1].knock = false; w.p[0].slow = w.p[1].slow = false; if (w.event && w.event.type !== 'dark') { w.event = null; w.parcel = null; w.nextEvent = Math.max(w.nextEvent, Math.min(8, R.evFirst)); } }
export function seat(w, i, from) {        // i садится; from — кого выгнали (или -1)
  w.turn++; w.sitter = i; const p = w.p[i]; p.streak = 0; p.vx = p.vz = p.vy = 0; p.y = 0; p.ground = true; p.stun = 0; p.inv = 0; p.tea = 0; p.tk = 0;
  clearRound(w); w.door.open = true;
  if (from >= 0) { const q = w.p[from]; q.stun = 0; q.how = 'kicked'; q.x = MAP.seat.x; q.z = MAP.seat.z; q.vx = q.vz = q.vy = 0; q.tea = 0; const side = w.rnd() < 0.5 ? -1 : 1; q.lx = MAP.land.x + side * (0.5 + w.rnd() * 0.8); q.lz = MAP.land.z - 0.2 + w.rnd() * 0.5; if (!w.gave) p.st.kick++; w.route = path('robot', w.bot.x, w.bot.z, MAP.dock.x, MAP.dock.z).pts; }
  else w.route = null;
  w.bot.stun = 0; w.bot.how = ''; w.bot.dash = 0; w.bot.tea = 0; w.bot.slow = false; w.bot.vx = w.bot.vz = 0;
  setPhase(w, from >= 0 ? 'swap' : 'enter');
}
export const SWAP = 2.7, ENTER = 1.7;
function cinematic(w, dt) {
  const swap = w.phase === 'swap', T = swap ? SWAP : ENTER, p = w.p[w.sitter], q = w.p[1 - w.sitter];
  if (swap) {
    const u = clamp((w.pt - 0.12) / 0.75, 0, 1); q.x = MAP.seat.x * (1 - u) * (1 - u) + 2 * u * (1 - u) * (MAP.door.x + 0.1) + q.lx * u * u; q.z = MAP.seat.z + (q.lz - MAP.seat.z) * u; q.y = Math.sin(u * Math.PI) * 1.25; if (u >= 1 && w.pt - dt < 0.87) emit(w, 'thump', { i: q.i });
    q.fx = 0; q.fz = 1;
    let left = 9.5 * dt; const b = w.bot; while (left > 0 && w.route && w.route.length) { const g = w.route[0], dx = g.x - b.x, dz = g.z - b.z, d = Math.hypot(dx, dz); if (d <= left) { b.x = g.x; b.z = g.z; left -= d; w.route.shift(); } else { b.x += dx / d * left; b.z += dz / d * left; b.fx = dx / d; b.fz = dz / d; left = 0; } }
    if (w.pt > 1.9) { b.x += (MAP.dock.x - b.x) * 0.2; b.z += (MAP.dock.z - b.z) * 0.2; }
  }
  const a = swap ? 0.35 : 0.05, v = clamp((w.pt - a) / 0.85, 0, 1); if (p.sx === undefined || w.pt <= dt * 1.5) { p.sx = p.x; p.sz = p.z; }
  const e = v * v * (3 - 2 * v); const mx = MAP.door.x, mz = MAP.door.z; if (e < 0.5) { const f = e * 2; p.x = p.sx + (mx - p.sx) * f; p.z = p.sz + (mz - p.sz) * f; } else { const f = e * 2 - 1; p.x = mx + (MAP.seat.x - mx) * f; p.z = mz + (MAP.seat.z - mz) * f; }
  if (w.pt > T - 0.75 && w.door.open) { w.door.open = false; emit(w, 'slam'); }
  if (w.pt >= T) { p.x = MAP.seat.x; p.z = MAP.seat.z; p.sx = undefined; w.bot.bat = 1; w.bot.x = MAP.dock.x; w.bot.z = MAP.dock.z; w.bot.vx = w.bot.vz = 0; w.bot.fx = 0.7; w.bot.fz = -0.7; if (swap) { q.x = q.lx; q.z = q.lz; q.y = 0; q.ground = true; q.how = ''; q.inv = 1.6; q.vx = q.vz = 0; } setPhase(w, 'play'); emit(w, 'go'); }
}

// «лагает»: руки отстают от рук на четверть секунды
function lagged(w, inp) { const H = w.hist || (w.hist = []); H.push(inp.map(o => ({ x: o.x || 0, z: o.z || 0, a: !!o.a, b: !!o.b }))); if (H.length > 17) H.shift(); const e = w.event; if (!e || e.type !== 'lag' || e.t < 0.5) return inp; return H[0].map((o, i) => ({ ...o, b: inp[i].b })); }
export function step(w, inp, dt = DT) {
  w.t += dt; w.pt += dt; if (w.phase === 'play') inp = lagged(w, inp);
  if (w.phase === 'count') { if (w.pt >= 3) setPhase(w, 'race'); return; }
  if (w.phase === 'end') return;
  if (w.phase === 'race') {
    const [a, b] = w.p; stepRunner(w, a, inp[0], dt); stepRunner(w, b, inp[1], dt);
    const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || 1e-4, nx = dx / d, nz = dz / d;
    if (d < 0.56) {
      const A = a.tk > 0 && b.stun <= 0 && b.inv <= 0, B = b.tk > 0 && a.stun <= 0 && a.inv <= 0;
      if (A) { fall(w, b, nx, nz, 'hit', 4.6, 2.6); emit(w, 'shove', { i: 1 }); } if (B) { fall(w, a, -nx, -nz, 'hit', 4.6, 2.6); emit(w, 'shove', { i: 0 }); }
      const o = (0.56 - d) / 2; a.x -= nx * o; a.z -= nz * o; b.x += nx * o; b.z += nz * o;
    }
    const D = MAP.doorSpot; const r = w.p.map(p => (p.stun <= 0 && Math.hypot(p.x - D.x, p.z - D.z) < 0.5 ? Math.hypot(p.x - D.x, p.z - D.z) : 9)); if (r[0] < 9 || r[1] < 9) { const i = r[0] === r[1] ? (w.rnd() < 0.5 ? 0 : 1) : r[0] < r[1] ? 0 : 1; const o = w.p[1 - i]; o.stun = 0; o.how = ''; o.tk = 0; seat(w, i, -1); }
    return;
  }
  if (w.phase === 'swap' || w.phase === 'enter') { cinematic(w, dt); if (w.phase === 'enter') { stepRunner(w, w.p[1 - w.sitter], { x: 0, z: 0 }, dt); } return; }
  // игра
  const s = w.sitter, p = w.p[1 - s];
  if (inp[1 - s].b) use(w, 1 - s); if (inp[s].b) use(w, s);
  if (w.remote !== 'runner') stepRunner(w, p, inp[1 - s], dt);
  if (w.remote !== 'bot') stepBot(w, w.bot, inp[s], dt);
  if (!w.auth) return;
  stepKey(w, dt); const pl = pull(w); if (pl) { if (w.key.s === 'floor') { w.key.x += pl * 2.6 * dt; collide(w, w.key, 0.24, 'key', 0); } for (const o of w.items) { const q = { x: o.x + pl * 2.2 * dt, z: o.z, vx: 0, vz: 0 }; collide(w, q, 0.24, 'key', 0); o.x = q.x; o.z = q.z; } }
  if (interact(w, dt)) { seat(w, 1 - s, s); return; }
  const q = w.p[s], add = dt * rate(w); if (!w.siege) q.score += add; q.streak += add; q.st.sit += add; if (q.streak > q.st.best) q.st.best = q.streak;
  if (w.siege && q.streak >= w.hold) { q.score++; q.st.held = (q.st.held || 0) + 1; emit(w, 'held', { i: s }); if (q.score < w.target) { w.gave = true; seat(w, 1 - s, s); w.gave = false; return; } }
  if (q.score >= w.target) { q.score = w.target; w.winner = s; w.door.open = true; setPhase(w, 'end'); }
}
