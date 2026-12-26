// Боты. Один умеет и бегать, и рулить пылесосом. skill 0…1.
import { MAP } from './map.js';
import { R } from './sim.js';
import { path, steer, sight, free } from './nav.js';
const hyp = Math.hypot;
export function newBrain(skill, rnd = Math.random) { return { skill, rnd, t: 0, go: null, pts: null, goal: null, react: 0, seen: null, wob: rnd() * 9, mood: 0, jumpAt: 0, cool: 0, freeze: false, evt: null, side: rnd() < 0.5 ? -1 : 1 }; }
function follow(kind, b, x, z, m, avoid) {
  if (!m.pts || !m.goal || hyp(m.goal.x - x, m.goal.z - z) > 0.35 || m.t - m.at > 0.45) { m.pts = path(kind, b.x, b.z, x, z, avoid).pts; m.goal = { x, z }; m.at = m.t; }
  while (m.pts.length > 1 && hyp(m.pts[0].x - b.x, m.pts[0].z - b.z) < 0.3) m.pts.shift();
  const q = steer(kind, b.x, b.z, m.pts); let dx = q.x - b.x, dz = q.z - b.z; const d = hyp(dx, dz) || 1; const near = hyp(x - b.x, z - b.z); const k = near < 0.25 ? near / 0.25 : 1; return { x: dx / d * k, z: dz / d * k };
}
export function think(w, i, m, dt) {
  m.t += dt; m.cool -= dt; const out = { x: 0, z: 0, a: false, b: false };
  if (w.phase === 'race') return race(w, i, m, out);
  if (w.phase !== 'play') { m.pts = null; return out; }
  const e = w.event;
  if (e && e.type === 'quiet') { if (m.evt !== e) { m.evt = e; m.freeze = m.rnd() < 0.55 + 0.42 * m.skill; m.late = m.rnd() * (0.35 - 0.3 * m.skill); } if (m.freeze && e.t > 1.05 + m.late) return out; }
  const o = i === w.sitter ? robot(w, i, m, out) : runner(w, i, m, out);
  // лёгкая неидеальность руки
  const a = Math.sin(m.t * 2.3 + m.wob) * 0.22 * (1 - m.skill), c = Math.cos(a), s = Math.sin(a); const x = o.x * c - o.z * s; o.z = o.x * s + o.z * c; o.x = x; return o;
}
function race(w, i, m, out) {
  if (w.pt < (m.go0 || (m.go0 = 0.05 + m.rnd() * (0.4 - 0.25 * m.skill)))) return out;
  const p = w.p[i], q = w.p[1 - i]; const v = follow('runner', p, MAP.doorSpot.x, MAP.doorSpot.z, m); out.x = v.x; out.z = v.z; const d = hyp(q.x - p.x, q.z - p.z);
  if (d < 1.25 && p.tkCd <= 0 && q.stun <= 0 && ((q.x - p.x) * v.x + (q.z - p.z) * v.z) / d > 0.35 && m.rnd() < 0.05 + 0.12 * m.skill) { out.x = (q.x - p.x) / d; out.z = (q.z - p.z) / d; out.a = true; } return out;
}
function runner(w, i, m, out) {
  const p = w.p[i], b = w.bot, k = w.key, D = MAP.doorSpot; const dist = hyp(b.x - p.x, b.z - p.z), bv = hyp(b.vx, b.vz), active = b.stun <= 0; let gx, gz, av = null;
  const dark = w.event && w.event.type === 'dark';
  if (k.s === 'held') { gx = D.x; gz = D.z; }
  else if (k.s === 'floor' || k.s === 'air') { gx = k.x; gz = k.z; }
  else if (k.s === 'bot') { gx = b.x + b.vx * 0.3; gz = b.z + b.vz * 0.3; }
  else { gx = D.x; gz = D.z; }
  if (w.parcel && hyp(w.parcel.x - p.x, w.parcel.z - p.z) < 4.6 && !(k.s === 'held' && hyp(p.x - D.x, p.z - D.z) < 2)) { gx = w.parcel.x; gz = w.parcel.z; }
  else if (!p.item && k.s !== 'held') { let bd = 1.9 + m.skill; for (const o of w.items) { const dd = hyp(o.x - p.x, o.z - p.z); if (dd < bd) { bd = dd; gx = o.x; gz = o.z; } } }
  if (active && k.s !== 'bot') av = { x: b.x, z: b.z, r: 1.7, w: 1.5 + m.skill * 3 };
  const v = follow('runner', p, gx, gz, m, av); out.x = v.x; out.z = v.z;
  const atDoor = hyp(p.x - D.x, p.z - D.z);
  // предметы
  if (p.item && active) {
    if (p.item === 'slipper') { if (dist < 5.2 && dist > 0.9 && sight('robot', p.x, p.z, b.x, b.z) && ((k.s === 'held') || dist < 2.8) && m.rnd() < 0.03 + 0.05 * m.skill) out.b = true; }
    else if (p.item === 'smoke') { if (k.s === 'held' && atDoor < 1.2 && dist < 4.5) out.b = true; }
    else if (p.item === 'tea') { if (k.s === 'held' && atDoor > 2.5) out.b = true; }
    else if (p.item === 'soap') { if (dist < 2.6 && dist > 0.8 && (b.vx * (p.x - b.x) + b.vz * (p.z - b.z)) / dist > 1.5 && m.rnd() < 0.08) out.b = true; }
  }
  // прыжок: через пылесос или на него. Реакция зависит от умения.
  if (p.ground && active && p.stun <= 0 && p.y < 0.1) {
    const rx = b.x - p.x, rz = b.z - p.z, vx = b.vx - p.vx, vz = b.vz - p.vz, vv = vx * vx + vz * vz; const tca = vv > 0.2 ? Math.max(0, -(rx * vx + rz * vz) / vv) : 9; const cx = rx + vx * tca, cz = rz + vz * tca, dm = hyp(cx, cz); const threat = dm < 0.72 && tca < 0.34 + 0.05 * m.skill && (bv > 1.2 || dist < 1);
    if (threat) { if (m.react <= 0) m.react = 0.0001 + (0.17 - 0.13 * m.skill) * (0.5 + m.rnd()) + (dark ? 0.05 : 0); } else m.react = 0;
    if (m.react > 0) { m.react -= 1 / 60; if (m.react <= 0) { out.a = true; m.react = -0.3; } } else if (m.react < 0) m.react = Math.min(0, m.react + 1 / 60);
    // напрыгнуть: через ~0,5 с он будет там, куда я приземлюсь
    if (!out.a && m.cool <= 0 && dist < 2.3 && dist > 0.8) { const T = 0.5, bx = b.x + b.vx * T, bz = b.z + b.vz * T; const jx = bx - p.x, jz = bz - p.z, jd = hyp(jx, jz); if (jd < R.run * T + 0.25 && jd > 0.5 && m.rnd() < 0.015 + 0.05 * m.skill * m.skill) { out.x = jx / jd * Math.min(1, jd / (R.run * T)); out.z = jz / jd * Math.min(1, jd / (R.run * T)); out.a = true; m.cool = 1.2; m.jx = out.x; m.jz = out.z; } }
  } else if (!p.ground && m.cool > 0.5 && m.jx !== undefined) { const T = Math.max(0.05, (p.vy + Math.sqrt(p.vy * p.vy + 2 * R.grav * p.y)) / R.grav - 0.08); const jx = b.x + b.vx * T - p.x, jz = b.z + b.vz * T - p.z, jd = hyp(jx, jz) || 1, q = Math.min(1, jd / (R.run * T)); out.x = jx / jd * q; out.z = jz / jd * q; }
  if (atDoor < 0.4 && !w.parcel && (k.s === 'held' || k.s === 'none')) { out.x *= 0.1; out.z *= 0.1; }
  return out;
}
function robot(w, i, m, out) {
  const b = w.bot, p = w.p[1 - i], k = w.key, D = MAP.doorSpot, me = w.p[i]; const dist = hyp(p.x - b.x, p.z - b.z) || 1; const pd = hyp(p.x - D.x, p.z - D.z), dockD = hyp(b.x - MAP.dock.x, b.z - MAP.dock.z); let gx, gz;
  const eta = pd / R.runKey;
  if (m.dock) { if (b.bat > 0.8 || (k.s === 'held' && eta < 1.3 && b.bat > 0.35)) m.dock = false; }
  else if (b.bat < 0.24 + 0.1 * m.skill && !(k.s === 'held' && eta < 2.4)) m.dock = true; else if (b.bat < 0.6 && dockD < 1.6 && k.s !== 'held') m.dock = true;
  if (m.dock) { gx = MAP.dock.x; gz = MAP.dock.z; }
  else if (k.s === 'bot') { let best = null, bd = -1; if (!m.flee || m.t - m.fleeAt > 1.2) { for (const s of MAP.keySpots) { const d = hyp(s.x - p.x, s.z - p.z) - hyp(s.x - b.x, s.z - b.z) * 0.4 + hyp(s.x - D.x, s.z - D.z) * 0.3; if (d > bd) { bd = d; best = s; } } m.flee = best; m.fleeAt = m.t; } gx = m.flee.x; gz = m.flee.z; }
  else if (w.parcel && hyp(w.parcel.x - b.x, w.parcel.z - b.z) < 5.5) { gx = w.parcel.x; gz = w.parcel.z; }
  else if (k.s === 'floor' && w.chokeCd <= 0 && hyp(k.x - b.x, k.z - b.z) / R.bot < hyp(k.x - p.x, k.z - p.z) / R.run + 0.15 && hyp(k.x - b.x, k.z - b.z) < 5 + 3 * m.skill) { gx = k.x; gz = k.z; }
  else if (k.s === 'held') { const f = dist > 3 ? 0.5 : 1; const lx = p.x + p.vx * 0.3, lz = p.z + p.vz * 0.3; if (dist > 3.2) { const c = Math.min(1, 1.9 / (pd || 1)); gx = D.x + (p.x - D.x) * c * f; gz = D.z + (p.z - D.z) * c * f; if (!free('robot', gx, gz)) { gx = lx; gz = lz; } } else { gx = lx; gz = lz; } }
  else if (dist < 2.6 + m.skill * 1.6 || p.knock) { gx = p.x + p.vx * 0.25; gz = p.z + p.vz * 0.25; }
  else { let it = null; if (!me.item) for (const o of w.items) if (hyp(o.x - b.x, o.z - b.z) < 3.5) it = o; if (it) { gx = it.x; gz = it.z; } else if (k.s === 'floor') { gx = (k.x + D.x) / 2; gz = (k.z + D.z) / 2; if (!free('robot', gx, gz)) { gx = MAP.guard.x; gz = MAP.guard.z; } } else { gx = MAP.guard.x + Math.sin(m.t * 0.9) * 1.2; gz = MAP.guard.z; } }
  const v = follow('robot', b, gx, gz, m); out.x = v.x; out.z = v.z;
  const vuln = p.stun <= 0 && p.inv <= 0.1; const los = sight('robot', b.x, b.z, p.x, p.z);
  // рывок: с упреждением, лучше в момент приземления
  if (!m.dock && vuln && los && b.cd <= 0 && dist < 2.9 && k.s !== 'bot') {
    const T = dist / R.dash; const land = p.ground ? 0 : (p.vy + Math.sqrt(p.vy * p.vy + 2 * R.grav * Math.max(0, p.y))) / R.grav; const ok = p.ground ? m.rnd() < 0.02 + 0.07 * m.skill : land > T * 0.7 && land < T + 0.1 && m.rnd() < 0.15 + 0.6 * m.skill; if (ok) { const n = 0.32 * (1 - m.skill) * (m.rnd() - 0.5) * 2, lx = p.x + p.vx * T * (0.4 + 0.6 * m.skill) - b.x, lz = p.z + p.vz * T * (0.4 + 0.6 * m.skill) - b.z, l = hyp(lx, lz) || 1; const c = Math.cos(n), s = Math.sin(n); out.x = (lx * c - lz * s) / l; out.z = (lx * s + lz * c) / l; out.a = true; }
  }
  // уйти из-под прыжка
  if (!p.ground && dist < 1.5 && p.vy < 1.5 && b.dash <= 0 && m.rnd() < 0.35 + 0.6 * m.skill) { const nx = (p.x - b.x) / dist, nz = (p.z - b.z) / dist; out.x = -nz * m.side * 0.9 - nx * 0.4; out.z = nx * m.side * 0.9 - nz * 0.4; } else if (m.rnd() < 0.01) m.side *= -1;
  if (me.item) {
    if (me.item === 'slipper') { const dot = ((p.x - b.x) * b.fx + (p.z - b.z) * b.fz) / dist; if (vuln && los && dist < 5.5 && dot > 0.75 && p.ground && m.rnd() < 0.03 + 0.05 * m.skill) out.b = true; }
    else if (me.item === 'tea') { if (k.s === 'held' || (dist < 4 && dist > 1.5)) out.b = m.rnd() < 0.05; }
    else if (me.item === 'smoke') { if (dist < 1.4 && k.s === 'held') out.b = true; }
    else if (me.item === 'soap') { if (hyp(b.x - D.x, b.z - D.z) < 1.3 && !w.spots.some(s => s.k === 'soap' && hyp(s.x - D.x, s.z - D.z) < 1)) out.b = true; }
  }
  return out;
}
