// Экраны, ход матча, звук и подсказки.
import { View } from './view.js';
import { newMatch, step, DT, R, rng, rate } from './sim.js';
import { newBrain, think } from './bots.js';
import { Input } from './input.js';
import { Sound } from './audio.js';
import { MAP } from './map.js';
import { Net } from './net.js';
import { Voices } from './voice.js';

const $ = s => document.querySelector(s), hyp = Math.hypot, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; };
const KEY = 'zanyato1'; const DEF = ['Темирлан', 'Ернур'];
const S = Object.assign({ names: DEF.slice(), target: 60, sound: true, series: {}, seen: {}, lvl: 1, me: 0 }, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })());
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const stage = $('#stage'), menu = $('#menu'), panel = $('#panel'), over = $('#over');
const coarse = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window && !matchMedia('(pointer: fine)').matches;
export const G = window.G = { mode: 'menu', w: null, brains: [], paused: false, stop: 0, slow: 0, names: S.names.slice(), me: 0, T: 0 };
const no3d = e => { const t = $('#loadTx'); if (t) { t.textContent = 'Здесь не включается 3D-графика. Открой игру в Chrome или Safari на телефоне либо обнови браузер.'; $('#loadBar').parentNode.hidden = true; } throw e; };
let v3; try { v3 = new View($('#c')); } catch (e) { no3d(e); }
const view = G.view = v3, snd = new Sound(S.sound), input = new Input(stage), net = G.net = new Net(G, S), vox = G.vox = new Voices(snd);
const I = { // значки
  jump: '<svg viewBox="0 0 24 24"><path d="M12 2.6l7.4 8.2h-4.6v5.6H9.2v-5.6H4.6z"/><rect x="5.5" y="18.4" width="13" height="3" rx="1.5"/></svg>', dash: '<svg viewBox="0 0 24 24"><path d="M13.6 1.8L4.6 13.6h5.6L9 22.2l9.4-12.6h-5.8z"/></svg>', push: '<svg viewBox="0 0 24 24"><path d="M2.5 9.4h9V4.6l10 7.4-10 7.4v-4.8h-9z"/></svg>',
  snd: '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 4.4V4.6L7 9z"/><path d="M15 8.6a4.8 4.8 0 0 1 0 6.8M17.6 6a8.4 8.4 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>', mute: '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 4.4V4.6L7 9z"/><path d="M15.6 9.4l5.2 5.2m0-5.2l-5.2 5.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  book: '<svg viewBox="0 0 24 24"><path d="M12 5.4C9.6 3.7 6.4 3.4 3 4v14.6c3.4-.6 6.6-.3 9 1.4 2.4-1.7 5.6-2 9-1.4V4c-3.4-.6-6.6-.3-9 1.4zm-1.1 11.7C9.300 16.400 7.200 16.100 5 16.200V6c2.300-.1 4.300.2 5.900 1.100z"/></svg>', clock: '<svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zm1 9.600l3.600 2.100-1 1.700L11 13.700V7h2z"/></svg>', lock: '<svg viewBox="0 0 24 24"><path d="M7 10V7.500a5 5 0 0 1 10 0V10h1.500v11h-13V10zm2.400 0h5.200V7.500a2.600 2.600 0 0 0-5.200 0z"/></svg>', mic: '<svg viewBox="0 0 24 24"><rect x="8.500" y="2.500" width="7" height="12" rx="3.500"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3.200M8.500 21.300h7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>', pen: '<svg viewBox="0 0 24 24"><path d="M4 16.800V20h3.200L17.600 9.600l-3.200-3.200zM19.900 7.300a1 1 0 0 0 0-1.400l-1.800-1.800a1 1 0 0 0-1.400 0l-1.500 1.500 3.200 3.200z"/></svg>',
};
const ITEM = { slipper: ['Тапок', 'Кинь в брата или в пылесос'], tea: ['Крепкий чай', '3 секунды ускорения'], smoke: ['Дым', 'Соперник в нём еле ползёт'], soap: ['Мыло', 'Кто наступит, поскользнётся'] };

/* ---------- размеры и поворот ---------- */
let W = 2, H = 1, rot = false, dpr = 1, qual = 1;
export function layout() {
  const vw = innerWidth, vh = innerHeight; const inGame = G.mode !== 'menu'; rot = inGame && coarse && vh > vw; W = rot ? vh : vw; H = rot ? vw : vh; stage.style.width = W + 'px'; stage.style.height = H + 'px'; stage.classList.toggle('low', H < 560); stage.style.transform = rot ? `translate(${vw}px,0) rotate(90deg)` : 'none';
  input.map = rot ? (x, y) => ({ x: y, y: vw - x }) : (x, y) => ({ x, y }); input.w = W; input.h = H; input.R = clamp(Math.min(W, H) * .13, 40, 62); dpr = Math.max(.7, Math.min(devicePixelRatio || 1, coarse ? 2 : 1.5) * qual);
  const pads = inGame && showPads(); const side = pads ? clamp(84 / W, .055, .105) : .01; view.safe = !inGame ? (W / H < 1 ? { l: 0, r: 0, t: .2, b: .34 } : H < 560 ? { l: 0, r: .4, t: .04, b: .04 } : { l: 0, r: 0, t: .14, b: .3 }) : { l: side, r: side, t: clamp(58 / H, .05, .16) * .75, b: .012 }; view.size(W, H, dpr);
}
const showPads = () => coarse || input.touch;
G.full = () => { const d = document.documentElement; if (!coarse || document.fullscreenElement || !document.fullscreenEnabled || !d.requestFullscreen) return; try { const p = d.requestFullscreen({ navigationUI: 'hide' }); if (p) p.then(() => screen.orientation && screen.orientation.lock ? screen.orientation.lock('landscape') : 0).catch(() => {}); } catch (e) {} };
const unfull = () => { if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {}); };
addEventListener('resize', layout); addEventListener('orientationchange', () => setTimeout(layout, 200));

