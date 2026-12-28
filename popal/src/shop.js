// Закупка: цены, снаряжение и деньги. Чистый расчёт без экрана: им пользуются и правила боя, и режим с дронами.
import { GUNS } from './guns.js';
export const START = 800, CAP = 16000, WIN = 3250, LOSE = [1400, 1900, 2400, 2900, 3400];
/** сколько платят за выбитого разным оружием */
export const PAY = { berkut: 300, osa: 600, bars: 300, tulpar: 900, sunkar: 100, he: 300, knife: 1500 };
export const PRICE = { berkut: 0, osa: 1250, tulpar: 1800, bars: 2900, sunkar: 4750, kev: 650, helm: 1000, he: 300, fl: 200, sm: 300 }, MED = 350;
export const SHOP = Object.keys(PRICE), NADES = ['he', 'fl', 'sm'], MAXN = { he: 1, fl: 2, sm: 1, med: 2 }, SHOPZ = SHOP.map(i => i === 'helm' ? 'med' : i); PRICE.med = MED; // против зомби шлем не нужен, на его месте аптечка
export const GOODS = {
  berkut: { h: 'всегда с тобой' }, osa: { h: 'поливать вблизи' }, tulpar: { h: 'в упор' }, bars: { h: 'на все случаи' }, sunkar: { h: 'один точный выстрел' },
  kev: { n: 'Броня', h: 'гасит урон в тело' }, helm: { n: 'Броня + шлем', h: 'и в голову тоже' }, he: { n: 'Хаешка', h: 'взрыв, до 98 урона' }, fl: { n: 'Флешка', h: 'слепит на 3 секунды' }, sm: { n: 'Смок', h: 'стена дыма' }, med: { n: 'Аптечка', h: '+60 здоровья' },
};
export const title = i => GUNS[i] ? GUNS[i].n : GOODS[i].n;
/** снаряжение: m — деньги, gun — основной ствол, arm — броня 0…100, log — купленное в эту закупку */
export const gear = (m = START) => ({ m, gun: null, arm: 0, helm: false, he: 0, fl: 0, sm: 0, med: 0, log: [] });
const slot = i => GUNS[i] ? 'gun' : i === 'kev' || i === 'helm' ? 'arm' : i;
export const has = (g, i) => i === 'berkut' || (GUNS[i] ? g.gun === i : i === 'kev' ? g.arm >= 100 : i === 'helm' ? g.helm && g.arm >= 100 : g[i] >= MAXN[i]);
export const price = (g, i) => i === 'helm' ? g.helm ? PRICE.kev : g.arm >= 100 ? PRICE.helm - PRICE.kev : PRICE.helm : PRICE[i];
/** куплено прямо сейчас — значит, можно вернуть */
export const fresh = (g, i) => g.log.some(q => q.i === i);
/** деньги с учётом ствола, который вернётся при замене */
export const purse = (g, i) => g.m + (GUNS[i] ? g.log.filter(q => q.s === 'gun').reduce((s, q) => s + q.c, 0) : 0);
export const can = (g, i) => PRICE[i] !== undefined && !has(g, i) && purse(g, i) >= price(g, i);
export function buy(g, i) {
  if (!can(g, i)) return false; const s = slot(i); if (s === 'gun') for (const q of g.log.filter(q => q.s === 'gun')) sell(g, q.i); const c = price(g, i); g.log.push({ i, s, c, gun: g.gun, arm: g.arm, helm: g.helm }); g.m -= c;
  if (s === 'gun') g.gun = i; else if (s === 'arm') { g.arm = 100; if (i === 'helm') g.helm = true; } else g[i]++; return true;
}
/** вернуть купленное в эту же закупку. Гранаты возвращаются все сразу, броня — вместе с докупленным шлемом */
export function sell(g, i) {
  const s = slot(i), k = g.log.findIndex(q => q.i === i); if (k < 0) return false; const Q = s === 'arm' ? g.log.filter((q, j) => q.s === s && j >= k) : g.log.filter(q => q.i === i), a = Q[0]; for (const q of Q) { g.m += q.c; g.log.splice(g.log.indexOf(q), 1); }
  if (s === 'gun') g.gun = a.gun; else if (s === 'arm') { g.arm = a.arm; g.helm = a.helm; } else g[i] -= Q.length; return true;
}
/** что сделает касание карточки: купить, вернуть или ничего */
export const tap = (g, i) => can(g, i) ? i : fresh(g, i) ? '-' + i : null;
export const deal = (g, w) => w[0] === '-' ? sell(g, w.slice(1)) : buy(g, w);
/** урон через броню. part: 0 тело, 1 голова, 2 рука или нога, 3 взрыв; pen — какая доля проходит */
export function armor(g, d, part, pen) { if (!(g.arm > 0) || part === 2 || (part === 1 && !g.helm)) return d; const h = d * pen; g.arm = Math.max(0, g.arm - (d - h) * .5); if (g.arm < 1) g.arm = 0; return h; }
