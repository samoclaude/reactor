// Звук: записи с точным началом, чтобы выстрел звучал сразу под палец.
import { bytes } from './gfx.js';
export class Sound {
  constructor() { this.b = {}; this.on = true; this.c = null; this.at = {}; }
  async load(on) { const b = await bytes('data/snd.bin', on), n = new DataView(b).getUint32(0, true); this.h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); this.raw = b; this.base = 4 + n; if (this.c) this.decode(); }
  unlock() { if (!this.c) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; this.c = new A({ latencyHint: 'interactive' }); this.m = this.c.createGain(); this.m.gain.value = this.on ? 1 : 0; this.cp = this.c.createDynamicsCompressor(); this.cp.threshold.value = -8; this.cp.ratio.value = 5; this.cp.attack.value = .002; this.cp.release.value = .09; this.m.connect(this.cp); this.cp.connect(this.c.destination); if (this.raw) this.decode(); } if (this.c.state !== 'running') this.c.resume().catch(() => {}); }
  decode() { if (this.done) return; this.done = 1; for (const k in this.h) { const [o, n] = this.h[k]; const a = this.raw.slice(this.base + o, this.base + o + n); const ok = b => { const d = b.getChannelData(0); let m = 0, i = 0; for (let j = 0; j < d.length; j++) m = Math.max(m, Math.abs(d[j])); while (i < d.length && Math.abs(d[i]) < m * .06) i++; this.b[k] = { b, o: Math.max(0, i / b.sampleRate - .0015) }; }; const p = this.c.decodeAudioData(a, ok, () => {}); if (p && p.catch) p.catch(() => {}); } }
  play(n, v = 1, r = 1, d = 0) { const q = this.b[n]; if (!q || !this.on || !this.c) return null; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = q.b; s.playbackRate.value = r; g.gain.value = v; s.connect(g); g.connect(this.m); s.start(this.c.currentTime + d, q.o); return s; }
  /** случайный вариант n0..n(k-1), не повторяя прошлый */
  any(n, k, v = 1, sp = .05) { let i = Math.floor(Math.random() * k); if (k > 1 && i === this.at[n]) i = (i + 1) % k; this.at[n] = i; return this.play(n + i, v, 1 + (Math.random() * 2 - 1) * sp); }
  gun(id) { const k = { berkut: 1, osa: 3, bars: 3, tulpar: 1, sunkar: 1 }[id]; this.any(id, k, id === 'osa' ? .75 : .95, .035); }
  set(on) { this.on = on; if (this.m) this.m.gain.setTargetAtTime(on ? 1 : 0, this.c.currentTime, .03); }
}
export const buzz = p => { try { if (window.NOVIBE) return; navigator.vibrate && navigator.vibrate(p); } catch (e) {} };
