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
  vac() { const c = this.c; if (!c || this.vs || !this.b.vac) return; const s = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter(); s.buffer = this.b.vac; s.loop = true; f.type = 'lowpass'; f.frequency.value = 1500; g.gain.value = 0; s.connect(f); f.connect(g); g.connect(this.m); s.start(); this.vs = { s, g, f }; }
  motor(v, sp, dash) { const q = this.vs; if (!q) return; const t = this.c.currentTime; q.g.gain.setTargetAtTime(v, t, .09); q.s.playbackRate.setTargetAtTime(1.12 + sp * .11 + (dash ? .5 : 0), t, .07); q.f.frequency.setTargetAtTime(900 + sp * 420 + (dash ? 2600 : 0), t, .07); }
  set(on) { this.on = on; if (!this.c) return; this.m.gain.setTargetAtTime(on ? 1 : 0, this.c.currentTime, .04); if (on) this.c.resume().catch(() => {}); }
  sleep(k) { if (!this.c) return; if (k) this.c.suspend().catch(() => {}); else if (this.on) this.c.resume().catch(() => {}); }
}
