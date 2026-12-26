// «Водилы»: пылесос, тележка с чаем, машинка на пульте и гусь. У всех одно и то же поведение в правилах, но свой вид и свои повадки.
import { T, dynMat, probe } from './gfx.js';
import { COL, CSS } from './heroes.js';
const PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), hyp = Math.hypot;
class Car {
  constructor(P, o) {
    this.P = P; this.o = Object.assign({ up: .24, acc: 1, flag: [-.23, .15, -.2], led: 1 }, o); this.root = new T.Group(); this.tilt = new T.Group(); this.root.add(this.tilt); this.mat = dynMat({ rimK: .35 }); this.led = dynMat(); this.flagM = dynMat(); this.mats = [this.mat, this.led, this.flagM];
    if (this.o.flag) { this.fl = new T.Group(); this.fl.position.set(...this.o.flag); this.tilt.add(this.fl); this.add('bot_ant', this.fl); this.flag = this.add('bot_flag', this.fl, this.flagM); }
    this.who = -2; this.yaw = 0; this.fx = this.fz = this.fvx = this.fvz = 0; this.rx = this.rz = 0; this.pv = [0, 0]; this.sq = this.sqv = 0; this.probe = new T.Vector3(); this.blink = 2; this.spin = 0; this.ledK = 0; this.t = 0; this.dy = this.lf = 0;
  }
  add(n, par = this.tilt, m = this.mat, x = 0, y = 0, z = 0) { const o = new T.Mesh(this.P[n].g, m); o.position.set(x, y, z); par.add(o); return o; }
  tint(who, k) { const C = who < 0 ? [.12, .14, .2] : COL[who]; for (const m of [this.led, this.flagM]) { m.uniforms.uTint.value.set(...C); m.uniforms.uTintK.value = 1; } this.led.uniforms.uEmit.value.set(k, k, k); this.mat.uniforms.uRim.value.set(...C); }
  mood(b, on, sleep, dizzy, low) { return !on || sleep ? 'sleep' : dizzy ? 'dizzy' : b.dash > 0 ? 'angry' : low ? 'low' : b.charging ? 'happy' : this.blink < .1 ? 'blink' : 'ok'; }
  update(b, who, w, dt, pow) {
    this.t += dt; const v = hyp(b.vx, b.vz), dizzy = b.stun > 0, how = b.how, q = b.stun; let y = 0, rx = 0, rz = 0, spin = 0; const cinem = w.phase !== 'play';
    if (dizzy) { if (how === 'slap' || how === 'bump') { const up = clamp((.38 - q) / .38, 0, 1), T0 = how === 'slap' ? 1.98 : 1.7, dn = clamp((T0 - q) / .38, 0, 1), u = dn - up; rx = PI * (u >= 1 ? 1 : u); y = this.o.up * u + Math.sin(clamp(dn, 0, 1) * PI) * (dn < 1 ? .75 : 0) + Math.sin(up * PI) * .5; if (u >= 1) rz = Math.sin(w.t * 13) * .1; } else if (how === 'spin') spin = w.t * 17; else if (how === 'stomp') { rz = Math.sin(w.t * 26) * .07 * clamp(q, 0, 1); this.sq = lerp(this.sq, -.42 * clamp(q / 1.2, 0, 1), .3); } else rz = Math.sin(w.t * 40) * .09; }
    const ax = (b.vx - this.pv[0]) / Math.max(dt, .001), az = (b.vz - this.pv[1]) / Math.max(dt, .001); this.pv = [b.vx, b.vz]; let d = Math.atan2(b.fx, b.fz) - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw += d * (1 - Math.exp(-(this.o.turn || 16) * dt)); const c = Math.cos(this.yaw), s = Math.sin(this.yaw), lf = ax * s + az * c, ls = ax * c - az * s, A = this.o.acc; this.lf = lf; this.dy = d;
    this.rx = lerp(this.rx, clamp(-lf * .006 * A, -.2, .2), 1 - Math.exp(-12 * dt)); this.rz = lerp(this.rz, clamp(ls * .005 * A, -.16, .16), 1 - Math.exp(-12 * dt)); this.sqv += (-this.sq * 160 - this.sqv * 14) * dt; this.sq += this.sqv * dt; const dash = b.dash > 0 ? .16 : 0;
    this.root.position.set(b.x, y + (v > .3 && !dizzy ? Math.sin(w.t * 70) * .003 : 0), b.z); this.root.rotation.y = this.yaw + spin; this.tilt.rotation.set(this.rx + rx, 0, this.rz + rz); this.tilt.scale.set(1 - dash * .4 - this.sq * .35, 1 + this.sq, 1 + dash - this.sq * .35);
    if (this.fl) { this.fvx += (-this.fx * 90 - this.fvx * 5 - lf * .55) * dt; this.fvz += (-this.fz * 90 - this.fvz * 5 - ls * .55) * dt; this.fx += this.fvx * dt; this.fz += this.fvz * dt; this.fl.rotation.set(clamp(this.fx, -.9, .9), 0, clamp(-this.fz, -.9, .9)); this.flag.rotation.y = Math.sin(w.t * 9 + v) * .25; }
    const on = who >= 0, low = b.bat < .2, pl = low ? .35 + .65 * (Math.sin(w.t * 9) > 0 ? 1 : 0) : b.charging ? .55 + .45 * Math.sin(w.t * 6) : 1, k = on ? (b.dash > 0 ? 4.2 : 2.1) * pl : .4; this.tint(who, k * this.o.led); this.ledK = k * .16 * (this.o.glow || 1);
    this.blink -= dt; if (this.blink < 0) this.blink = 1.6 + Math.random() * 3; this.anim({ b, w, dt, v, on, low, dizzy, how, flip: rx > 2.5, who, along: b.vx * s + b.vz * c, mood: this.mood(b, on, cinem && w.phase !== 'end', dizzy, low) });
    probe(b.x, b.z, this.probe, pow); for (const m of this.mats) m.uniforms.uProbe.value.lerp(this.probe, .3);
  }
  // для картинки в меню
  still(who) { this.root.position.set(0, 0, 0); this.root.rotation.y = .5; this.tilt.rotation.set(0, 0, 0); this.tilt.scale.set(1, 1, 1); this.tint(Math.max(0, who), 1.6 * this.o.led); if (who < 0) { this.led.uniforms.uTint.value.set(1, .12, .1); this.flagM.uniforms.uTint.value.set(1, .12, .1); } const b = { dash: 0, stun: 0, bat: 1, vx: 0, vz: 0 }; for (let i = 0; i < 30; i++) this.anim({ b, w: { t: 1 }, dt: .05, v: 0, on: true, low: who < 0, dizzy: false, how: '', who: Math.max(0, who), along: 0, mood: who < 0 ? 'low' : 'ok' }); }
}
// выпученные глаза с веками
class Eyes {
  constructor(c, at, s, lid) { this.t = 0; this.L = dynMat({ rimK: .2 }); this.L.uniforms.uTint.value.set(...lid); this.L.uniforms.uTintK.value = 1; c.mats.push(this.L); this.e = at.map((p, i) => { const g = new T.Group(); g.position.set(...p); g.scale.setScalar(s); c.tilt.add(g); const m = dynMat(); c.mats.push(m); g.add(new T.Mesh(c.P.eye.g, m)); const pu = new T.Group(); pu.add(new T.Mesh(c.P.pupil.g, m)); g.add(pu); const ld = new T.Mesh(c.P.lid.g, this.L); g.add(ld); return { g, pu, ld, k: i ? 1 : -1, a: 0, z: 0 }; }); }
  set(mood, dt, dy) { this.t += dt; const q = { ok: [-.75, 0], blink: [.85, 0], sleep: [.85, 0], angry: [-.12, .5], low: [.12, -.18], happy: [-.35, -.2], dizzy: [-.9, 0] }[mood] || [-.75, 0], f = 1 - Math.exp(-26 * dt); for (const e of this.e) { e.a += (q[0] - e.a) * f; e.z += (q[1] * e.k - e.z) * f; e.ld.rotation.set(e.a, 0, e.z); if (mood === 'dizzy') e.pu.rotation.set(Math.sin(this.t * 13 + e.k) * .55, Math.cos(this.t * 13 + e.k) * .55, 0); else e.pu.rotation.set(-.28, clamp(-dy * .9, -.5, .5), 0); } }
}
export class Robot extends Car {
  constructor(P) {
    super(P); this.add('bot_body'); this.add('bot_ring', this.tilt, this.led); this.br = ['L', 'R'].map(k => this.add('bot_brush' + k, this.tilt, this.mat, ...P['bot_brush' + k].p));
    this.cv = document.createElement('canvas'); this.cv.width = 128; this.cv.height = 76; this.tx = new T.CanvasTexture(this.cv); this.tx.colorSpace = T.SRGBColorSpace; const f = new T.Mesh(new T.PlaneGeometry(.31, .184), new T.MeshBasicMaterial({ map: this.tx, transparent: true })); f.rotation.x = -PI / 2; f.rotation.z = PI; f.position.set(0, .1695, .175); this.tilt.add(f); this.md = '';
  }
  draw(mood, who) {
    if (mood === this.md && who === this.who) return; this.md = mood; this.who = who; const x = this.cv.getContext('2d'), c = who < 0 ? '#8f9bb0' : CSS[who]; x.clearRect(0, 0, 128, 76); x.fillStyle = c; x.strokeStyle = c; x.lineWidth = 9; x.lineCap = 'round'; x.lineJoin = 'round'; x.shadowColor = c; x.shadowBlur = 8;
    for (const s of [-1, 1]) { const X = 64 + s * 31, Y = 38; x.beginPath(); if (mood === 'ok') { x.roundRect(X - 12, Y - 19, 24, 38, 11); x.fill(); } else if (mood === 'blink' || mood === 'sleep') { x.moveTo(X - 13, Y + 2); x.quadraticCurveTo(X, Y + 11, X + 13, Y + 2); x.stroke(); } else if (mood === 'angry') { x.moveTo(X - 14, Y - s * 11 - 3); x.lineTo(X + 14, Y + s * 11 - 3); x.lineTo(X + 12, Y + 17); x.lineTo(X - 12, Y + 17); x.closePath(); x.fill(); } else if (mood === 'dizzy') { x.moveTo(X - 11, Y - 11); x.lineTo(X + 11, Y + 11); x.moveTo(X + 11, Y - 11); x.lineTo(X - 11, Y + 11); x.stroke(); } else if (mood === 'happy') { x.moveTo(X - 13, Y + 8); x.quadraticCurveTo(X, Y - 18, X + 13, Y + 8); x.stroke(); } else if (mood === 'low') { x.roundRect(X - 12, Y - 2, 24, 18, 8); x.fill(); } }
    this.tx.needsUpdate = true;
  }
  anim(s) { this.spin += s.dt * (s.who < 0 ? 0 : s.dizzy ? 22 : 8 + s.v * 5); this.br[0].rotation.y = -this.spin; this.br[1].rotation.y = this.spin; this.draw(s.mood, s.who); }
}
class Wheels { constructor(c, n, at) { this.c = c; this.w = at.map(([x, y, z, f, r]) => { const g = new T.Group(); g.position.set(x, y, z); c.tilt.add(g); const m = c.add(n, g); return { g, m, f, r }; }); } roll(s, k) { for (const q of this.w) { q.m.rotation.x += s.along * s.dt / q.r * (s.flip ? 3 : 1); if (q.f) q.g.rotation.y += (clamp(k, -.55, .55) - q.g.rotation.y) * (1 - Math.exp(-14 * s.dt)); } } }
export class Cart extends Car {
  constructor(P) { super(P, { up: .5, acc: 1.7, flag: [-.24, .5, -.44], turn: 11 }); this.add('cart_body'); this.add('cart_ring', this.tilt, this.led); this.eyes = new Eyes(this, [[-.125, .335, .385], [.125, .335, .385]], .98, [.05, .16, .34]); this.wh = new Wheels(this, 'cart_wheel', [[-.31, .105, .27, 1, .105], [.31, .105, .27, 1, .105], [-.31, .105, -.27, 0, .105], [.31, .105, -.27, 0, .105]]); }
  anim(s) { this.eyes.set(s.mood, s.dt, this.dy); this.wh.roll(s, this.dy * 1.4); if (!s.dizzy && s.v > .8) this.tilt.rotation.z += Math.sin(this.t * 31) * .012 * Math.min(1, s.v / 5); }
}
export class Buggy extends Car {
  constructor(P) { super(P, { up: .4, acc: 1.9, flag: [-.13, .2, -.28], turn: 13 }); this.tilt.parent.scale.setScalar(1.14); this.add('car_body'); this.add('car_ring', this.tilt, this.led); this.eyes = new Eyes(this, [[-.088, .262, .2], [.088, .262, .2]], .82, [.27, .72, .02]); this.wh = new Wheels(this, 'car_wheel', [[-.255, .13, .22, 1, .13], [.255, .13, .22, 1, .13], [-.255, .13, -.22, 0, .13], [.255, .13, -.22, 0, .13]]); }
  anim(s) { this.eyes.set(s.mood, s.dt, this.dy); this.wh.roll(s, this.dy * 1.6); if (s.b.dash > 0) this.tilt.rotation.x -= .16; }
}
export class Goose extends Car {
  constructor(P) {
    super(P, { up: .62, acc: .8, flag: null, led: .16, glow: .45, turn: 15 }); const piv = (n, par, base = [0, 0, 0]) => { const g = new T.Group(), p = P[n].p; g.position.set(p[0] - base[0], p[1] - base[1], p[2] - base[2]); par.add(g); return g; }; this.body = new T.Group(); this.tilt.add(this.body); this.add('goose_body', this.body); const N = P.goose_neck.p, H = P.goose_head.p; this.nk = piv('goose_neck', this.body); this.add('goose_neck', this.nk); this.add('goose_scarf', this.nk, this.led); this.hd = piv('goose_head', this.nk, N); this.add('goose_head', this.hd); this.bw = this.add('goose_brow', this.hd); this.jw = piv('goose_jaw', this.hd, H); this.add('goose_jaw', this.jw);
    this.wg = ['L', 'R'].map(k => { const g = piv('goose_wing' + k, this.body); this.add('goose_wing' + k, g); return g; }); this.lg = ['L', 'R'].map(k => { const g = piv('goose_leg' + k, this.tilt); this.add('goose_leg' + k, g); return g; }); this.ph = 0; this.n = 0; this.h = 0; this.j = 0; this.fp = 0; this.sit = 0; this.honk = 0;
  }
  anim(s) {
    const f = 1 - Math.exp(-13 * s.dt), b = s.b, run = Math.min(1, s.v / 5), dash = b.dash > 0; this.ph += s.dt * (3 + s.v * 3.4) * (s.v > .25 ? 1 : 0); this.honk = Math.max(0, this.honk - s.dt); let n = .12 + run * .5, h = -.05 - run * .42, j = 0, fp = 0, sit = 0;
    if (dash) { n = 1.18; h = -1.08; j = .5; fp = 1; } else if (s.mood === 'sleep') { n = 1.0; h = .55; sit = 1; } else if (s.dizzy) { n = .5 + Math.sin(this.t * 9) * .35; h = Math.sin(this.t * 11) * .5; j = .35; fp = s.flip ? .7 : .25; } else if (b.charging) { n = 1.35 + Math.sin(this.t * 11) * .22; h = .1; j = Math.sin(this.t * 22) > 0 ? .3 : 0; } else if (s.low) { n = .75; h = .35; } else if (s.v < .4) { h += Math.sin(this.t * 1.7) * .12; } if (this.honk > 0) { j = .55; h -= .25; }
    this.n += (n - this.n) * f; this.h += (h - this.h) * f; this.j += (j - this.j) * (1 - Math.exp(-30 * s.dt)); this.fp += (fp - this.fp) * f; this.sit += (sit - this.sit) * f; this.nk.rotation.set(this.n, clamp(this.dy * .5, -.5, .5), 0); this.hd.rotation.set(this.h, s.dizzy ? Math.sin(this.t * 8) * .6 : clamp(this.dy * .5, -.5, .5), 0); this.jw.rotation.x = this.j; const flap = Math.sin(this.t * 34) * .55 + .75; this.wg[0].rotation.z = -this.fp * flap; this.wg[1].rotation.z = this.fp * flap;
    const st = s.v > .25 && !s.dizzy ? Math.min(1, s.v / 2.5) : 0, a = Math.sin(this.ph); const kick = s.flip ? Math.sin(this.t * 24) : 0; this.lg[0].rotation.x = a * .75 * st + kick * .8; this.lg[1].rotation.x = -a * .75 * st - kick * .8; this.lg.forEach(g => { g.visible = this.sit < .6; }); this.body.position.y = Math.abs(Math.cos(this.ph)) * .035 * st - this.sit * .14; this.body.rotation.z = a * .13 * st; const low = s.low || s.mood === 'low'; this.bw.rotation.x = 0; this.bw.position.y = low ? -.012 : 0; this.bw.visible = !low;
  }
}
export const CARS = { robot: Robot, cart: Cart, car: Buggy, goose: Goose };
