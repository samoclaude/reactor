// Свои голоса: записал «Выходи!», и герой орёт твоим голосом. Хранится в телефоне, в онлайне улетает сопернику в комнату.
import { inClaude } from './net.js';
const KEY = 'zanyato1:voice', RATE = 16000, MAX = 2.6, hero = ['a_', 'b_'];
export const LINES = [['out', 'Выходи!', 'когда долбишь в дверь'], ['busy', 'Занято!', 'когда закрылся'], ['hey', 'Э! Куда?!', 'когда тебя выгнали'], ['ouch', 'Ай!', 'когда сбили'], ['yes', 'Есть!', 'когда победил']];
const pack = f => { const b = new Uint8Array(f.length), L = Math.log(256); for (let i = 0; i < f.length; i++) { const x = Math.max(-1, Math.min(1, f[i])); b[i] = Math.round((Math.sign(x) * Math.log(1 + 255 * Math.abs(x)) / L + 1) * 127.5); } let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); };
const unpack = t => { const s = atob(t), f = new Float32Array(s.length); for (let i = 0; i < f.length; i++) { const y = s.charCodeAt(i) / 127.5 - 1; f[i] = Math.sign(y) * (Math.pow(256, Math.abs(y)) - 1) / 255; } return f; };
const buffer = f => { const b = new AudioBuffer({ length: f.length, sampleRate: RATE, numberOfChannels: 1 }); b.copyToChannel(f, 0); return b; };
// обрезать тишину, поджать и сделать громче
export function clean(x, rate) {
  const k = rate / RATE, n = Math.floor(x.length / k), y = new Float32Array(n); for (let i = 0; i < n; i++) { const a = Math.floor(i * k), b = Math.max(a + 1, Math.floor((i + 1) * k)); let s = 0; for (let j = a; j < b; j++) s += x[j]; y[i] = s / (b - a); }
  let m = 0, dc = 0; for (const v of y) dc += v; dc /= n || 1; for (let i = 0; i < n; i++) { y[i] -= dc; m = Math.max(m, Math.abs(y[i])); } if (m < .012) return null;
  const W = 160, env = []; for (let i = 0; i < n; i += W) { let e = 0; for (let j = i; j < Math.min(n, i + W); j++) e = Math.max(e, Math.abs(y[j])); env.push(e); } const th = Math.max(.01, m * .13); let a = env.findIndex(e => e > th), b = env.length - 1; while (b > a && env[b] < th) b--; a = Math.max(0, a * W - 480); b = Math.min(n, (b + 1) * W + 1800); const z = y.slice(a, b), T = Math.tanh(1.9); if (z.length < 1200) return null;
  let e = 0; for (let i = 0; i < z.length; i++) { z[i] = Math.tanh(1.9 * z[i] / m) / T; e += z[i] * z[i]; } const g = Math.min(.9, .18 / Math.sqrt(e / z.length)); for (let i = 0; i < z.length; i++) z[i] *= g * Math.min(1, i / 80, (z.length - i) / 900); return z;
}
export class Voices {
  constructor(snd) { this.snd = snd; try { this.own = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { this.own = {}; } this.all(); }
  can() { return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.AudioBuffer && !inClaude()); }
  all() { this.snd.own = {}; for (const k in this.own) this.put(k, this.own[k]); }
  put(k, t) { try { this.snd.own[k] = buffer(unpack(t)); } catch (e) {} }
  set(k, t) { if (t) { this.own[k] = t; this.put(k, t); } else { delete this.own[k]; delete this.snd.own[k]; } try { localStorage.setItem(KEY, JSON.stringify(this.own)); } catch (e) { return false; } return true; }
  mine(i) { return LINES.map(([k]) => [k, this.own[hero[i] + k]]).filter(o => o[1]); }
  heard(i, k, t) { if (LINES.some(l => l[0] === k) && typeof t === 'string' && t.length < 70000) this.put(hero[i] + k, t); }
  async record(onLevel) { // пишет до тишины или до предела; второй тап — стоп
    const c = this.snd.c; const st = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); if (c.state !== 'running') await c.resume(); const src = c.createMediaStreamSource(st), sp = c.createScriptProcessor(2048, 1, 1), mute = c.createGain(); mute.gain.value = 0; const L = []; let n = 0, loud = 0, last = 0;
    return new Promise(done => { const stop = () => { if (!this.stop) return; this.stop = null; sp.onaudioprocess = null; try { src.disconnect(); sp.disconnect(); } catch (e) {} st.getTracks().forEach(t => t.stop()); const x = new Float32Array(n); let o = 0; for (const q of L) { x.set(q, o); o += q.length; } const z = clean(x, c.sampleRate); done(z ? pack(z) : null); }; this.stop = stop;
      sp.onaudioprocess = e => { const q = e.inputBuffer.getChannelData(0); L.push(new Float32Array(q)); n += q.length; let m = 0; for (const v of q) m = Math.max(m, Math.abs(v)); const t = n / c.sampleRate; loud = Math.max(loud * .999, m); if (m > Math.max(.03, loud * .2)) last = t; onLevel(Math.min(1, m * 1.6), t / MAX); if (t > MAX || (last > .1 && t - last > .75)) stop(); }; src.connect(sp); sp.connect(mute); mute.connect(c.destination); });
  }
  // экран записи
  screen(names, pics, btn, back) {
    const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; }; const root = el('div', 'net wide'); root.append(el('h1', '', 'Свои голоса'), el('p', '', 'Запишите, как вы сами орёте друг другу. Герои заговорят вашими голосами, в онлайне второй игрок тоже их услышит.')); const g = el('div', 'vox'); let busy = false; const note = el('p', 'bad', '');
    for (const i of [0, 1]) { const col = el('div', 'vcol'); col.style.setProperty('--c', `var(--p${i})`); const h = el('div', 'vh'), im = el('img'); im.src = pics['h' + i]; im.alt = ''; h.append(im, el('b', '', names[i])); col.append(h);
      for (const [k, t, w] of LINES) { const id = hero[i] + k, r = el('div', 'vr'), tx = el('div', 'vt'), rec = el('button', 'vb rec'), pl = el('button', 'vb'), del = el('button', 'vb'); tx.append(el('b', '', t), el('small', '', w)); rec.setAttribute('aria-label', 'Записать: ' + t); pl.setAttribute('aria-label', 'Послушать: ' + t); del.setAttribute('aria-label', 'Удалить запись: ' + t); pl.innerHTML = '<svg viewBox="0 0 24 24"><path d="M7 4.500v15l12.500-7.500z"/></svg>'; del.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'; const show = () => { r.classList.toggle('has', !!this.own[id]); del.disabled = !this.own[id]; }; show();
        rec.addEventListener('click', async () => { this.snd.unlock(); if (busy) { if (r.classList.contains('on') && this.stop) this.stop(); return; } busy = true; note.textContent = ''; r.classList.add('on'); try { const d = await this.record((v, q) => { rec.style.setProperty('--l', v.toFixed(2)); r.style.setProperty('--q', q.toFixed(3)); }); if (d) { if (!this.set(id, d)) note.textContent = 'В телефоне кончилось место, запись доживёт только до закрытия страницы.'; this.snd.play(id, .95, { spread: 0 }); } else note.textContent = 'Ничего не слышно. Поднеси телефон ближе и крикни громче.'; } catch (e) { note.textContent = e && e.name === 'NotAllowedError' ? 'Нет доступа к микрофону. Разреши его в настройках браузера для этого сайта.' : 'Микрофон не запустился.'; } r.classList.remove('on'); r.style.setProperty('--q', 0); busy = false; show(); });
        pl.addEventListener('click', () => { this.snd.unlock(); this.snd.play(k === 'out' && !this.own[id] ? hero[i] + 'open' : id, .95, { spread: 0 }); }); del.addEventListener('click', () => { this.set(id, null); show(); }); r.append(rec, tx, pl, del); col.append(r); }
      g.append(col); }
    root.append(g, note, btn('Готово', '', '', () => { if (this.stop) this.stop(); back(); })); return root;
  }
}