/* ---------- реплики и всплывашки ---------- */
const says = [0, 1].map(() => { const e = el('div', 'say'); e.hidden = true; over.append(e); return { e, t: 0 }; }); const ring = el('div', 'ring'); ring.innerHTML = I.lock; ring.hidden = true; over.append(ring); const bat = el('div', 'bat'); bat.innerHTML = '<i></i>'.repeat(4); bat.hidden = true; over.append(bat); const pops = [];
function say(i, text, ms = 1300) { const s = says[i]; s.e.textContent = text; s.t = ms / 1000; s.e.hidden = false; s.k = 0; }
function pop(text, x, y, z, c) { if (G.mode === 'menu') return; const e = el('div', 'pop', text); if (c) e.style.color = c; over.append(e); pops.push({ e, x, y, z, t: 0 }); }
const big = $('#big'); let bigT = 0; function shout(text, c = '#fff', d = 1) { big.textContent = ''; const s = el('span', '', text); s.style.setProperty('--k', c); s.style.setProperty('--d', d + 's'); big.append(s); clearTimeout(bigT); bigT = setTimeout(() => { if (s.parentNode) s.remove(); }, d * 1000); }
const evEl = $('#event'); let evT = 0; function banner(a, b, warn, ms = 2600) { evEl.className = warn ? 'warn' : ''; evEl.textContent = ''; evEl.append(el('b', '', a)); if (b) evEl.append(document.createTextNode(b)); evEl.hidden = false; evEl.style.animation = 'none'; void evEl.offsetWidth; evEl.style.animation = ''; clearTimeout(evT); evT = setTimeout(() => { evEl.hidden = true; }, ms); }
const hintE = [$('.h0'), $('.h1')], hintT = [0, 0], used = {}; function hint(i, id, text, ms = 3400, max = 2) { if (G.mode !== 'duo' && i !== G.me) return; if (G.mode === 'menu') return; const k = id + i; used[k] = (used[k] || 0) + 1; if (used[k] > max) return; const e = hintE[i]; e.textContent = text; e.classList.add('on'); clearTimeout(hintT[i]); hintT[i] = setTimeout(() => e.classList.remove('on'), ms); }
const keyName = (i, a) => { if (showPads()) return a === 'a' ? 'круглая кнопка' : 'светлая кнопка'; if (G.mode !== 'duo') return a === 'a' ? 'Пробел' : 'E'; return i ? (a === 'a' ? 'Enter' : 'точка') : a === 'a' ? 'Пробел' : 'G'; };
const buzz = ms => { try { if (coarse && navigator.vibrate && G.mode !== 'menu') navigator.vibrate(ms); } catch (e) {} };

