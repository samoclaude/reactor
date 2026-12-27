// Правила боя. Состояние целиком считается из журнала попаданий, отсортированного по общему времени:
// у всех телефонов журнал одинаковый, поэтому и счёт одинаковый. Кто выстрелил раньше, тот и попал, связь на это не влияет.
import { ORDER } from './guns.js';
export const HP = 100, RESP = 4000, PROT = 2500, CALM = 6000, HEAL = 14, PER = 2; // PER — вылетов на ствол в «Гонке»
/** журнал: события {i, t, f, k, d, p, w} — номер, время, кто, в кого, урон, куда (0 тело, 1 голова, 2 рука или нога), чем */
export class Log {
  constructor(cfg) { this.cfg = cfg; this.L = []; this.by = cfg.pl.map(() => new Map()); this.v = 0; }
  add(e) { const m = this.by[e.f]; if (!m || m.has(e.i)) return false; m.set(e.i, e); let j = this.L.length; while (j > 0 && later(this.L[j - 1], e)) j--; this.L.splice(j, 0, e); this.v++; return true; }
  /** сколько событий подряд есть от игрока f */
  have(f) { const m = this.by[f]; let n = 0; while (m && m.has(n + 1)) n++; return n; }
  from(f, a) { const o = []; for (const [i, e] of this.by[f]) if (i > a) o.push(e); return o.sort((x, y) => x.i - y.i); }
  state(t) { if (this.c && this.cv === this.v && this.ct === t) return this.c; this.cv = this.v; this.ct = t; return this.c = replay(this.L, this.cfg, t); }
}
const later = (a, b) => a.t > b.t || (a.t === b.t && (a.f > b.f || (a.f === b.f && a.i > b.i)));
export const need = c => c.mode === 'race' ? ORDER.length * PER : c.lim;
export const raceGun = k => ORDER_RACE[Math.min(ORDER.length - 1, Math.floor(k / PER))];
export const ORDER_RACE = ['osa', 'bars', 'tulpar', 'berkut', 'sunkar'];
/** проигрывает журнал до времени T; у каждого события ставит r: 0 не засчитано, 1 попал, 2 выбил, 3 щит */
export function replay(L, cfg, T) {
  const P = cfg.pl.map(() => ({ hp: HP, last: -1e9, dead: false, until: 0, prot: cfg.T0 + PROT, kills: 0, deaths: 0, dmg: 0, got: 0, heads: 0, streak: 0, best: 0, hits: 0, by: -1 })), feed = []; let over = null; const lim = need(cfg), end = cfg.dur ? cfg.T0 + cfg.dur : Infinity;
  const step = (p, t) => { if (p.dead && t >= p.until) { p.dead = false; p.hp = HP; p.prot = p.until + PROT; p.last = -1e9; } }, heal = (p, t) => p.dead ? 0 : Math.min(HP, p.hp + Math.max(0, (t - p.last - CALM) / 1000) * HEAL); const lead = () => { let b = -1, n = -1, tie = false; P.forEach((p, i) => { if (p.kills > n) { n = p.kills; b = i; tie = false; } else if (p.kills === n) tie = true; }); return tie ? -1 : b; };
  for (const e of L) {
    e.r = 0; if (over || e.t > T) continue; if (e.t < cfg.T0) continue; if (e.t >= end) { const w = lead(); if (w >= 0) { over = { t: end, w }; continue; } } const a = P[e.f], b = P[e.k]; if (!a || !b || a === b) continue; step(a, e.t); step(b, e.t); if (a.dead || b.dead) continue; a.prot = Math.min(a.prot, e.t); if (e.t < b.prot) { e.r = 3; feed.push({ s: 1, t: e.t, f: e.f, k: e.k, e }); continue; } e.r = 1;
    const h = heal(b, e.t), d = Math.min(h, e.d); b.hp = h - e.d; b.last = e.t; a.dmg += d; b.got += d; a.hits++; if (e.p === 1) a.heads++; b.by = e.f;
    if (b.hp <= .5) { e.r = 2; b.hp = 0; b.dead = true; b.until = e.t + RESP; b.deaths++; b.streak = 0; a.kills++; a.streak++; a.best = Math.max(a.best, a.streak); feed.push({ t: e.t, f: e.f, k: e.k, w: e.w, p: e.p, n: a.streak, e }); if ((lim && a.kills >= lim) || e.t >= end) over = { t: e.t, w: e.f }; }
  }
  if (!over && T >= end) { const w = lead(); if (w >= 0) over = { t: end, w }; } const Tn = over ? Math.min(T, over.t) : T; const now = P.map(p => { step(p, Tn); return Math.round(heal(p, Tn)); }); return { P, hp: now, feed, over, gold: !over && T >= end, prot: P.map(p => !p.dead && Tn < p.prot) };
}
