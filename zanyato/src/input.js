// Управление: касания (у каждого своя половина), клавиатура на двоих, геймпады.
const K1 = { KeyW: 'u', KeyS: 'd', KeyA: 'l', KeyD: 'r', Space: 'a', KeyF: 'a', KeyG: 'b', KeyE: 'b', KeyQ: 'b' };
const K2 = { ArrowUp: 'u', ArrowDown: 'd', ArrowLeft: 'l', ArrowRight: 'r', Enter: 'a', NumpadEnter: 'a', ShiftRight: 'a', Slash: 'b', Numpad0: 'b', Period: 'b', Backspace: 'b' };
export class Input {
  constructor(stage) {
    this.stage = stage; this.mode = 'off'; this.p = [0, 1].map(() => ({ x: 0, z: 0, a: false, b: false, k: { u: 0, d: 0, l: 0, r: 0 }, t: null, coast: 0, cx: 0, cz: 0, gp: {} })); this.ptr = new Map(); this.map = (x, y) => ({ x, y }); this.w = 1; this.h = 1; this.onStick = () => {}; this.onAny = () => {}; this.solo = 0; this.touch = false;
    const opt = { passive: false }; stage.addEventListener('pointerdown', e => this.down(e), opt); addEventListener('pointermove', e => this.move(e), opt); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => this.up(e, n === 'pointercancel'), opt); stage.addEventListener('contextmenu', e => e.preventDefault()); stage.addEventListener('touchstart', e => { if (this.mode !== 'off' && !e.target.closest('[data-ui]')) e.preventDefault(); }, opt);
    addEventListener('keydown', e => this.key(e, 1)); addEventListener('keyup', e => this.key(e, 0)); addEventListener('blur', () => { for (const p of this.p) for (const n in p.k) p.k[n] = 0; this.ptr.clear(); for (const p of this.p) p.t = null; });
  }
  who(x) { return this.mode === 'duo' ? (x < this.w / 2 ? 0 : 1) : this.solo; }
  down(e) {
    if (this.mode === 'off' || e.target.closest('[data-ui]') || (e.pointerType === 'mouse' && this.mode === 'duo')) return; e.preventDefault(); this.touch = this.touch || e.pointerType !== 'mouse'; const q = this.map(e.clientX, e.clientY); const btn = e.target.closest('[data-btn]'); let i = this.who(q.x);
    if (btn) { i = this.mode === 'duo' ? +btn.dataset.p : this.solo; this.p[i][btn.dataset.btn] = true; btn.classList.add('on'); setTimeout(() => btn.classList.remove('on'), 130); this.ptr.set(e.pointerId, { i, btn: 1 }); return; }
    const p = this.p[i]; if (p.t !== null) { p.a = true; this.ptr.set(e.pointerId, { i, btn: 1 }); return; }           // второй палец на своей половине — действие
    p.t = e.pointerId; p.coast = 0; this.ptr.set(e.pointerId, { i, x: q.x, y: q.y, ox: q.x, oy: q.y, t: performance.now(), mv: 0 }); this.onStick(i, q.x, q.y, 0, 0, true);
  }
  move(e) {
    const s = this.ptr.get(e.pointerId); if (!s || s.btn) return; const q = this.map(e.clientX, e.clientY), R = this.R || 52; let dx = q.x - s.ox, dy = q.y - s.oy; const d = Math.hypot(dx, dy); s.mv = Math.max(s.mv, d); if (d > R) { s.ox += dx * (1 - R / d); s.oy += dy * (1 - R / d); dx *= R / d; dy *= R / d; } const p = this.p[s.i]; const m = Math.min(1, d / R), k = m < .14 ? 0 : Math.min(1, (m - .1) / .62); const n = Math.hypot(dx, dy) || 1; p.cx = dx / n * k; p.cz = dy / n * k; this.onStick(s.i, s.ox, s.oy, dx, dy, true);
  }
  up(e, cancel) {
    const s = this.ptr.get(e.pointerId); if (!s) return; this.ptr.delete(e.pointerId); if (s.btn) return; const p = this.p[s.i]; p.t = null; if (!cancel && performance.now() - s.t < 210 && s.mv < 15) p.a = true; p.coast = .15; this.onStick(s.i, 0, 0, 0, 0, false);
  }
  key(e, on) {
    if (e.target && /INPUT|TEXTAREA/.test(e.target.tagName)) return; if (on && !e.repeat) this.onAny(e); if (this.mode === 'off') return; let i = -1, a = K1[e.code]; if (a) i = 0; else { a = K2[e.code]; if (a) i = 1; } if (i < 0) return; e.preventDefault(); if (this.mode !== 'duo') i = this.solo; const p = this.p[i]; if (a === 'a' || a === 'b') { if (on && !e.repeat) p[a] = true; } else p.k[a] = on;
  }
  // значения на этот шаг; нажатия «съедаются»
  read(dt) {
    let pads = []; try { pads = Array.from(navigator.getGamepads ? navigator.getGamepads() : []).filter(Boolean); } catch (e) {}
    return this.p.map((p, i) => {
      let x = p.k.r - p.k.l, z = p.k.d - p.k.u; const m = Math.hypot(x, z); if (m > 1) { x /= m; z /= m; }
      if (p.t !== null) { x += p.cx; z += p.cz; } else if (p.coast > 0) { p.coast -= dt; x += p.cx; z += p.cz; if (p.coast <= 0) p.cx = p.cz = 0; }
      const g = this.mode === 'duo' ? pads[i] : i === this.solo ? pads[0] : null; if (g) { const gx = g.axes[0] || 0, gz = g.axes[1] || 0; if (Math.hypot(gx, gz) > .2) { x += gx; z += gz; } const A = g.buttons[0] && g.buttons[0].pressed, B = g.buttons[2] && g.buttons[2].pressed || g.buttons[1] && g.buttons[1].pressed; if (A && !p.gp.a) p.a = true; if (B && !p.gp.b) p.b = true; p.gp.a = A; p.gp.b = B; }
      const l = Math.hypot(x, z); if (l > 1) { x /= l; z /= l; } const o = { x, z, a: p.a, b: p.b }; p.a = p.b = false; return o;
    });
  }
  clear() { for (const p of this.p) { p.a = p.b = false; p.cx = p.cz = 0; p.coast = 0; p.t = null; for (const n in p.k) p.k[n] = 0; } this.ptr.clear(); }
}