/* ---------- звуки событий ---------- */
const floor = (x, z) => (x < -2.5 ? ['hard', 4] : x > 3.3 && x < 6.4 && z > -3.3 && z < -.75 ? ['soft', 3] : ['wood', 4]); const pan = x => x / 9;
const VO = i => (i ? 'b_' : 'a_');
const ALT = { long: 'out', open: 'out', five: 'busy', just: 'busy', opa: 'yes' }, TXT = { out: i => `${G.names[1 - i]}, выходи!`, busy: () => 'Занято!', yes: () => 'Есть!' };
function voice(i, k, text, v = .85) { const o = VO(i); if (!snd.own[o + k] && ALT[k] && snd.own[o + ALT[k]]) { k = ALT[k]; text = TXT[k](i); } say(i, text); snd.say(i, VO(i) + k, v, { pan: pan(view.hs ? view.hs[i].x : 0) }); }
function nag(i) { // стучит в дверь и просит выйти
  const o = G.names[1 - i], L = [['out', `${o}, выходи!`], ['long', i ? 'Ты там живой вообще?!' : 'Ну сколько можно?!'], ['out', `${o}, выходи!`], ['open', i ? 'Открывай!' : 'Открывай давай!']]; G.nag = ((G.nag === undefined ? -1 : G.nag) + 1) % 4; let [k, t] = L[G.nag]; if (k === 'out' && G.names[1 - i] !== DEF[1 - i] && !snd.own[VO(i) + 'out']) { say(i, t); snd.say(i, VO(i) + 'open', .85); } else voice(i, k, t);
}
function onEv(e) {
  const w = G.w, quiet = G.mode === 'menu', fx = view.fx, r = 1 - w.sitter, P = i => w.p[i]; const b = w.bot; if (e.k === 'phase' && e.ph === 'swap') fx.startTrail(); if (e.k === 'event' && e.type === 'dark') view.setPower(false); if (e.k === 'eventend' && e.type === 'dark') view.setPower(true);
  switch (e.k) {
    case 'hit': { const p = P(e.i); fx.dust(p.x, p.z, 9, 1.8, .34); fx.stars(p.x, .5, p.z, 6); fx.ring(p.x, .5, p.z, 1.6, [1, 1, 1], .25); view.boom(p.x, .6, p.z, [1, .7, .3], .8); view.shake = .75; if (quiet) break; snd.any('bump', 2, .75, { pan: pan(p.x) }); snd.play('fall', .5); voice(e.i, 'ouch', 'Ай!', .8); G.stop = .07; buzz(45); break; }
    case 'shove': { const p = P(e.i); fx.dust(p.x, p.z, 8, 1.6, .3); fx.stars(p.x, .5, p.z, 5); view.shake = .5; if (quiet) break; snd.any('bump', 2, .8); voice(e.i, 'ouch', 'Ай!', .8); G.stop = .05; buzz(35); break; }
    case 'stomp': fx.stars(b.x, .35, b.z, 9); fx.ring(b.x, .25, b.z, 2, [1, .9, .4], .3); fx.dust(b.x, b.z, 8, 1.6, .3); view.boom(b.x, .5, b.z, [.5, .8, 1], .8); view.shake = .6; if (quiet) break; snd.any('spring', 2, .7); snd.any('thud', 3, .6); voice(e.i, 'opa', 'Опа!', .8); G.stop = .06; buzz(30); break;
    case 'slap': { const p = P(e.i); fx.stars(p.x, .7, p.z, 8); view.shake = .6; if (quiet) break; snd.play('slap', 1); voice(e.i, 'ouch', 'Ай!', .8); G.stop = .06; buzz(40); break; }
    case 'slapbot': fx.stars(b.x, .4, b.z, 8); view.shake = .45; if (quiet) break; snd.play('slap', 1); snd.play('zap', .4); G.stop = .05; break;
    case 'jump': if (!quiet) snd.any('jump', 3, .32, { pan: pan(P(e.i).x) }); break;
    case 'land': { const p = P(e.i), [n, k] = floor(p.x, p.z); if (e.v > 2) fx.dust(p.x, p.z, 4, .9, .18); if (!quiet) snd.any(n, k, .4, { pan: pan(p.x) }); break; }
    case 'tackle': if (!quiet) snd.any('whoosh', 2, .4); fx.dust(P(e.i).x, P(e.i).z, 5); break;
    case 'dash': fx.dust(b.x - b.fx * .3, b.z - b.fz * .3, 9, 1.4, .34); if (!quiet) { snd.any('whoosh', 2, .5, { pan: pan(b.x) }); buzz(14); } break;
    case 'nodash': if (!quiet && w.bot.bat < R.low) hint(w.sitter, 'low', 'Батарея села. Заедь на док в коридоре', 2600, 4); break;
    case 'wall': if (!quiet) snd.any('thud', 3, clamp(e.v * .06, .1, .4), { pan: pan(b.x) }, 120); break;
    case 'bonk': fx.stars(b.x, .4, b.z, 6); view.shake = .35; if (!quiet) { snd.any('thud', 3, .7); snd.play('zap', .3); } break;
    case 'key': fx.sparks(e.x, .6, e.z, 16); if (!quiet) { snd.play('keys', .45, { pan: pan(e.x) }); hint(r, 'find', 'Найди ключ: он светится', 3600, 2); } break;
    case 'gotkey': fx.sparks(P(e.i).x, 1.2, P(e.i).z, 14); if (!quiet) { snd.play('keys', .8); if (Math.random() < .6) voice(e.i, 'yes', 'Есть!', .75); hint(e.i, 'carry', `Неси к двери! Прыжок через пылесос: ${keyName(e.i, 'a')}`, 4200, 2); hint(1 - e.i, 'stop', `У него ключ! Собьёшь — уронит. Рывок: ${keyName(1 - e.i, 'a')}`, 3800, 2); buzz(20); } break;
    case 'keydrop': case 'clink': if (!quiet) snd.any('clink', 4, e.k === 'clink' ? .3 : .6); break;
    case 'suck': pop('Сожрал ключ!', b.x, .9, b.z); if (!quiet) { snd.play('gulp', .9); snd.play('pop1', .6); hint(r, 'suck', 'Ключ в пылесосе. Прыгни на него сверху!', 3200, 3); } break;
    case 'spit': if (!quiet) snd.play('plop0', .7); break;
    case 'turn': if (!quiet) { snd.play('turn', .7); hint(r, 'hold', 'Стой у двери, замок открывается', 1800, 2); } break;
    case 'knock': G.knockT = 0; break;
    case 'item': if (!quiet) snd.any('pop', 2, .25); break;
    case 'pick': fx.sparks(e.x, .5, e.z, 10, [1, 1, 1]); if (!quiet) { snd.any('pop', 2, .7); pop(ITEM[e.it][0], e.x, .9, e.z, '#fff'); hint(e.i, 'it' + e.it, `${ITEM[e.it][0]}: ${ITEM[e.it][1].toLowerCase()} (${keyName(e.i, 'b')})`, 3200, 1); } break;
    case 'use': { const q = e.robot ? b : P(e.i); if (e.it === 'tea') fx.sparks(q.x, .8, q.z, 12, [1, .7, .3]); if (e.it === 'soap') fx.bubbles(q.x, .3, q.z, 12); if (!quiet) { if (e.it === 'slipper') snd.any('whoosh', 2, .7); if (e.it === 'tea') snd.play('gulp', 1); if (e.it === 'smoke') snd.play('fizz', .9); if (e.it === 'soap') snd.any('bubble', 2, .8); } break; }
    case 'thud': fx.dust(e.x, e.z, 4); if (!quiet) snd.any('thud', 3, .4); break;
    case 'slip': fx.bubbles(P(e.i).x, .2, P(e.i).z, 16); view.shake = .4; if (!quiet) { snd.play('slide', 1); voice(e.i, 'ouch', 'Ай!', .8); buzz(35); } break;
    case 'spin': fx.bubbles(b.x, .2, b.z, 16); if (!quiet) snd.play('slide', .9); break;
    case 'charge': if (!quiet) snd.play('dock', .7); break;
    case 'full': fx.ring(b.x, .2, b.z, 1.6, [.2, 1, .55], .4); if (!quiet) snd.play('pop0', .5); break;
    case 'botup': fx.dust(b.x, b.z, 5); break;
    case 'bump': fx.ring(e.x, .08, e.z, 2.6, [1, .4, .3], .35); fx.dust(e.x, e.z, 12, 2, .3); view.shake = .7; if (!quiet) { snd.any('thud', 3, 1); snd.any('bump', 2, .5); if (e.i >= 0) voice(e.i, 'ouch', 'Ай!', .8); buzz(60); } break;
    case 'event': if (quiet) break; if (e.type === 'dark') { snd.play('dark', 1); banner('Свет вырубили!', 'Светят только фонарики'); } if (e.type === 'quiet') { snd.play('below', 1); snd.play('n_stomp', .95, { at: .35, spread: 0 }); banner('Сосед снизу!', 'Замри, а то подбросит', true, 3000); buzz(60); } if (e.type === 'parcel') { snd.play('courier', 1); snd.play('n_post', .95, { at: .8, spread: 0 }); banner('Доставка!', `Первому +${R.bonus} секунд`); } break;
    case 'listen': if (!quiet) snd.play('n_quiet', .7, { spread: 0 }); break;
    case 'eventend': if (!quiet && e.type === 'dark') snd.play('light', .6); break;
    case 'bonus': fx.confetti(e.x, .5, e.z, 26); pop(`+${R.bonus} секунд`, e.x, 1.1, e.z, e.i ? '#7fe3f7' : '#ffb27a'); if (!quiet) { snd.play('keys', .9); snd.play('claps', .4); buzz(25); } break;
    case 'thump': fx.dust(P(e.i).x, P(e.i).z, 14, 2, .36); view.shake = .7; if (!quiet) { snd.any('thud', 3, 1); snd.play('fall', .7); buzz(50); } break;
    case 'slam': view.shake = .35; if (!quiet) { snd.play('door', .8); G.busyT = .25; } break;
    case 'go': if (!quiet) { hint(w.sitter, 'bot', `Ты пылесос! Сбей брата с ног. Рывок: ${keyName(w.sitter, 'a')}`, 4200, 2); if (w.turn > 1) hint(r, 'nokey', 'Пока ключа нет, долби в дверь: ему капает вдвое медленнее', 3600, 1); } break;
    case 'phase': G.ansT = 0;
      if (e.ph === 'race' && !quiet) { shout('БЕЖИМ!', '#ffcf3f', .9); snd.any('whoosh', 2, .6); for (const i of [0, 1]) hint(i, 'race', `Беги в туалет! Толкнуть: ${keyName(i, 'a')}`, 3000, 1); }
      if (e.ph === 'enter' && !quiet) snd.play('creak', .5);
      if (e.ph === 'swap') { const k = 1 - w.sitter; if (!quiet) { snd.play('lock', 1); snd.play('door', 1, { at: .08, rate: 1.15 }); shout('ВЫХОДИ!', w.sitter ? '#35c9e8' : '#ff8a3d', 1.15); setTimeout(() => { if (G.mode !== 'menu') voice(k, 'hey', k ? 'Э! Куда, куда?!' : 'Э! Э! Куда?!', .9); }, 160); G.slow = .3; buzz([30, 40, 60]); hintE.forEach(h => h.classList.remove('on')); } view.shake = .8; view.boom(0, 1, -1.4, [1, .9, .6], 1); }
      if (e.ph === 'end') finish();
      break;
  }
}
function talk(dt) { // стук, ответы, шаги, мотор
  const w = G.w; if (G.busyT > 0) { G.busyT -= dt; if (G.busyT <= 0) voice(w.sitter, 'busy', 'Занято!', .9); }
  if (w.phase === 'play') { const r = 1 - w.sitter, p = w.p[r]; if (p.knock) { G.knockT = (G.knockT || 0) - dt; if (G.knockT <= 0) { G.knockT = 2.9; snd.play(Math.random() < .6 ? 'knock0' : 'knock1', .8); nag(r); G.ansT = 1.45; } } if (G.ansT > 0) { G.ansT -= dt; if (G.ansT <= 0) { const k = Math.random() < .5 ? 'five' : 'just', i = w.sitter; voice(i, k, k === 'five' ? (i ? 'Две минуты!' : 'Ещё пять минут!') : i ? 'Дай посидеть!' : 'Я только сел!', .8); } } }
  for (let i = 0; i < 2; i++) { const h = view.heroes[i], s = view.hs[i], n = Math.floor(h.ph / Math.PI); if (n !== G['st' + i]) { G['st' + i] = n; if (s.mode === 'run' && s.sp > 1.2) { const [a, k] = floor(s.x, s.z); snd.any(a, k, .2, { pan: pan(s.x), spread: .16 }); } } }
  { // кот на холодильнике и кашель в дыму
    const c = view.cat.position, r = w.p[1 - w.sitter], q = w.bot; G.catT = (G.catT || 0) - dt; if (w.phase === 'play' && G.catT <= 0) { const cry = (t, k) => { pop(t, c.x + .1, c.y + .5, c.z, '#ffd9a8'); snd.play(k, .75, { pan: pan(c.x) }); G.catT = 14; }; if (hyp(q.x - c.x, q.z - c.z) < 2 && hyp(q.vx, q.vz) > 2.2) cry('Шшш!', 'hiss'); else if (r && hyp(r.x - c.x, r.z - c.z) < 1.9) cry('Мяу', 'meow'); }
    if (w.phase === 'play' && r && r.slow && r.stun <= 0) { G.cough = (G.cough || 0) - dt; if (G.cough <= 0) { G.cough = 1.8; say(r.i, 'Кхе-кхе!', 900); snd.play('cough', .8, { pan: pan(r.x), rate: r.i ? 1.14 : 1 }); } } else G.cough = .25;
  }
  const b = w.bot, v = hyp(b.vx, b.vz); snd.motor(w.phase === 'play' && b.stun <= 0 ? .035 + Math.min(v, 6) * .017 + (b.dash > 0 ? .1 : 0) : 0, v, b.dash > 0);
}

