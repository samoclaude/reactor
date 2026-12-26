// Звук: записи настоящих предметов и голоса. Музыки нет.
const R = Math.random;
export class Sound {
  constructor(on) { this.on = on; this.b = {}; this.last = {}; this.at = {}; this.vo = {}; this.own = {}; this.live = 0; }
  unlock() {
    if (!this.c) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; try { this.c = new A({ latencyHint: 'interactive' }); } catch (e) { return; } const c = this.c, k = c.createDynamicsCompressor(); k.threshold.value = -14; k.ratio.value = 4; k.attack.value = .004; k.release.value = .16; this.m = c.createGain(); this.m.gain.value = this.on ? 1 : 0; this.m.connect(k); k.connect(c.destination); this.load(); }
    if (this.c.state !== 'running' && this.on) this.c.resume().catch(() => {});
  }
  async load() { const S = (await import('../data/sounds.js')).default; for (const n in S) { try { const s = atob(S[n]), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); this.b[n] = await new Promise((y, e) => { const p = this.c.decodeAudioData(a.buffer, y, e); if (p && p.catch) p.catch(e); }); } catch (e) {} } this.ready = true; this.vac(); }
  play(n, v = 1, o = {}) {
    const b = this.own[n] || this.b[n], c = this.c; if (!b || !this.on || !c || c.state !== 'running' || v < .02 || this.live > 28) return null; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = (o.rate || 1) * (1 + (R() - .5) * (o.spread === undefined ? .06 : o.spread)); g.gain.value = v; s.connect(g); let t = g; if (o.pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = Math.max(-.7, Math.min(.7, o.pan)); g.connect(p); t = p; } t.connect(this.m); this.live++; s.onended = () => { this.live--; }; s.start(c.currentTime + (o.at || 0)); return s;
  }
  any(n, k, v, o = {}, gap = 0) { const t = performance.now(); if (gap && t - (this.at[n] || 0) < gap) return; this.at[n] = t; let i = Math.floor(R() * k); if (k > 1 && i === this.last[n]) i = (i + 1) % k; this.last[n] = i; return this.play(n + i, v, o); }
  // реплика: новая обрывает прежнюю того же героя
  say(who, key, v = 1, o = {}) { const old = this.vo[who]; if (old) { try { old.stop(); } catch (e) {} } const s = this.play(key, v, { spread: 0, ...o }); this.vo[who] = s; return s; }
  // два бесконечных звука: мотор «водилы» и то, что вокруг (стук колёс, гул компьютеров, сверчки)
  loop(k, n) { const c = this.c, q = this.lp || (this.lp = {}); if (!c || !this.b[n]) return null; if (q[k] && q[k].n === n) return q[k]; if (q[k]) { try { q[k].s.stop(); } catch (e) {} } const s = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter(); s.buffer = this.b[n]; s.loop = true; f.type = 'lowpass'; f.frequency.value = 9000; g.gain.value = 0; s.connect(f); f.connect(g); g.connect(this.m); s.start(); return (q[k] = { n, s, g, f }); }
  vac() { this.place(this.map || 'flat', this.air); }
  place(map, air) { this.map = map; this.air = air; if (!this.c) return; const n = { train: 'rails', club: 'hum', yard: 'crickets' }[map], q = n && this.loop('air', n), t = this.c.currentTime; const o = this.lp && this.lp.air; if (o) o.g.gain.setTargetAtTime(q && air ? { rails: .3, hum: .16, crickets: .2 }[n] : 0, t, .4); }
  wind(k) { const o = this.lp && this.lp.air; if (o && o.n === 'rails') { const t = this.c.currentTime; o.s.playbackRate.setTargetAtTime(.35 + .65 * k, t, .12); } }
  motor(v, sp, dash) { const o = this.lp && this.lp.car; if (o && !v) o.g.gain.setTargetAtTime(0, this.c.currentTime, .09); }
  drive(bot, on, v, dash, dt, pan, eat) { // у каждого свой голос: пылесос гудит, тележка дребезжит, машинка визжит, гусь шлёпает и гогочет
    if (!this.c || !this.ready) return; const n = { robot: 'vac', cart: 'cartroll', car: 'vac', goose: null }[bot], q = n && this.loop('car', n), t = this.c.currentTime, sp = Math.min(v, 9); if (q) { let g = 0, r = 1, f = 9000; if (bot === 'robot') { g = .035 + Math.min(v, 6) * .017 + (dash ? .1 : 0); r = 1.12 + sp * .11 + (dash ? .5 : 0); f = 900 + sp * 420 + (dash ? 2600 : 0); } else if (bot === 'cart') { g = sp < .3 ? 0 : .05 + sp * .05 + (dash ? .12 : 0); r = .75 + sp * .07; } else { g = sp < .2 ? .012 : .03 + sp * .011 + (dash ? .06 : 0); r = 1.7 + sp * .2 + (dash ? .5 : 0); f = 2400 + sp * 500; } q.g.gain.setTargetAtTime(on ? g : 0, t, .09); q.s.playbackRate.setTargetAtTime(r, t, .07); q.f.frequency.setTargetAtTime(f, t, .07); }
    this.ct = (this.ct || 0) - dt; if (!on) return; if (bot === 'cart' && v > 1.4 && this.ct < 0) { this.ct = .16 + R() * .5 / (v * .4); this.any('clink', 4, Math.min(.3, .05 + v * .035), { pan, rate: 1.25 }); } if (bot === 'goose') { this.gt = (this.gt || 1) - dt; if (v > .6 && this.ct < 0) { this.ct = .62 / Math.max(1.6, v); this.any('grass', 3, .16, { pan, rate: 1.3 }); } if (dash && !this.gd) { this.any('honk', 2, .85, { pan }); this.gt = 2 + R() * 3; } else if (this.gt < 0 && v > 1.5) { this.gt = 3.5 + R() * 5; this.any('honk', 2, .4, { pan, rate: 1.06 }); this.honked = true; } this.gd = dash; } }
  set(on) { this.on = on; if (!this.c) return; this.m.gain.setTargetAtTime(on ? 1 : 0, this.c.currentTime, .04); if (on) this.c.resume().catch(() => {}); }
  sleep(k) { if (!this.c) return; if (k) this.c.suspend().catch(() => {}); else if (this.on) this.c.resume().catch(() => {}); }
}
