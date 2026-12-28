// Правила «Зомби»: общий для всех телефонов расчёт волн. Время идёт тиками по 50 мс, решает только журнал событий,
// поэтому на всех телефонах одни и те же зомби в одних и тех же местах. Опоздало чужое попадание — откатываемся к снимку и считаем заново.
// Синус и косинус свои: встроенные в разных браузерах расходятся в последнем знаке, а тут всё должно совпасть до бита.
import { Log } from './rules.js';
import { gear, deal, CAP } from './shop.js';
export const DT = 50, RISE = 38, BLEED = 600, PI = 3.141592653589793;
/** hp, v — м/с, dmg, cd и wind — тики между ударами и замах, pay, rc — откуда достаёт, sc — рост, hw и hh — полуширина и рост для попаданий */
export const ZK = {
  hodok: { n: 'Ходок', hp: 70, v: .50, dmg: 11, cd: 30, wind: 13, pay: 100, rc: 1.25, sc: 1 },
  begun: { n: 'Бегун', hp: 46, v: 1.12, dmg: 8, cd: 22, wind: 9, pay: 130, rc: 1.20, sc: .94 },
  tolstyak: { n: 'Толстяк', hp: 230, v: .36, dmg: 20, cd: 40, wind: 17, pay: 250, rc: 1.42, sc: 1.10 },
  gromila: { n: 'Громила', hp: 950, v: .34, dmg: 26, cd: 62, wind: 24, pay: 1500, rc: 1.75, sc: 1.5 },
};
const sin_ = x => { if (x > PI / 2) x = PI - x; else if (x < -PI / 2) x = -PI - x; const q = x * x; return x * (1 - q / 6 * (1 - q / 20 * (1 - q / 42 * (1 - q / 72 * (1 - q / 110))))); };
export const norm = a => { while (a > PI) a -= 2 * PI; while (a <= -PI) a += 2 * PI; return a; };
export const sn = a => sin_(norm(a)), cs = a => sin_(norm(a + PI / 2));
const rng = s => { let a = s | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
/** откуда лезут: близко, подальше, издалека — во сколько раз дальше обычной комнаты */
export const FAR = [1, 1.65, 2.5], far = c => FAR[c.rm === undefined ? 1 : c.rm] || FAR[1];
const LV = [.6, .86, 1.2];
/** во сколько раз больше зомби на столько игроков */
const crowd = n => n < 2 ? .8 : .45 + .4 * n;
export const swarmy = (w, r) => w === 3 || w > 3 && w % 5 !== 0 && r < .55;
/** состав волны w: очередь {g — пауза перед ним в тиках, kind, a, r, sw — из роя} */
export function plan(w, np, seed, d = 1) {
  const R = rng(seed + Math.imul(w, 7919)), cf = crowd(np), Q = [], arc = w === 1 ? .85 : w === 2 ? 1.5 : PI, r01 = R(), rr = (a, b) => a + (b - a) * R();
  if (w % 5 === 0) { Q.push({ g: 30, kind: 'gromila', a: rr(-.3, .3), r: 4.1 * d }); return Q; }
  const N = Math.min(30, Math.round((2.6 + w * 1.6) * cf)), pr = Math.min(.42, .13 * (w - 1)), pf = w < 3 ? 0 : Math.min(.22, .05 * (w - 1)), gap = Math.max(14, 64 - w * 3.2) / cf, sw = swarmy(w, r01), at = Math.floor(N * .5); let a = rr(-arc, arc);
  for (let i = 0; i < N; i++) {
    if (sw && i === at) { const M = Math.min(16, Math.round((4.5 + w * .5) * cf)), s = rr(0, 6.28); for (let j = 0; j < M; j++) Q.push({ g: j ? 1 : 55, kind: R() < pr * .7 ? 'begun' : 'hodok', a: norm(s + j / M * 2 * PI + rr(-.16, .16)), r: rr(2.8, 3.8) * d, sw: 1 }); }
    const k = R(), kind = k < pr ? 'begun' : k < pr + pf ? 'tolstyak' : 'hodok'; a = R() < .35 ? norm(a + rr(-.5, .5)) : rr(-arc, arc); if (a > arc || a < -arc) a = rr(-arc, arc); Q.push({ g: Math.round(gap * rr(.6, 1.4)), kind, a, r: rr(2.9, 4.5) * d });
  } const nw = { 2: 'begun', 4: 'tolstyak' }[w]; if (nw && !Q.some(q => q.kind === nw)) Q[2].kind = nw; /* о новеньком объявляем заранее, значит, он должен прийти */ return Q;
}
const fresh = (cfg, i) => ({ hp: 100, lh: -999, down: false, dn: 0, out: false, left: false, rd: false, sy: false, iv: 0, life: cfg.pl.length === 1 ? 1 : 0, g: gear(), kills: 0, heads: 0, dmg: 0, hits: 0, saves: 0, downs: 0, by: '' });
const copy = S => ({ ...S, P: S.P.map(p => ({ ...p, g: { ...p.g, log: p.g.log.slice() } })), Z: S.Z.map(z => ({ ...z })), Q: S.Q.slice(), E: S.E.slice(), C: S.C.slice(), K: S.K.slice(), X: S.X.slice(), over: S.over });
export class Horde extends Log {
  constructor(cfg) { super(cfg); this.B1 = Math.round((cfg.buy || 25000) / DT); this.reset(); this.nd = []; }
  reset() { const np = this.cfg.pl.length; this.S = { n: 0, ph: np > 1 ? 'sync' : 'buy', te: np > 1 ? 1800 : this.B1, wave: 0, id: 1, P: this.cfg.pl.map((_, i) => fresh(this.cfg, i)), Z: [], Q: [], qn: 0, E: [], C: [], K: [], X: [], sw: -999, bs: 0, over: null }; this.li = 0; this.sn = [copy(this.S)]; }
  tk(t) { return Math.max(0, Math.floor((t - this.cfg.T0) / DT)); }
  add(e) { if (!super.add(e)) return false; if (e.p === 5) this.nd.push(e); const j = this.tk(e.t); if (j < this.S.n) this.back(j); return true; }
  /** откат к последнему снимку не позже тика j */
  back(j) { while (this.sn.length > 1 && this.sn[this.sn.length - 1].n > j) this.sn.pop(); this.S = copy(this.sn[this.sn.length - 1]); const L = this.L; let i = L.length; while (i > 0 && this.tk(L[i - 1].t) >= this.S.n) i--; this.li = i; }
  state(T) { const n = this.tk(T); if (T < this.cfg.T0) return this.S; if (n < this.S.n - 6) this.back(n); while (this.S.n < n) { if (this.S.n % 20 === 0 && this.sn[this.sn.length - 1].n < this.S.n) { this.sn.push(copy(this.S)); if (this.sn.length > 14) for (let i = 1; i < this.sn.length - 12; i++) if (this.sn[i].n % 600) { this.sn.splice(i, 1); break; } } this.step(); } return this.S; }
  /** сколько здоровья будет у зомби после моих ещё не посчитанных попаданий */
  left(z) { let h = z.hp; for (let i = this.L.length - 1; i >= 0; i--) { const e = this.L[i]; if (this.tk(e.t) < this.S.n) break; if (e.p <= 2 && e.k === z.id) h -= e.d; } return h; }
  /* ---------- один тик ---------- */
  step() {
    const S = this.S, n = S.n, L = this.L, P = S.P; while (this.li < L.length && this.tk(L[this.li].t) <= n) this.event(L[this.li++], S, n); S.n = n + 1; if (S.over) return; const on = p => !p.left && !p.out;
    if (S.ph === 'sync') { if (P.every(p => p.left || p.sy)) S.te = Math.min(S.te, n + 14); if (n >= S.te) { S.ph = 'buy'; S.te = n + this.B1; } return; }
    if (S.ph === 'buy') { if (P.every(p => p.left || p.rd)) S.te = Math.min(S.te, n + 24); if (n >= S.te) { S.ph = 'live'; S.wave++; S.Q = plan(S.wave, P.filter(p => !p.left).length || 1, this.cfg.seed, far(this.cfg)); S.qn = n + 12; S.bs = n; for (const p of P) { p.g.log = []; p.rd = false; } } }
    else if (S.ph === 'end') { if (n >= S.te) { S.ph = 'buy'; S.te = n + Math.min(this.B1, 400); for (const p of P) { p.g.log = []; p.rd = false; if (p.out && !p.left) { p.out = p.down = false; p.hp = 60; p.g.arm = 0; p.lh = n; } } } }
    else this.fight(S, n);
    for (const p of P) { if (!on(p)) continue; if (p.down) { if (n - p.dn >= BLEED) { p.out = true; } } else if (p.hp < 50 && n - p.lh > 110) p.hp = Math.min(50, p.hp + .4); }
    if (S.X.length && n - S.X[0].n > 60) S.X.shift(); while (S.K.length && n - S.K[0].n > 80) S.K.shift();
  }
  fight(S, n) {
    const P = S.P, np = P.filter(p => !p.left).length || 1, cf = crowd(np), lv = LV[this.cfg.lv === undefined ? 1 : this.cfg.lv] || 1, w = S.wave;
    // кто следующий вылезает
    while (S.Q.length) { const q = S.Q[0]; if (S.qn === 0) S.qn = n + q.g; if (q.sw && S.sw < 0 || q.sw && n - S.sw > 900) { S.sw = n; S.qn = n + 55; } if (n < S.qn || !q.sw && S.Z.length >= Math.min(18, 3 + w + 2 * np + (this.cfg.rm === 2 ? 2 : 0))) break; S.Q.shift(); S.qn = S.Q.length ? n + S.Q[0].g : 0; this.spawn(S, n, q, w, cf, lv); if (S.Q.length && S.Q[0].g > 0) break; }
    const boss = S.Z.find(z => z.kind === 'gromila'); if (boss && n - S.bs > 130 && !S.Q.length) { S.bs = n; const R = rng(this.cfg.seed + n), k = Math.min(4, Math.round(1.4 * cf)); if (S.Z.length < 4 + 2 * np) for (let i = 0; i < k; i++) this.spawn(S, n, { kind: R() < .35 ? 'begun' : 'hodok', a: norm(R() * 6.28), r: (2.9 + R() * 1.4) * far(this.cfg) }, w, cf, lv); }
    // взрывы, дым, вспышки
    for (let i = S.E.length - 1; i >= 0; i--) { const e = S.E[i]; if (e.n > n) continue; S.E.splice(i, 1); if (e.k === 'sm') { S.C.push({ x: e.x, z: e.z, n1: n + 240 }); continue; } for (const z of S.Z.slice()) { const dx = -sn(z.a) * z.r - e.x, dz = -cs(z.a) * z.r - e.z, d = Math.sqrt(dx * dx + dz * dz); if (e.k === 'fl') { if (d < 7) { z.st = Math.max(z.st, n + (z.kind === 'gromila' ? 44 : 76)); z.at = 0; } } else { const Rm = e.k === 'he' ? 2.5 : 1.7; if (d > Rm) continue; const m = Math.round((e.k === 'he' ? 190 : 110) * (1 - .7 * d / Rm)); z.st = Math.max(z.st, n + (z.kind === 'gromila' ? 0 : 12)); if (z.kind !== 'gromila') { z.at = 0; z.r += .35 * (1 - d / Rm); } this.harm(S, n, z, m, e.f, 3, e.k); } } }
    while (S.C.length && S.C[0].n1 <= n) S.C.shift();
    // ходьба и удары
    const up = i => P[i] && !P[i].left && !P[i].out && !P[i].down; for (const z of S.Z) {
      const K = ZK[z.kind]; z.pa = z.a; z.pr = z.r; if (n < z.b + RISE || n < z.st) continue; if (!up(z.tg)) { let k = -1; for (let j = 1; j <= P.length; j++) if (up((z.tg + j) % P.length)) { k = (z.tg + j) % P.length; break; } if (k < 0) continue; z.tg = k; z.at = 0; }
      let v = K.v * z.vk * .05 * (z.r > 3 ? 1 + Math.min(1.3, (z.r - 3) * .22) : 1), fog = false; /* издалека идут бодрее, вблизи как обычно */ for (const c of S.C) { const dx = -sn(z.a) * z.r - c.x, dz = -cs(z.a) * z.r - c.z; if (dx * dx + dz * dz < 2.6) fog = true; } if (fog) { v *= .3; z.at = 0; } if (n < z.sl) v *= .5;
      if (z.r > K.rc) { z.r = Math.max(K.rc, z.r - v); if (z.kind === 'begun' && z.r > 1.6) { const u = (n + z.id * 17) % 40; z.a = norm(z.a + (u < 20 ? 1 : -1) * .012 * (z.r > 3 ? 3 / z.r : 1)); } } else if (!fog) { if (!z.at) { if (n >= z.cd) z.at = n + K.wind; } else if (n >= z.at) { z.at = 0; z.hn = n; z.cd = n + K.cd; if (z.kind === 'gromila') P.forEach((p, i) => up(i) && this.hurt(S, n, p, i === z.tg ? K.dmg : K.dmg * .5, z)); else this.hurt(S, n, P[z.tg], K.dmg * Math.min(1.6, .62 + .08 * w) * (lv > 1 ? 1.2 : lv < 1 ? .75 : 1), z); } }
    }
    for (let i = 0; i < S.Z.length; i++) for (let j = i + 1; j < S.Z.length; j++) { const a = S.Z[i], b = S.Z[j], dr = a.r - b.r; if (dr > .7 || dr < -.7 || n < a.b + RISE || n < b.b + RISE) continue; const d = norm(a.a - b.a), g = (a.kind === 'gromila' || b.kind === 'gromila' ? 1.1 : .62) / Math.min(a.r, b.r); if (d < g && d > -g) { const s = (d >= 0 ? 1 : -1) * .010; a.a = norm(a.a + s); b.a = norm(b.a - s); } }
    if (P.every(p => p.left || p.out || p.down)) { const p = P[0]; if (P.length === 1 && p.life > 0 && !p.left) { if (n - p.dn >= 50) { p.life = 0; p.down = false; p.hp = 60; p.lh = n; p.iv = n + 50; for (const z of S.Z) if (z.kind !== 'gromila') { z.st = n + 50; z.at = 0; z.r += .5; } } } else { S.over = { n, w: -1, by: p.by }; return; } }
    if (!S.Z.length && !S.Q.length && !S.E.length) { S.ph = 'end'; S.te = n + 64; for (const p of P) { if (p.left) continue; if (p.down && !p.out) { p.down = false; p.hp = 50; } if (!p.out) p.hp = Math.min(100, p.hp + 25); this.pay(p, bonus(w)); } }
  }
  spawn(S, n, q, w, cf, lv) { const K = ZK[q.kind], id = S.id++, R = rng(this.cfg.seed + id * 131), g = q.kind === 'gromila', hp = Math.round(K.hp * lv * (g ? cf * (1 + .4 * (w / 5 - 1)) : Math.min(2.2, 1 + .06 * (w - 1)) * (q.sw ? .75 : 1))), A = []; S.P.forEach((p, i) => { if (!p.left && !p.out && !p.down) A.push(i); }); S.Z.push({ id, kind: q.kind, a: q.a, r: q.r, pa: q.a, pr: q.r, hp, max: hp, b: n, st: 0, sl: 0, at: 0, cd: 0, hn: -99, tg: A.length ? A[id % A.length] : 0, vk: .88 + .24 * R() + Math.min(.35, .02 * w), sc: K.sc * (g ? 1 : .95 + .1 * R()), sw: q.sw || 0 }); }
  pay(p, m) { p.g.m = Math.min(CAP, p.g.m + m); }
  hurt(S, n, p, d, z) { if (n < p.iv) return; const g = p.g; if (g.arm > 0) { const h = d * .55; g.arm = Math.max(0, g.arm - (d - h) * .8); if (g.arm < 1) g.arm = 0; d = h; } p.hp -= d; p.lh = n; p.by = ZK[z.kind].n; if (p.hp <= .5) { p.hp = 0; p.down = true; p.dn = n; p.downs++; } }
  /** урон зомби. p — куда: 0 тело, 1 голова, 2 рука или нога, 3 взрыв. Отдаёт 1 попал, 2 свалил */
  harm(S, n, z, d, f, p, w) {
    const a = S.P[f], v = Math.min(z.hp, d); z.hp -= d; if (a) { a.dmg += v; if (p === 1) a.heads++; } if (p === 3) S.X.push({ n, f, id: z.id, d, k: z.hp <= 0 ? 1 : 0, a: z.a, r: z.r, kind: z.kind }); if (z.hp > 0) { if (w === 'knife' && z.kind !== 'gromila' && n >= z.b + RISE) { z.st = Math.max(z.st, n + 9); z.at = 0; z.cd = n + 16; z.r += .4; } /* нож отталкивает */ z.sl = n + 5; const big = d >= z.max * .28 || p === 1 && d >= z.max * .2; if (z.kind === 'gromila') { if (z.at && p === 1 && d >= 40) { z.at = 0; z.cd = n + 20; z.st = n + 10; } } else if (big) { z.st = Math.max(z.st, n + 7); if (z.at) { z.at = 0; z.cd = n + 12; } if (n >= z.b + RISE) z.r += .14; } return 1; }
    S.Z.splice(S.Z.indexOf(z), 1); S.K.push({ n, id: z.id, f, p, w }); const m = ZK[z.kind].pay + (p === 1 ? 25 : 0) + (w === 'knife' ? 50 : 0); if (a) { a.kills++; } S.P.forEach((q, i) => { if (!q.left) this.pay(q, i === f || z.kind === 'gromila' ? m : Math.round(m * .06) * 5); }); if (z.kind === 'tolstyak') S.E.push({ k: 'pop', n: n + 2, x: -sn(z.a) * z.r, z: -cs(z.a) * z.r, f }); return 2;
  }
  event(e, S, n) {
    e.r = 0; if (S.over) return; const a = S.P[e.f], b = S.P[e.k]; if (!a) return; if (e.p === 7) { if (b && !b.left) { b.left = true; e.r = 1; } return; } if (a.left) return; const ok = !a.down && !a.out;
    switch (e.p) {
      case 8: a.sy = true; e.r = 1; return; case 6: if (S.ph === 'buy') { a.rd = true; e.r = 1; } return; case 4: if (S.ph === 'buy') e.r = deal(a.g, e.w) ? 1 : 0; return;
      case 9: if (ok && a.g.med > 0 && a.hp < 100) { a.g.med--; a.hp = Math.min(100, a.hp + 60); e.r = 1; } return;
      case 10: if (ok && b && b.down && !b.out && !b.left) { b.down = false; b.hp = 50; b.lh = n; b.iv = n + 40; a.saves++; this.pay(a, 100); e.r = 1; } return;
      case 5: if (ok && S.ph === 'live' && a.g[e.w] > 0 && e.x) { a.g[e.w]--; e.r = 1; S.E.push({ k: e.w, n: n + Math.round({ he: 1500, fl: 1350, sm: 1200 }[e.w] / DT), x: e.x[0], z: e.x[2], f: e.f }); } return;
      case 0: case 1: case 2: { if (!ok || S.ph !== 'live') return; const z = S.Z.find(q => q.id === e.k); if (!z) return; a.hits++; e.r = this.harm(S, n, z, e.d, e.f, e.p, e.w); }
    }
  }
  /** короткая подпись состояния: по ней проверяю, что телефоны не разошлись */
  hash() { const S = this.S; return JSON.stringify([S.n, S.ph, S.wave, S.P.map(p => [p.hp, p.g.m, p.kills, p.down, p.out]), S.Z.map(z => [z.id, z.a, z.r, z.hp, z.tg]), S.over]); }
}
export const bonus = w => 300 + 50 * Math.min(12, w);