/* ---------- табло ---------- */
const SC = [$('.s0'), $('.s1')].map(e => ({ e, img: e.querySelector('img'), nm: e.querySelector('.nm'), bar: e.querySelector('i'), tm: e.querySelector('.tm'), half: e.querySelector('.half'), v: '' })); const PD = [$('.pad.p0'), $('.pad.p1')].map(e => ({ e, a: e.querySelector('.a'), b: e.querySelector('.b'), ak: '', bk: '' })); let hudT = 0;
function hud(dt) {
  const w = G.w; for (let i = 0; i < 2; i++) { const s = says[i]; if (s.t > 0) { s.t -= dt; s.k = Math.min(1, s.k + dt * 9); const h = view.hs[i], up = h.mode === 'sit' ? 1.62 : h.mode === 'down' ? .9 : w.key.s === 'held' && i !== w.sitter ? 2.35 : 1.62, q = view.screen(h.x, (h.y || 0) + up, h.z); const hw = s.e.offsetWidth / 2 + 6; s.e.style.transform = `translate(${clamp(q.x, hw, W - hw).toFixed(1)}px,${Math.max(58, q.y).toFixed(1)}px) translate(-50%,-100%) scale(${(.4 + .6 * s.k * (1 + .25 * Math.sin(s.k * 3.14))).toFixed(3)})`; if (s.t <= 0) s.e.hidden = true; } }
  for (let i = pops.length - 1; i >= 0; i--) { const p = pops[i]; p.t += dt; if (p.t > 1.1) { p.e.remove(); pops.splice(i, 1); continue; } const q = view.screen(p.x, p.y + p.t * .9, p.z), k = Math.min(1, p.t * 7); p.e.style.transform = `translate(${q.x.toFixed(1)}px,${Math.max(H < 560 ? 78 : 92, q.y).toFixed(1)}px) translate(-50%,-100%) scale(${(k * (1 + .3 * Math.sin(k * 3.14))).toFixed(2)})`; p.e.style.opacity = Math.min(1, (1.1 - p.t) * 3).toFixed(2); }
  const play = w.phase === 'play', pr = play ? w.door.prog : 0; ring.hidden = !(pr > .01); if (pr > .01) { const q = view.screen(0, 1.5, -1.6); ring.style.transform = `translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`; ring.style.setProperty('--v', pr.toFixed(3)); }
  const sb = play && (w.bot.bat < .45 || w.bot.charging); bat.hidden = !sb; if (sb) { const q = view.screen(w.bot.x, .62, w.bot.z - .3); bat.style.transform = `translate(${q.x.toFixed(1)}px,${(q.y - 14).toFixed(1)}px)`; const n = Math.ceil(w.bot.bat * 4 - .02), low = w.bot.bat < R.low; if (bat.n !== n + '' + low) { bat.n = n + '' + low; bat.classList.toggle('low', low); [...bat.children].forEach((c, i) => c.classList.toggle('on', i < n)); } if (w.bot.bat < .32 && !w.bot.charging) hint(w.sitter, 'bat', 'Пылесос садится. Заедь на док в коридоре слева', 3400, 2); }
  hudT -= dt; if (hudT > 0) return; hudT = .08;
  for (let i = 0; i < 2; i++) { const p = w.p[i], s = SC[i], sit = play && w.sitter === i, left = w.target - p.score, t = String(Math.floor(p.score + 1e-6)), half = sit && rate(w) < 1; s.bar.style.width = (p.score / w.target * 100).toFixed(1) + '%'; const v = t + sit + half + (left < 10); if (s.v !== v) { s.v = v; s.tm.textContent = t; s.e.classList.toggle('sit', sit); s.e.classList.toggle('last', sit && left < 10); s.half.classList.toggle('on', half); if (sit && left < 10 && left > 0 && G.mode !== 'menu') snd.any('tick', 3, .5); } }
  if (!$('#pads').hidden) for (let i = 0; i < 2; i++) { const q = PD[i]; if (G.mode !== 'duo' && i !== padSide()) continue; const pi = G.mode === 'duo' ? i : G.me, sit = w.sitter === pi && w.phase !== 'race' && w.phase !== 'count'; const ak = w.phase === 'race' || w.phase === 'count' ? 'push' : sit ? 'dash' : 'jump'; if (q.ak !== ak) { q.ak = ak; q.a.innerHTML = I[ak]; q.a.setAttribute('aria-label', { push: 'Толкнуть', dash: 'Рывок', jump: 'Прыжок' }[ak]); } q.a.classList.toggle('wait', ak === 'dash' ? w.bot.cd > .05 || w.bot.bat < R.low : false); const it = w.p[pi].item; if (q.bk !== it) { q.bk = it; q.b.hidden = !it; if (it) { q.b.innerHTML = ''; const im = el('img'); im.src = G.pics[it]; im.alt = ITEM[it][0]; q.b.append(im); } } }
}
const padSide = () => 1;
const sticks = [$('.stick.p0'), $('.stick.p1')]; input.onStick = (i, x, y, dx, dy, on) => { const s = sticks[i]; s.hidden = !on; if (on) { s.style.transform = `translate(${x}px,${y}px)`; s.firstChild.style.transform = `translate(${dx}px,${dy}px)`; } };

