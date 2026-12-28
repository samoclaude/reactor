// Закупка: панель поверх камеры. Десять карточек, деньги, часы и кнопка «Готов». Второе касание по только что купленному возвращает деньги.
import { GOODS, MAXN, title, price, has, can, fresh } from './shop.js';
import { GUNS } from './guns.js';
import { $, el, btn } from './ui.js';
export const usd = n => '$' + n;
export const pic = (G, i) => GUNS[i] ? G.pic(i, G.S.skin) : `img/i_${i}.webp`;
export class Shop {
  constructor(F) { this.F = F; this.el = $('#buy'); this.on = false; }
  open(o) {
    const F = this.F, G = F.G; this.on = true; this.sig = ''; this.el.textContent = ''; this.C = {}; this.mon = el('b', 'mon'); this.list = o.list; this.tm = el('u', 'tm'); this.sub = el('p', '', o.p); this.rd = btn('Готов', 'cta s', () => F.ready());
    const grid = el('div', 'grid', this.list.map(i => { const im = el('img'); im.alt = ''; im.src = pic(G, i); im.draggable = false; const st = el('span', 'pr'), n = el('em', ''), b = el('button', 'card' + (GUNS[i] ? ' g' : ''), im, el('strong', '', title(i)), el('small', '', o.hint && o.hint[i] || GOODS[i].h), st, n); b.type = 'button'; b.setAttribute('aria-label', title(i)); b.addEventListener('click', () => F.buy(i)); this.C[i] = { b, st, n }; return b; }));
    this.el.append(el('header', '', this.mon, el('div', 'ti', el('h2', '', o.h), this.sub), this.tm, this.rd), grid); this.el.hidden = false; $('#hud').classList.add('shop'); this.draw(true);
  }
  close() { if (!this.on) return; this.on = false; this.el.hidden = true; this.el.textContent = ''; $('#hud').classList.remove('shop'); }
  time(ms) { if (!this.on) return; const s = Math.max(0, Math.ceil(ms / 1000)), x = '0:' + String(s).padStart(2, '0'); if (this.tx !== x || this.tm.textContent !== x) { this.tx = x; this.tm.textContent = x; this.tm.classList.toggle('go', s <= 5); } }
  /** перерисовать карточки, если что-то поменялось */
  draw() {
    const g = this.F.gear; if (!this.on || !g) return; const sig = [g.m, g.gun, Math.ceil(g.arm), g.helm, g.he, g.fl, g.sm, g.med, g.log.length].join(); if (sig === this.sig) return; this.sig = sig; this.mon.textContent = usd(g.m);
    for (const i of this.list) { const { b, st, n } = this.C[i], ok = can(g, i), k = MAXN[i] > 1 ? g[i] : 0, own = has(g, i) || k > 0, nw = !ok && fresh(g, i); b.classList.toggle('own', own); b.classList.toggle('no', !own && !ok); b.classList.toggle('bk', nw); st.textContent = nw ? 'вернуть' : has(g, i) ? 'есть' : usd(price(g, i)); n.textContent = k > 0 ? '×' + k : ''; n.hidden = !k; }
  }
  /** не хватает денег: карточка качнула головой */
  nope(i) { const c = this.C && this.C[i]; if (!c) return; c.b.classList.remove('sh'); void c.b.offsetWidth; c.b.classList.add('sh'); }
}
