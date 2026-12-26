// Гора собирается из участков. Каждый участок придуман руками и проверен (test/solve.mjs), порядок каждый раз новый.
// Внутри участка (0,0) — середина стартовой площадки с флажком, x — вперёд, y — вверх. ex, ey — где начнётся следующий.
import { K, rng, wrap } from './sim.js';
export const ZONES = [
  { id: 'sad', name: 'Яблоневый сад', m: 'grass', pick: 3 }, { id: 'les', name: 'Еловый лес', m: 'moss', pick: 4 }, { id: 'kan', name: 'Канатка', m: 'rock', pick: 4 },
  { id: 'led', name: 'Ледник', m: 'snow', pick: 4 }, { id: 'neb', name: 'Над облаками', m: 'night', pick: 4 },
];
/* b: P площадка, S стена с верхом, C трухлявая, M ездит, H стог, G зацеп, A яблоко, PL кнопка, BR выезжает от кнопки, SAW качели, RAM баран, IC сосулька, W ветер, E беркут */
export const CHUNKS = [
  /* ---- сад ---- */
  { id: '1a', z: 0, n: 'Подсади', first: 1, ex: 18, ey: 5.2, b: b => { b.P(4.4, .9, 2.4); b.A(4.4, 2); b.P(7.3, 1.9, 2.2); b.A(7.3, 3); b.P(10.4, 1.9, 3); b.S(13.9, 4.3, 3.6, 4.4); b.A(13.4, 5.3); b.A(14.6, 5.3); b.tip(10.4, 1.9, 'boost'); } },
  { id: '1b', z: 0, n: 'Стог и баран', ex: 20.7, ey: 6.9, b: b => { b.P(4.6, 1.1, 2.4); b.H(7.9, 1.3); b.A(7.9, 4.6); b.P(10.7, 3.9, 2.6); b.P(15.5, 4.5, 6); b.RAM(12.6, 18.4, 4.5); b.A(14.4, 5.6); b.A(16.8, 5.6); b.tip(15.5, 4.5, 'ram'); } },
  { id: '1c', z: 0, n: 'Мостик', ex: 20.6, ey: 5.9, b: b => { b.P(4.2, .8, 2.2); b.P(7.1, 1.6, 2.6); const a = b.PL(7.6, 1.6); b.P(13, 2.6, 2.6); const c = b.PL(12.2, 2.6); b.BR(10.05, 2.1, 2.2, [a, c], { ey: 0, ex: 0, hid: 1, w: 1 }); b.A(10.05, 3.2); b.S(16.4, 5, 3.2, 4.4); b.A(16.4, 6.1); b.tip(7.1, 1.6, 'plate'); } },
  { id: '1d', z: 0, n: 'Овраг', ex: 21.6, ey: 5.7, b: b => { b.P(4.5, .7, 2.4); b.G(7.9, 3.2); b.A(8.9, .2); b.A(10.2, 1.2); b.P(12.8, 1.1, 2.8); b.P(15.9, 2.3, 2.2); b.P(18, 4.7, 2.6); b.A(15.9, 5.9); b.tip(4.5, .7, 'swing'); } },
  /* ---- лес ---- */
  { id: '2a', z: 1, n: 'Гнилые доски', ex: 21, ey: 5.4, b: b => { b.C(4.2, .8, 1.6); b.C(6.8, 1.6, 1.6); b.A(6.8, 2.7); b.C(9.4, 2.4, 1.6); b.P(12.2, 3, 2.4); b.A(12.2, 6.5); b.C(15, 3.7, 1.5); b.C(17.4, 4.5, 1.5); b.A(16.2, 5.6); b.tip(0, 0, 'crack'); } },
  { id: '2b', z: 1, n: 'Качели', ex: 16.4, ey: 6.1, b: b => { b.SAW(5.7, .7, 5.4); b.P(5.2, 3.7, 2.8); b.A(3.4, 4.6); b.P(8.9, 4.3, 2.2); b.A(8.9, 5.4); b.P(12.1, 5.2, 2.2); b.tip(0, 0, 'saw'); } },
  { id: '2c', z: 1, n: 'Брёвна', ex: 20.2, ey: 6.5, b: b => { b.M(4.9, 1.6, 2.1, { ay: 1.4, per: 4.6 }); b.M(8.7, 3, 2.1, { ax: 1.6, per: 5.2 }); b.A(8.7, 4.4); b.P(12.6, 3.6, 2.2); b.M(15.8, 5, 2.1, { ay: 1.5, per: 5, ph: .3 }); b.A(15.8, 7.4); } },
  { id: '2d', z: 1, n: 'Скала', ex: 13, ey: 7.8, b: b => { b.P(4.2, .8, 2.6); b.G(6.5, 3.1); b.G(8, 4.9); b.G(6.4, 6.5); b.A(5, 5.4); b.A(9, 3.6); b.P(8.9, 7.1, 2.8); b.tip(4.2, .8, 'grip'); } },
  { id: '2e', z: 1, n: 'Баранья тропа', ex: 22, ey: 5.8, b: b => { b.P(4.2, 1, 2); b.P(9.8, 1.8, 7.4); b.RAM(6.2, 13.4, 1.8); b.A(7.6, 2.9); b.A(9.8, 2.9); b.A(12, 2.9); b.S(15.2, 4.2, 3, 3.6); b.C(18.2, 5, 1.6); } },
  /* ---- канатка ---- */
  { id: '3a', z: 2, n: 'Кабинки', ex: 25, ey: 6.4, b: b => { b.CAB(6.3, 1.2, { ax: 2.1, per: 6.2 }); b.CAB(12.9, 2.3, { ax: 2.5, per: 6.2, ph: .5 }); b.A(9.6, 3.6); b.P(17.8, 3, 2.4); b.CAB(21, 4.6, { ay: 1.5, per: 5.4 }); b.A(21, 7.6); b.tip(0, 0, 'cabin'); } },
  { id: '3b', z: 2, n: 'Лебёдка', ex: 17.8, ey: 7.6, b: b => { b.P(4.6, .9, 3); const a = b.PL(3.7, .9); b.P(10.4, 4.7, 2.8); const c = b.PL(11.2, 4.7); b.BR(7.4, .9, 2.2, [a, c], { ey: 3.9, up: 2.3, dn: 2 }); b.A(7.4, 6); b.S(13.8, 6.9, 2.8, 3.6); b.tip(4.6, .9, 'winch'); } },
  { id: '3c', z: 2, n: 'Ветродуй', ex: 19.8, ey: 5.4, b: b => { b.W(10, 17, -3, 8); b.P(4.6, .9, 1.7); b.P(7.4, 1.8, 1.6); b.A(7.4, 2.9); b.P(10.2, 2.7, 1.6); b.P(13, 3.6, 1.6); b.A(13, 4.7); b.P(15.8, 4.5, 1.7); b.tip(0, 0, 'wind'); } },
  { id: '3d', z: 2, n: 'Две кнопки', ex: 22.2, ey: 7, b: b => { b.P(4.4, 1, 2.4); const a = b.PL(5.2, 1); b.P(10.1, 2.4, 2.4); const c = b.PL(9.3, 2.4), d = b.PL(10.9, 2.4); b.BR(7.25, 1.8, 1.7, [a, c], { hid: 1 }); b.P(15.6, 3.8, 2.4); const e = b.PL(14.8, 3.8); b.BR(12.85, 3.2, 1.6, [d, e], { hid: 1 }); b.A(12.85, 4.4); b.P(18.4, 6.1, 2.4); b.A(18.4, 7.2); } },
  { id: '3e', z: 2, n: 'Маятник', ex: 23.6, ey: 5.2, b: b => { b.P(4, .5, 1.8); b.G(7.3, 3.1); b.A(9.6, -.2); b.P(12.1, 1.3, 2.4); b.G(15.2, 4); b.A(17.4, 1); b.P(19.8, 3, 2.4); b.tip(4, .5, 'swing'); } },
  /* ---- ледник ---- */
  { id: '4a', z: 3, n: 'Скользко', ex: 20.2, ey: 6.1, b: b => { b.P(4.6, .9, 3, 'ice'); b.P(8.7, 1.9, 2.6, 'ice'); b.IC(8.7, 6.4, 1.9); b.A(8.7, 3); b.P(12.5, 2.8, 3, 'ice'); b.IC(12, 7.2, 2.8); b.S(16.2, 5.2, 3.2, 4.4); b.A(16.2, 6.3); b.tip(0, 0, 'ice'); } },
  { id: '4b', z: 3, n: 'Сосульки', ex: 22, ey: 5.5, b: b => { b.P(8.6, .9, 9); for (const x of [5.4, 7.1, 8.8, 10.5, 12.2]) b.IC(x, 5.6, .9); b.A(6.2, 2); b.A(8, 2); b.A(9.7, 2); b.A(11.4, 2); b.P(15.3, 2.1, 2.4); b.P(18, 4.5, 2.6); } },
  { id: '4c', z: 3, n: 'Пурга', ex: 21.6, ey: 6.2, b: b => { b.W(11, 18, -3, 9); b.P(4.7, .8, 2.2); b.G(7.4, 3.2); b.P(10.2, 2.5, 2.2, 'ice'); b.A(8.9, 4.4); b.P(13.2, 3.5, 1.9); b.G(15.7, 5.9); b.P(18, 5.4, 1.9, 'ice'); } },
  { id: '4d', z: 3, n: 'Трещина', ex: 12.7, ey: 8, b: b => { b.P(4.6, .7, 3); b.IC(5.4, 10.6, .7); b.G(6.2, 3); b.G(4.6, 4.8); b.G(6.2, 6.5); b.A(7.6, 4.6); b.A(3.4, 6.6); b.P(8.7, 7.2, 2.6); } },
  { id: '4e', z: 3, n: 'Ломкий лёд', ex: 21.6, ey: 7.1, b: b => { b.C(4.2, .8, 1.7); b.C(6.8, 1.7, 1.6); b.A(6.8, 2.8); b.P(9.6, 2.5, 2.4); b.S(12.7, 4.9, 2.6, 4); b.A(12.7, 6); b.C(15.6, 5.7, 1.6); b.C(18.1, 6.4, 1.6); } },
  /* ---- над облаками ---- */
  { id: '5a', z: 4, n: 'Беркут', ex: 17.6, ey: 6.2, b: b => { b.E(-2, 9); b.P(4.6, 1, 2.4); b.P(7.9, 2, 2.2); b.A(7.9, 3.1); b.P(11.1, 3, 2.4); b.P(13.7, 5.3, 2.4); b.A(11.1, 6.4); b.tip(0, 0, 'eagle'); } },
  { id: '5b', z: 4, n: 'Острова', ex: 21, ey: 6, b: b => { b.M(5.2, 1.1, 2.1, { ay: 1.3, per: 4.4 }); b.G(8.4, 3.9); b.A(9.8, 2.2); b.P(11.7, 2.9, 2.2); b.M(15.2, 4, 2.1, { ax: 1.4, per: 4.6 }); b.A(15.2, 5.4); b.C(18, 5.1, 1.6); } },
  { id: '5c', z: 4, n: 'Качели над бездной', ex: 18.4, ey: 7, b: b => { b.E(-2, 9); b.SAW(5.7, .7, 5.4); b.P(5.2, 3.7, 2.6); b.A(8, 5.6); b.P(8.8, 4.4, 2); b.C(11.5, 5.2, 1.6); b.P(14.3, 6, 2.2); } },
  { id: '5d', z: 4, n: 'Кнопки в небе', ex: 18.4, ey: 7, b: b => { b.W(9, 14, -3, 8); b.P(4.4, .9, 2.4); const a = b.PL(5.2, .9); b.P(10.1, 2.3, 2.4); const c = b.PL(9.3, 2.3); b.BR(7.25, 1.7, 1.7, [a, c], { hid: 1 }); b.A(7.25, 2.9); b.G(12.9, 4.7); b.P(14.6, 6, 2.4, 0); b.A(15.4, 4.4); } },
  { id: '5z', z: 4, n: 'Последний рывок', last: 1, ex: 24, ey: 7.1, b: b => { b.P(4.4, 1, 2.2); b.C(7.1, 1.9, 1.7); b.G(9.5, 4.4); b.A(9.5, 1.6); b.P(12.2, 3.6, 2.4); b.S(15.6, 6, 3, 4.6); b.A(15.6, 7.1); } },
];
export const byId = id => CHUNKS.find(c => c.id === id);