/* ---------- матч ---------- */
function humans() { return G.mode === 'duo' ? [0, 1] : G.mode === 'menu' ? [] : [G.me]; }
export function start(mode, o = {}) {
  G.mode = mode; G.names = (o.names || S.names).slice(); G.me = o.me || 0; G.lvl = o.lvl === undefined ? S.lvl : o.lvl; const seed = o.seed || (Math.random() * 2 ** 31) | 0; G.w = newMatch(seed, { target: o.target || S.target }); const r = rng(seed ^ 77); const sk = [.18, .55, .92][G.lvl]; G.brains = [0, 1].map(i => humans().includes(i) || mode === 'net' ? null : newBrain(mode === 'menu' ? .75 : sk, r)); G.paused = false; G.stop = G.slow = 0; G.cnt = 4; G.busyT = G.ansT = 0; G.over = false; G.acc = 0;
  view.mode = mode === 'menu' ? 'menu' : 'game'; view.near = 1; view.tight = coarse ? .7 : .78; view.setPower(true); view.pow = 1; view.flick = 0; for (const id of view.fx.clouds.keys()) view.fx.clouds.get(id).o.t = 99; $('#hud').hidden = mode === 'menu'; menu.hidden = mode !== 'menu'; panel.hidden = true; big.textContent = ''; evEl.hidden = true; for (const s of says) { s.t = 0; s.e.hidden = true; } hintE.forEach(h => { h.classList.remove('on'); h.textContent = ''; }); for (const s of sticks) s.hidden = true; input.clear(); input.mode = mode === 'menu' ? 'off' : mode === 'duo' ? 'duo' : 'solo'; input.solo = G.me;
  const pd = $('#pads'); pd.hidden = mode === 'menu' || !showPads(); PD.forEach((q, i) => { q.e.hidden = mode !== 'duo' && i !== padSide(); q.e.style.setProperty('--c', `var(--p${mode === 'duo' ? i : G.me})`); q.ak = q.bk = ''; q.b.hidden = true; }); SC.forEach((s, i) => { s.nm.textContent = G.names[i]; s.v = ''; if (G.pics) s.img.src = G.pics['h' + i]; });
  layout(); if (mode !== 'menu') { snd.unlock(); if (coarse && !G.turned) { clearTimeout(G.turnT); G.turnT = setTimeout(() => { if (!rot || G.mode === 'menu') return; G.turned = true; const t = $('#turn'); t.hidden = false; G.turnT = setTimeout(() => { t.hidden = true; }, 1900); }, 450); } }
}
function finish() {
  const w = G.w, i = w.winner; view.fx.confetti(MAP.seat.x, 1.4, MAP.seat.z + .3, 90); view.setPower(true); evEl.hidden = true; if (G.mode === 'menu') { setTimeout(() => { if (G.mode === 'menu') start('menu'); }, 5200); return; }
  snd.play('flush', .9); snd.play('claps', .8, { at: .5 }); setTimeout(() => { if (G.w === w) { voice(i, 'yes', 'Есть!', .9); snd.play('laugh', .7, { at: .8, rate: i ? 1.12 : 1 }); } }, 500); shout('ПОБЕДА!', i ? '#35c9e8' : '#ff8a3d', 2.2); hintE.forEach(h => h.classList.remove('on')); snd.motor(0, 0); buzz([60, 60, 120]); const k = G.names.join('|'); if (G.mode !== 'bot') { const s = S.series[k] || [0, 0]; s[i]++; S.series[k] = s; save(); } setTimeout(() => { if (G.w === w && G.mode !== 'menu') results(); }, 3600);
}
function toMenu() { unfull(); net.leave(); start('menu'); snd.motor(0, 0); home(); }
G.toMenu = toMenu; G.start = start; G.onEv = onEv;

