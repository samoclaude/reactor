// Одиночка: тренировка на любом живом человеке в кадре, две минуты.
import { el, btn, ask, results, put } from './ui.js';
import { Log } from './rules.js';
const now = () => performance.now();
export class Solo {
  constructor(G) { this.G = G; this.on = false; }
  menu() { const G = this.G; ask('Тренировка', ['Стреляй по любому, кто попал в кадр: попроси кого-нибудь пройтись по комнате. Второй телефон не нужен, в ответ никто не стреляет.'], [btn('Начать', 'cta', () => this.start('man')), btn('Назад', 'cta c', () => G.home())]); }
  start(kind) {
    const G = this.G; this.kind = kind; this.on = true; G.sheet(); G.go('fight'); put(); const cfg = { mode: 'dm', lim: 0, dur: 120000, T0: now() + 3000, pl: [{ id: 'me', name: G.S.name || 'Ты', gun: G.S.gun, skin: G.S.skin }, { id: 'bot', name: 'Цель', gun: 'berkut', skin: 'shok' }] }; const log = new Log(cfg); let seq = 0; if (G.eye.who.on) { G.sigs = G.eye.who.m; G.eye.who.m = new Map(); } G.eye.who.solo = 1;
    G.fight.start(log, 0, { T: now, solo: true, hint: 'Две минуты: сколько раз выбьешь?', push: (t, k, d, p, w) => { const e = { i: ++seq, t, f: 0, k, d, p, w }; log.add(e); return e; }, done: s => this.end(s) });
  }
  step() {}
  end(s) { const G = this.G; this.on = false; G.restoreSigs(); G.go('res'); const xp0 = G.S.xp, gain = Math.min(6, s.kills); G.S.xp += Math.round(s.dmg / 25); G.S.coin += gain; let rec = 0; try { rec = +localStorage.getItem('popal:rec') || 0; if (s.kills > rec) localStorage.setItem('popal:rec', s.kills); } catch (e) {} G.save(); results({ title: s.kills ? 'Готово!' : 'Мимо', sub: s.kills > rec ? 'Новый рекорд тренировки: ' + s.kills : 'Рекорд тренировки: ' + Math.max(rec, s.kills), pod: [{ name: G.S.name || 'Ты', kills: s.kills, gun: G.S.gun, skin: G.S.skin }], acc: s.acc, heads: s.heads, dmg: s.dmg, best: s.kills, win: true, photo: s.photo, coin: gain, xp0, xp1: G.S.xp, solo: true, kind: this.kind }); }
}