export function build(order, seed = 1) { // order: список участков
  const L = { seed, plats: [], grips: [], apples: [], flags: [], rams: [], ices: [], winds: [], eagles: [], tips: [], chunks: [], zones: [] }; let X = 0, Y = 0, last = -1;
  const flag = (x, y, z, w, k) => { L.plats.push({ x: L.flags.length ? x : x - 1.2, y, w, k: 'rest', m: ZONES[z].m, z, top: k === 'top' }); L.flags.push({ x, y, p: L.plats.length - 1, z, k: L.flags.length }); };
  L.plats.push({ x: 0, y: -2.4, w: K.C * 2, k: 'ground', m: 'grass', z: 0 }, { x: -6.1, y: -1.2, w: 2, k: 'ledge', m: 'grass', z: 0 }); // луг внизу и ступенька с него
  order.forEach((c, n) => {
    const D = 1, z = c.z, m = ZONES[z].m; if (z !== last) { L.zones.push({ z, y: Y, x: X, n }); last = z; } flag(X, Y, z, n ? 4.6 : 7);
    const add = (o) => { o.x = X + D * o.x; o.y += Y; o.z = z; o.c = n; o.m = o.m || m; if (o.mv && o.mv.ax) o.mv = { ...o.mv, ax: o.mv.ax * D }; if (o.ex) o.ex *= D; L.plats.push(o); return L.plats.length - 1; };
    const b = {
      P: (x, y, w, ice) => add({ x, y, w, k: 'ledge', ice: !!ice }), S: (x, y, w, h) => add({ x, y, w, h, solid: true, k: 'block' }), C: (x, y, w) => add({ x, y, w, k: 'crack' }), M: (x, y, w, mv) => add({ x, y, w, k: 'log', mv }), CAB: (x, y, mv) => add({ x, y, w: 2.5, k: 'cabin', mv }),
      H: (x, y) => { add({ x, y: y - .75, w: 2.6, k: 'ledge' }); return add({ x, y, w: 1.7, k: 'hay' }); }, PL: (x, y) => add({ x, y: y + .06, w: .8, k: 'plate' }), BR: (x, y, w, cond, o = {}) => add({ x, y, w, k: o.hid ? 'bridge' : 'lift', cond, hid: o.hid, ex: o.ex || 0, ey: o.ey || 0, up: o.hid ? .5 : o.up, dn: o.hid ? 1.1 : o.dn }),
      SAW: (x, y, w) => add({ x, y, w, k: 'saw', t0: D }), G: (x, y) => { L.grips.push({ x: X + D * x, y: Y + y, z, c: n }); }, A: (x, y) => { L.apples.push({ x: X + D * x, y: Y + y, z, c: n }); },
      RAM: (a, c2, y) => { const x0 = X + D * a, x1 = X + D * c2; L.rams.push({ x0: Math.min(x0, x1), x1: Math.max(x0, x1), y: Y + y, z }); }, IC: (x, y0, y1) => { L.ices.push({ x: X + D * x, y0: Y + y0, y1: Y + y1, z }); }, W: (x, w, y0, y1) => { L.winds.push({ x: X + D * x, w, y0: Y + y0, y1: Y + y1, z }); }, E: (y0, y1) => { L.eagles.push({ y0: Y + y0, y1: Y + y1 }); }, tip: (x, y, k) => { L.tips.push({ x: X + D * x, y: Y + y, k, c: n }); },
    };
    const y0 = Y; c.b(b); L.chunks.push({ id: c.id, n: c.n, z, x: X, y: y0, ex: c.ex * D, ey: c.ey, D }); X += D * c.ex; Y += c.ey;
  });
  flag(X, Y, order[order.length - 1].z, 11, 'top'); L.top = { x: X, y: Y }; return L;
}
export function makeOrder(seed) {
  const r = rng(seed * 7919 + 13), out = []; const sh = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = r() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; };
  ZONES.forEach((Z, z) => { const all = CHUNKS.filter(c => c.z === z), f = all.filter(c => c.first), l = all.filter(c => c.last), mid = sh(all.filter(c => !c.first && !c.last)); out.push(...f, ...mid.slice(0, Z.pick - f.length - l.length), ...l); }); return out;
}
export const makeLevel = seed => build(makeOrder(seed), seed);