/* ---------- окна внутри игры ---------- */
const cta = (t, sub, cls, f) => { const b = el('button', 'cta ' + (cls || '')); b.append(document.createTextNode(t)); if (sub) b.append(el('small', '', sub)); b.addEventListener('click', () => { snd.unlock(); snd.any('pop', 2, .4); f(b); }); return b; };
function box(...k) { panel.textContent = ''; const b = el('div', 'box'); b.append(...k); panel.append(b); panel.hidden = false; return b; }
function results() {
  const w = G.w, i = w.winner, [a, b] = w.p; const T = [['Насидел, с', x => Math.floor(x.score)], ['Выгнал брата', x => x.st.kick], ['Сбил пылесосом', x => x.st.hit], ['Прыгнул на пылесос', x => x.st.stomp], ['Попал тапком', x => x.st.thrown], ['Лучшая посиделка, с', x => Math.round(x.st.best)]]; const g = el('div', 'res'); for (const [l, f] of T) g.append(el('span', 'v', f(a)), el('span', 'l', l), el('span', 'v', f(b)));
  const s = G.mode === 'bot' ? null : S.series[G.names.join('|')] || [0, 0], vs = el('div', 'vs'), im = n => { const e = el('img', n === i ? 'win' : ''); e.src = G.pics[(n === i ? 'w' : 'h') + n]; e.alt = G.names[n]; return e; }; vs.append(im(0), el('b', '', s ? `${s[0]} : ${s[1]}` : 'VS'), im(1)); const h = el('h2', '', `${G.names[i]} — царь трона!`); const row = el('div', 'row');
  if (G.mode === 'net') row.append(cta('Реванш', net.again ? 'брат уже готов' : '', '', b => { net.rematch(); b.textContent = 'Ждём брата…'; }), cta('Выйти', '', 'alt', toMenu)); else row.append(cta('Реванш', '', '', () => start(G.mode, { names: G.names, me: G.me, lvl: G.lvl, target: w.target })), cta('В меню', '', 'alt', toMenu)); box(h, vs, g, row).classList.add('win');
}
G.results = results;
function pause(on) {
  if (G.mode === 'menu' || !G.w || G.w.phase === 'end') return; if (G.mode === 'net') { if (on) box(el('h2', '', 'Игра идёт онлайн'), cta('Вернуться в игру', '', '', () => { panel.hidden = true; }), soundBtn('cta alt'), cta('Выйти из комнаты', '', 'alt', toMenu)); else panel.hidden = true; return; }
  G.paused = on; snd.motor(0, 0); if (!on) { panel.hidden = true; input.clear(); return; } const r = el('div', 'row'); r.append(cta('Заново', '', 'alt', () => start(G.mode, { names: G.names, me: G.me, lvl: G.lvl, target: G.w.target })), cta('В меню', '', 'alt', toMenu)); box(el('h2', '', 'Пауза'), cta('Продолжить', '', '', () => pause(false)), keysInfo(), soundBtn('cta alt'), r);
}
$('#btnPause').addEventListener('click', () => pause(true)); input.onAny = e => { if (e.code === 'Escape' || e.code === 'KeyP') { if (G.mode !== 'menu') pause(!(G.paused || !panel.hidden)); } }; document.addEventListener('visibilitychange', () => { snd.sleep(document.hidden); if (document.hidden && (G.mode === 'duo' || G.mode === 'bot') && G.w.phase !== 'end') pause(true); });
function soundBtn(cls) { const b = el('button', cls); const t = () => { b.innerHTML = cls.includes('chip') ? (S.sound ? I.snd : I.mute) : ''; b.append(document.createTextNode(cls.includes('chip') ? 'Звук' : S.sound ? 'Звук включён' : 'Звук выключен')); b.setAttribute('aria-label', S.sound ? 'Выключить звук' : 'Включить звук'); }; t(); b.addEventListener('click', () => { S.sound = !S.sound; save(); snd.unlock(); snd.set(S.sound); t(); }); return b; }
const kb = (...k) => k.map(x => `<kbd>${x}</kbd>`).join(' ');
function keysInfo(all) {
  const k = el('div', 'keys'), d = (c, h) => { const e = el('div'); e.style.setProperty('--kc', c); e.innerHTML = h; k.append(e); }; const duo = G.mode === 'duo' || all; if (showPads() || all) d('var(--line)', `<b>На телефоне</b>Веди пальцем по ${duo ? 'своей половине' : 'экрану'}, чтобы идти. Короткий тап или кнопка: прыжок, рывок. Светлая кнопка: предмет.`);
  if (!showPads() || all) { if (duo) { d('var(--p0)', `<b>Клавиатура, слева</b>${kb('W', 'A', 'S', 'D')} идти, ${kb('Пробел')} прыжок и рывок, ${kb('G')} предмет`); d('var(--p1)', `<b>Клавиатура, справа</b>${kb('↑', '←', '↓', '→')} идти, ${kb('Enter')} прыжок и рывок, ${kb('.')} предмет`); } else d('var(--line)', `<b>Клавиатура</b>${kb('W', 'A', 'S', 'D')} или стрелки, ${kb('Пробел')} прыжок и рывок, ${kb('E')} предмет`); }
  return k;
}

