// Правила боя. Состояние целиком считается из журнала попаданий, отсортированного по общему времени:
// у всех телефонов журнал одинаковый, поэтому и счёт одинаковый. Кто выстрелил раньше, тот и попал, связь на это не влияет.
import { ORDER, GUNS } from './guns.js';
import { gear, deal, armor, PAY, CAP, WIN, LOSE } from './shop.js';
export const HP = 100, RESP = 4000, PROT = 2500, CALM = 6000, HEAL = 14, PER = 2; // PER — вылетов на ствол в «Гонке»
/** журнал: события {i, t, f, k, d, p, w, x} — номер, время, кто, в кого, урон, что случилось (см. P), чем или что, числа.
    p: 0 тело, 1 голова, 2 рука или нога, 3 взрыв хаешки, 4 закупка (w — товар, с минусом — возврат), 5 бросок гранаты, 6 готов, 7 игрок k вышел */
export class Log {
  constructor(cfg) { this.cfg = cfg; this.L = []; this.by = cfg.pl.map(() => new Map()); this.v = 0; }
  add(e) { const m = this.by[e.f]; if (!m || m.has(e.i)) return false; m.set(e.i, e); let j = this.L.length; while (j > 0 && later(this.L[j - 1], e)) j--; this.L.splice(j, 0, e); this.v++; return true; }
  /** сколько событий подряд есть от игрока f */
  have(f) { const m = this.by[f]; let n = 0; while (m && m.has(n + 1)) n++; return n; }
  from(f, a) { const o = []; for (const [i, e] of this.by[f]) if (i > a) o.push(e); return o.sort((x, y) => x.i - y.i); }
  state(t) { if (this.c && this.cv === this.v && (this.ct === t || (this.c.nx && t > this.ct && t < this.c.nx))) return this.c; /* между событиями в раундах ничего не меняется */ this.cv = this.v; this.ct = t; return this.c = this.cfg.mode === 'cs' ? rounds(this.L, this.cfg, t) : replay(this.L, this.cfg, t); }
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
    e.r = 0; if (over || e.t > T || e.p > 2) continue; if (e.t < cfg.T0) continue; if (e.t >= end) { const w = lead(); if (w >= 0) { over = { t: end, w }; continue; } } const a = P[e.f], b = P[e.k]; if (!a || !b || a === b) continue; step(a, e.t); step(b, e.t); if (a.dead || b.dead) continue; a.prot = Math.min(a.prot, e.t); if (e.t < b.prot) { e.r = 3; feed.push({ s: 1, t: e.t, f: e.f, k: e.k, e }); continue; } e.r = 1;
    const h = heal(b, e.t), d = Math.min(h, e.d); b.hp = h - e.d; b.last = e.t; a.dmg += d; b.got += d; a.hits++; if (e.p === 1) a.heads++; b.by = e.f;
    if (b.hp <= .5) { e.r = 2; b.hp = 0; b.dead = true; b.until = e.t + RESP; b.deaths++; b.streak = 0; a.kills++; a.streak++; a.best = Math.max(a.best, a.streak); feed.push({ t: e.t, f: e.f, k: e.k, w: e.w, p: e.p, n: a.streak, e }); if ((lim && a.kills >= lim) || e.t >= end) over = { t: e.t, w: e.f }; }
  }
  if (!over && T >= end) { const w = lead(); if (w >= 0) over = { t: end, w }; } const Tn = over ? Math.min(T, over.t) : T; const now = P.map(p => { step(p, Tn); return Math.round(heal(p, Tn)); }); return { P, hp: now, feed, over, gold: !over && T >= end, prot: P.map(p => !p.dead && Tn < p.prot) };
}
/* ---------- раунды: закупка, бой до последнего, деньги ---------- */
export const END = 5000, RDY = 3000; // пауза после раунда; за сколько начинаем, когда все готовы
/** то же, что replay, но раундами. R: n — номер, ph — 'pre' | 'buy' | 'live' | 'end', t0 закупка, t1 бой, t2 время вышло, te конец, w победитель (−1 ничья), why — 'kill' | 'time' | 'left' */
export function rounds(L, cfg, T) {
  const BUY = cfg.buy || 25000, RT = cfg.rt || 120000, lim = cfg.lim || 8, P = cfg.pl.map(() => ({ hp: HP, dead: false, out: false, wins: 0, ls: 0, rd: false, add: 0, g: gear(), kills: 0, deaths: 0, dmg: 0, got: 0, heads: 0, streak: 0, best: 0, hits: 0, by: -1, until: Infinity })), feed = []; let over = null; const R = { n: 1, t0: cfg.T0, t1: cfg.T0 + BUY, t2: cfg.T0 + BUY + RT, te: null, w: -1, why: '' };
  const pay = (p, m) => { const k = Math.min(CAP - p.g.m, m); p.g.m += k; p.add += k; }, end = (t, w, why) => { R.te = t; R.w = w; R.why = why; P.forEach((p, i) => { if (p.out) return; if (i === w) { p.wins++; p.ls = 0; pay(p, WIN); } else { pay(p, LOSE[Math.min(p.ls, LOSE.length - 1)]); p.ls++; } }); if (w >= 0 && P[w].wins >= lim) over = { t, w }; };
  const alive = () => P.reduce((a, p, i) => { if (!p.dead) a.push(i); return a; }, []);
  /** довести раунд до времени t: вышло время, началась следующая закупка */
  const adv = t => { while (!over) { if (R.te === null) { if (t < R.t2) return; let w = -1, h = 0; for (const i of alive()) { const q = Math.round(P[i].hp); if (q > h) { h = q; w = i; } else if (q === h) w = -1; } end(R.t2, w, 'time'); } else { const s = R.te + END; if (t < s) return; R.n++; R.t0 = s; R.t1 = s + BUY; R.t2 = R.t1 + RT; R.te = null; R.w = -1; R.why = ''; for (const p of P) { if (p.dead) p.g = gear(p.g.m); p.g.log = []; p.dead = p.out; p.hp = p.out ? 0 : HP; p.rd = false; p.add = 0; p.by = -1; p.streak = 0; } } } };
  let nx = Infinity; for (const e of L) {
    e.r = 0; if (e.t > T) { nx = Math.min(nx, e.t); continue; } if (e.t < cfg.T0) continue; adv(e.t); if (over) continue; const a = P[e.f], b = P[e.k], buying = R.te === null && e.t < R.t1, live = R.te === null && e.t >= R.t1; if (!a) continue;
    if (e.p === 7) { if (!b || b.out) continue; b.out = true; const was = b.dead; b.dead = true; b.hp = 0; e.r = 1; const A = alive(); if (!was && R.te === null && A.length === 1) end(e.t, A[0], 'left'); continue; }
    if (a.out) continue; if (e.p === 4) { if (buying) e.r = deal(a.g, e.w) ? 1 : 0; continue; } if (e.p === 6) { if (buying && !a.rd) { a.rd = true; e.r = 1; if (P.every(p => p.out || p.rd) && e.t + RDY < R.t1) { R.t1 = e.t + RDY; R.t2 = R.t1 + RT; } } continue; }
    if (!live) continue; if (e.p === 5) { if (!a.dead && a.g[e.w] > 0) { a.g[e.w]--; e.r = 1; } continue; } if (!b || a === b || b.dead || (a.dead && e.p !== 3)) continue; const g = e.p === 3 ? .57 : (GUNS[e.w] || GUNS.berkut).pen, d = armor(b.g, e.d, e.p, g), v = e.v = Math.min(b.hp, d); e.a = d < e.d; e.r = 1; b.hp -= d; a.dmg += v; b.got += v; a.hits++; if (e.p === 1) a.heads++; b.by = e.f;
    if (b.hp <= .5) { e.r = 2; b.hp = 0; b.dead = true; b.at = e.t; b.deaths++; a.kills++; a.streak++; a.best = Math.max(a.best, a.streak); pay(a, PAY[e.w] || 300); feed.push({ t: e.t, f: e.f, k: e.k, w: e.w, p: e.p, n: a.streak, e }); const A = alive(); if (A.length <= 1) end(e.t, A.length ? A[0] : e.f, 'kill'); }
  }
  adv(T); R.ph = T < cfg.T0 ? 'pre' : R.te !== null ? 'end' : T < R.t1 ? 'buy' : 'live'; if (!over) nx = Math.min(nx, { pre: cfg.T0, buy: R.t1, live: R.t2, end: R.te + END }[R.ph]); return { nx, P, hp: P.map(p => Math.max(0, Math.round(p.hp))), feed, over, gold: false, prot: P.map(() => false), R };
}
