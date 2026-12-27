// Один игрок. «Дроны» летают по комнате и стреляют в ответ (см. drones.js), «По людям» — две минуты тренировки на любом, кто попал в кадр.
import { btn, ask, results, put } from './ui.js';
import { Log } from './rules.js';
import { Air } from './drones.js';
import { buzz } from './audio.js';
const now = () => performance.now(), rec = () => { try { return JSON.parse(localStorage.getItem('popal:air') || '{}'); } catch (e) { return {}; } };
export const menu = G => { const r = rec(); ask('Соло', ['Дроны летают по твоей комнате и стреляют в ответ. Крутись на месте, ищи и сбивай.' + (r.w ? ` Рекорд: волна ${r.w}, сбито ${r.k}.` : '')], [btn('Дроны', 'cta', () => G.solo('air')), btn('По людям', 'cta c', () => G.solo('man')), btn('Назад', 'cta c', () => G.home())]); };
export class Solo {
  constructor(G) { this.G = G; this.on = false; }
  load() { this.A = this.A || new Air(this.G); return this.A.load(); }
  me() { const S = this.G.S; return { id: 'me', name: S.name || 'Ты', gun: S.gun, skin: S.skin }; }
  start(kind) { this.kind = kind; this.on = true; this.G.sheet(); this.G.go('fight'); put(); if (kind === 'air') this.air(); else this.man(); }
  /* ---------- по людям ---------- */
  man() {
    const G = this.G, cfg = { mode: 'dm', lim: 0, dur: 120000, T0: now() + 3000, pl: [this.me(), { id: 'bot', name: 'Цель', gun: 'berkut', skin: 'shok' }] }, log = new Log(cfg); let seq = 0; if (G.eye.who.on) { G.sigs = G.eye.who.m; G.eye.who.m = new Map(); } G.eye.who.solo = 1;
    G.fight.start(log, 0, { T: now, solo: true, hint: 'Две минуты: сколько раз выбьешь?', push: (t, k, d, p, w) => { const e = { i: ++seq, t, f: 0, k, d, p, w }; log.add(e); return e; }, done: s => this.endMan(s) });
  }
  endMan(s) { const G = this.G; this.on = false; G.restoreSigs(); G.go('res'); const xp0 = G.S.xp, gain = Math.min(6, s.kills); G.S.xp += Math.round(s.dmg / 25); G.S.coin += gain; let r = 0; try { r = +localStorage.getItem('popal:rec') || 0; if (s.kills > r) localStorage.setItem('popal:rec', s.kills); } catch (e) {} G.save(); results({ title: s.kills ? 'Готово!' : 'Мимо', sub: s.kills > r ? 'Новый рекорд тренировки: ' + s.kills : 'Рекорд тренировки: ' + Math.max(r, s.kills), pod: [{ ...this.me(), kills: s.kills }], acc: s.acc, heads: s.heads, dmg: s.dmg, best: s.kills, win: true, photo: s.photo, coin: gain, xp0, xp1: G.S.xp, solo: true, kind: this.kind }); }
  /* ---------- дроны ---------- */
  air() {
    const G = this.G, A = this.A, F = G.fight, z = { kills: 0, heads: 0, dmg: 0, best: 0, deaths: 0, dead: false, until: 0, by: -1 }, cfg = { mode: 'dm', lim: 0, dur: 0, T0: now() + 3000, pl: [this.me(), { id: 'bot', name: 'Дроны', gun: 'berkut', skin: 'kok' }] };
    const log = { cfg, state: () => ({ P: [{ ...z, kills: A.kills, heads: A.weak, dmg: A.dmg, best: A.kills }, z], hp: [Math.round(A.hp), 100], feed: [], over: A.over, gold: false, prot: [false, false] }) }; A.begin(); G.view.wld = A;
    A.on = (n, x) => { if (n === 'wave') { F.shout(x % 5 === 0 ? 'Королева!' : 'Волна ' + x, x === 1 ? 'Бей в глаз. Летит шар — шагни в сторону' : x % 5 === 0 ? 'Огромная и злая. Глаз — слабое место' : x === 3 ? 'Теперь прилетают и Жуки, они крепче' : ''); G.snd.play('go', .7); buzz(80); F.tagN = null; } else if (n === 'clear') { F.shout('Чисто!', 'Патроны полные, здоровье +25', 'k'); G.snd.play('spawn', .6); F.full(); } else if (n === 'dodge') { F.say('Увернулся!', 1000); buzz(30); } };
    F.start(log, 0, { T: now, solo: true, air: A, hint: 'Ищи дронов вокруг себя', tm: () => A.wave ? 'ВОЛНА ' + A.wave : 'ДРОНЫ', done: s => this.endAir(s) }); G.eye.paused = true;
  }
  endAir(s) {
    const G = this.G, A = this.A, r = rec(), best = A.wave > (r.w || 0) || A.wave === r.w && A.kills > r.k; this.on = false; G.go('res'); if (best) try { localStorage.setItem('popal:air', JSON.stringify({ w: A.wave, k: A.kills })); } catch (e) {} const xp0 = G.S.xp, gain = Math.min(25, Math.round(A.kills / 3) + Math.floor(A.wave / 5) * 5); G.S.xp += Math.round(s.dmg / 30) + A.wave * 3; G.S.coin += gain; G.save();
    results({ title: 'Волна ' + A.wave, sub: best ? 'Новый рекорд! Сбито: ' + A.kills : `Сбито: ${A.kills}. Рекорд: волна ${r.w}`, pod: [{ ...this.me(), kills: A.kills }], acc: s.acc, heads: s.heads, ht: 'в глаз', dmg: s.dmg, best: A.wave, bt: 'волн', kt: 'сбито', win: true, photo: s.photo, coin: gain, xp0, xp1: G.S.xp, solo: true, kind: this.kind });
  }
  step(t, dt) { if (this.kind === 'air') { if (!document.querySelector('#sheet').hidden) return; /* пауза: дроны замирают */ this.A.go = this.G.fight.phase === 'play'; this.A.step(t, dt); } }
}