/* ---------- меню ---------- */
function home() {
  menu.className = ''; menu.textContent = ''; const top = el('div', 'top'), lock = el('div', 'lock'); lock.append(el('span', '', 'ЗАНЯТО!'), el('i')); top.append(lock, el('p', '', 'Одна квартира, один туалет, два брата')); const bot = el('div', 'bot'), duo = el('div', 'duo'), sr = S.series[S.names.join('|')] || [0, 0]; const who = i => { const l = el('label', 'who ' + (i ? 'b' : '')); const im = el('img'); im.src = G.pics['h' + i]; im.alt = ''; const n = el('input'); n.id = 'name' + i; n.maxLength = 10; n.value = S.names[i]; n.setAttribute('aria-label', 'Имя ' + (i ? 'второго' : 'первого') + ' игрока'); n.addEventListener('change', () => { S.names[i] = n.value.trim().slice(0, 10) || DEF[i]; n.value = S.names[i]; save(); const q = S.series[S.names.join('|')] || [0, 0]; ser.textContent = `${q[0]} : ${q[1]}`; }); n.addEventListener('keydown', e => { if (e.key === 'Enter') n.blur(); }); l.append(im, n); return l; }; const ser = el('span', 'ser', `${sr[0]} : ${sr[1]}`); duo.append(who(0), ser, who(1));
  const go = f => () => { G.full(); lock.classList.add('free'); lock.firstChild.textContent = 'СВОБОДНО'; snd.play('lock', .8); setTimeout(f, 330); }; const row = el('div', 'row'); row.append(cta('Онлайн', 'каждый со своего', 'alt', () => net.open()), cta('Против бота', 'потренироваться', 'alt', botPick));
  const mini = el('div', 'mini'), rb = el('button', 'chip'); rb.innerHTML = I.book + 'Правила'; rb.addEventListener('click', () => { snd.unlock(); snd.any('pop', 2, .4); rules(); }); const tb = el('button', 'chip'), tt = () => { tb.innerHTML = I.clock; tb.append(document.createTextNode(`${S.target} секунд`)); }; tt(); tb.addEventListener('click', () => { const L = [60, 90, 120, 30]; S.target = L[(L.indexOf(S.target) + 1) % 4]; save(); snd.unlock(); snd.any('tick', 3, .6); tt(); }); mini.append(rb, tb, soundBtn('chip')); if (window.HUB) { const a = el('a', 'chip', '← Все игры'); a.href = window.HUB; mini.append(a); } if (vox.can()) { const vb = el('button', 'chip'); vb.innerHTML = I.mic + 'Голоса'; vb.addEventListener('click', () => { snd.unlock(); snd.any('pop', 2, .4); menu.className = 'solid'; menu.textContent = ''; menu.append(vox.screen(S.names, G.pics, cta, home)); menu.scrollTop = 0; }); mini.append(vb); }
  bot.append(duo, cta('Играть вдвоём рядом', coarse ? 'на одном телефоне, каждому своя половина' : 'за одной клавиатурой', '', go(() => start('duo'))), row, mini); menu.append(top, bot);
}
G.home = home;
function botPick() {
  menu.className = 'solid'; menu.textContent = ''; const n = el('div', 'net'); n.append(el('h1', '', 'Против бота')); const p = el('p', '', 'За кого играешь?'), duo = el('div', 'row'); const mk = () => { duo.textContent = ''; for (const i of [0, 1]) { const b = cta(S.names[i], '', S.me === i ? '' : 'alt', () => { S.me = i; save(); mk(); }); const im = el('img'); im.src = G.pics['h' + i]; im.alt = ''; im.width = im.height = 76; im.style.cssText = 'display:block;margin:0 auto 4px;border-radius:50%'; b.prepend(im); duo.append(b); } }; mk(); n.append(p, duo, el('p', '', 'Насколько злой бот?')); ['Спокойный', 'Нормальный', 'Злой'].forEach((t, i) => n.append(cta(t, ['тормозит и забывает прыгать', 'играет честно', 'ловит на приземлении'][i], i === S.lvl ? '' : 'alt', () => { S.lvl = i; save(); G.full(); start('bot', { me: S.me, lvl: i }); }))); n.append(cta('Назад', '', 'off', home)); menu.append(n); menu.scrollTop = 0;
}
function rules() {
  menu.className = 'solid'; menu.textContent = ''; menu.scrollTop = 0; const r = el('div', 'rules'), sec = (t, L) => { r.append(el('h2', '', t)); const g = el('div', 'rg'); for (const [pic, h, x] of L) { const c = el('div', 'rc'), im = el('img'); im.src = G.pics[pic]; im.alt = ''; c.append(im, el('b', '', h), el('span', '', x)); g.append(c); } r.append(g); };
  r.append(el('h1', '', 'Как играть')); sec('Главное', [['w0', `Насиди ${S.target} секунд`, 'Время капает только тому, кто сидит. Кто первым набрал, тот и победил.'], ['h1', 'Старт', 'Оба бегут к туалету. Кто первый добежал, тот сел. Брата можно толкнуть.']]);
  sec('Ты сидишь', [['bot', 'Рули пылесосом', 'Въедешь в брата на скорости, он упадёт и выронит ключ. Рывок бьёт издалека.'], ['bat', 'Следи за зарядом', 'Пылесос садится. Заезжай на док в коридоре слева: пара секунд, и он снова бодрый.'], ['key', 'Ключ можно сожрать', 'Проедь по ключу на полу и увези его подальше. Через четыре секунды пылесос его выплюнет.']]);
  sec('Ты снаружи', [['key', 'Найди ключ', 'Он светится. Донеси до двери и постой у неё полторы секунды.'], ['jump', 'Прыгай', 'Через пылесос или прямо на него: вырубится на две секунды. На диван и скамейку тоже можно запрыгнуть, там он не достанет.'], ['door', 'Ключа нет? Долби в дверь', 'Пока стучишь, брату время капает вдвое медленнее.']]);
  sec('Предметы', Object.keys(ITEM).map(k => [k, ITEM[k][0], { slipper: 'Кидаешь в пылесос, он перевернётся. А пылесос тапком сбивает тебя.', tea: 'Три секунды несёшься быстрее. Пылесосу тоже помогает.', smoke: 'Облако дыма. Соперник внутри еле ползёт, самое то у двери.', soap: 'Лужа на полу. Соперник наступит и поскользнётся.' }[k]])); sec('Случайности', [['parcel', 'Доставка', `Посылка у входа. Кто первый схватит, тому +${R.bonus} секунд.`], ['quiet', 'Сосед снизу', 'Стучит: «Тихо!» Замри на пару секунд. Кто двинется, того подбросит.'], ['dark', 'Свет вырубили', 'Темно, видно только фонарики и ключ.']]); r.append(el('h2', '', 'Управление'), keysInfo(true)); const b = cta('Понятно', '', '', home); r.append(b); menu.append(r);
}

/* ---------- кадр ---------- */
let last = 0, win = -1.5, cnt = 0, hist = [], fixed = false;
// Картинка чуть мягче, если устройство не тянет. Если от этого быстрее не стало (телефон сам держит 30 кадров ради батареи), чёткость возвращаем.
function adapt(dt) {
  if (fixed || dt > .1 || G.paused) return; win += dt; if (win <= 0) return; cnt++; if (win < 1.1) return; const avg = win / cnt; win = cnt = 0; if (avg < .0205) { hist.length = 0; return; } hist.push({ q: qual, avg });
  if (hist.length >= 3 && hist[hist.length - 3].avg / avg < 1.1) { qual = hist[hist.length - 3].q; fixed = true; layout(); return; } if (qual > .5) { qual *= .82; layout(); }
}
function frame(t) {
  requestAnimationFrame(frame); let dt = (t - last) / 1000; last = t; if (!(dt > 0)) return; if (document.hidden) return; adapt(dt); dt = Math.min(dt, .05); tick(dt);
}
export function tick(dt) {
  const w = G.w; if (!w) return; if (G.paused) { view.render(); return; }
  if (w.phase === 'count' && G.mode !== 'menu') { const n = 3 - Math.floor(w.pt); if (n !== G.cnt && n > 0) { G.cnt = n; shout(String(n), '#fff', .8); snd.any('tick', 3, .9); } }
  let sd = dt; if (G.stop > 0 && G.mode !== 'net') { G.stop -= dt; sd = 0; } if (G.slow > 0 && G.mode !== 'net') { G.slow -= dt; sd *= .35; } G.acc = (G.acc || 0) + sd; let n = 0;
  while (G.acc >= DT && n++ < 4) { G.acc -= DT; w.ev.length = 0; const inp = input.read(DT); for (let i = 0; i < 2; i++) if (G.brains[i]) inp[i] = think(w, i, G.brains[i], DT); if (G.mode === 'net') net.step(inp, DT); else step(w, inp, DT); for (const e of w.ev.slice()) onEv(e); if (G.w !== w) return; } if (G.acc > .1) G.acc = 0;
  view.update(w, Math.max(sd, G.stop > 0 ? 0 : 1e-4)); if (G.mode !== 'menu') { hud(dt); talk(dt); } view.render();
}
window.tick = tick; G.input = input; G.snd = snd; G.S = S; G.layout = layout;
view.onKick = v => { if (G.mode !== 'menu') snd.any('soft', 3, clamp(v * .12, .2, .7)); }; view.onBounce = v => { if (G.mode !== 'menu') snd.any('thud', 3, clamp(v * .06, .04, .3), { rate: 1.3 }, 90); }; view.onGoal = () => { if (G.mode === 'menu') return; pop('ГОЛ!', 7.5, 1.2, 3.1); snd.play('claps', .7); };

(async () => {
  const bar = $('#loadBar'); try { if (document.fonts) document.fonts.load('400 40px "Dela Gothic One"', 'ЗАНЯТО WC').catch(() => {}); const f = document.fonts ? Promise.race([document.fonts.load('400 40px "Dela Gothic One"', 'ЗАНЯТО'), new Promise(r => setTimeout(r, 2500))]).catch(() => {}) : null; await view.load(k => { bar.style.width = (k * 90 + 5) + '%'; }); await f; } catch (e) { $('#loadTx').textContent = 'Не загрузилось: ' + (e && e.message || e) + '. Обнови страницу.'; console.error(e); return; }
  G.pics = view.portraits(); bar.style.width = '100%'; start('menu'); home(); if (net.fromLink()) net.open(); G.ready = true; addEventListener('pointerdown', () => snd.unlock(), { once: true }); addEventListener('keydown', () => snd.unlock(), { once: true }); if (!G.manual) requestAnimationFrame(t => { last = t; frame(t); });
})();
