// Братья: сборка из частей и вся анимация (кодом, без записанных клипов).
import { T, dynMat, probe } from './gfx.js';
const lerp = (a, b, k) => a + (b - a) * k, PI = Math.PI;
export const COL = [[1, .30, .055], [.03, .52, .76]];      // оранжевый и голубой в линейном цвете
export const CSS = ['#ff8a3d', '#35c9e8'];
const KEYS = ['y', 'px', 'py', 'pz', 'hx', 'hy', 'hz', 'aLx', 'aLz', 'aLe', 'aRx', 'aRz', 'aRe', 'lLx', 'lLz', 'lLk', 'lRx', 'lRz', 'lRk', 'sq'];
export class Hero {
  constructor(P, pre, idx) {
    this.i = idx; this.mat = dynMat({ rim: COL[idx], rimK: .5 }); const m = (n, par, x, y, z) => { const q = P[pre + '_' + n]; const o = new T.Mesh(q.g, this.mat); const g = new T.Group(); g.position.set(x, y, z); g.add(o); par.add(g); g.mesh = o; return g; }; const pv = n => P[pre + '_' + n].p;
    this.root = new T.Group(); this.spin = new T.Group(); this.root.add(this.spin); this.core = new T.Group(); this.core.position.y = .4; this.spin.add(this.core);
    const B = pv('body'); const at = (n, par, pp) => { const p = pv(n); return m(n, par, p[0] - pp[0], p[1] - pp[1], p[2] - pp[2]); };
    this.body = m('body', this.core, 0, 0, 0); this.head = at('head', this.core, B); const H = pv('head');
    this.eyes = ['L', 'R'].map(k => at('eye' + k, this.head, H)); this.brows = ['L', 'R'].map(k => at('brow' + k, this.head, H)); this.mouth = { smile: at('mSmile', this.head, H), sad: at('mSad', this.head, H), open: at('mOpen', this.head, H) };
    this.arm = ['L', 'R'].map(k => at('arm' + k, this.core, B)); this.fore = ['L', 'R'].map((k, j) => at('fore' + k, this.arm[j], pv('arm' + k)));
    this.leg = ['L', 'R'].map(k => at('leg' + k, this.core, B)); this.shin = ['L', 'R'].map((k, j) => at('shin' + k, this.leg[j], pv('leg' + k)));
    this.phone = new T.Group(); const ph = new T.Mesh(P.phone.g, dynMat()); this.phone.add(ph); this.glow = new T.Mesh(new T.PlaneGeometry(.058, .118), new T.MeshBasicMaterial({ color: 0x9fe8ff })); this.glow.position.z = .0072; this.phone.add(this.glow); this.phone.position.set(0, -.2, .05); this.fore[1].add(this.phone); this.phone.visible = false;
    this.p = {}; this.v = {}; for (const k of KEYS) this.p[k] = this.v[k] = 0; this.ph = 0; this.blink = 1 + Math.random() * 3; this.yaw = 0; this.face = 'smile'; this.brow = 0; this.t = Math.random() * 9; this.look = { x: 0, y: 0 }; this.squash = 0; this.sqv = 0; this.lastY = 0; this.wasAir = false;
    this.probe = new T.Vector3();
  }
  tint(k, c) { this.mat.uniforms.uTintK.value = k; if (c) this.mat.uniforms.uTint.value.set(...c); }
  // s: {mode, x, y, z, fx, fz, sp, vy, t…}
  update(s, dt, pow) {
    this.t += dt; const t = this.t, g = {}; for (const k of KEYS) g[k] = 0; let K = 14, face = 'smile', brow = 0, eye = 1, phone = false; const run = s.sp || 0;
    const sway = Math.sin(t * 2.1); g.y = sway * .006; g.aLz = -.12; g.aRz = .12; g.aLe = g.aRe = .18; let hard = false;
    let yawT = Math.atan2(s.fx, s.fz);
    if (s.mode === 'sit') { // на троне, с телефоном
      K = 9; g.y = .075; g.px = -.1 + Math.sin(t * 1.3) * .015; g.lLx = g.lRx = 1.45; g.lLk = g.lRk = 1.35 + 0; const sw = Math.sin(t * 5.2) * .18; g.lLk += sw; g.lRk -= sw; g.lLz = -.1; g.lRz = .1; g.aLx = g.aRx = .95; g.aLe = g.aRe = 1.15; g.aLz = .32; g.aRz = -.32; g.hx = .34; phone = true; face = 'smile';
      if (s.worry > 0) { const w = s.worry; g.hx = lerp(.34, -.05, w); g.hy = lerp(0, -.75, w); brow = -.5 * w; face = w > .45 ? 'open' : 'sad'; g.px += Math.sin(t * 34) * .02 * w; g.y += Math.abs(Math.sin(t * 17)) * .015 * w; }
      if (s.glad > 0) { face = 'open'; brow = .3; g.y += Math.abs(Math.sin(t * 14)) * .03; }
      if (s.ang > 0) { brow = .5; }
    } else if (s.mode === 'kick') { K = 30; const u = s.u; g.px = -.6; g.aLx = 2.4 + Math.sin(t * 26) * .7; g.aRx = 2.4 - Math.sin(t * 26) * .7; g.aLz = -.9; g.aRz = .9; g.aLe = g.aRe = .3; g.lLx = .9 + Math.sin(t * 24) * .6; g.lRx = .9 - Math.sin(t * 24) * .6; g.lLk = .7; g.lRk = .7; face = 'open'; brow = -.6; }
    else if (s.mode === 'down') { // лежит
      const q = s.u; const up = Math.max(0, 1 - q / .32); K = q > .8 ? 20 : 12; const fl = 1 - up; g.px = -1.5 * fl; g.y = -.2 * fl; g.aLz = -1.25 * fl - .12; g.aRz = 1.25 * fl + .12; g.aLx = .2; g.aRx = .2; g.lLx = .35 * fl; g.lRx = .1 * fl; g.lLz = -.25 * fl; g.lRz = .25 * fl; g.lLk = .3 * fl; g.hx = .1; g.hz = Math.sin(t * 5) * .12 * fl; face = 'open'; brow = -.5; eye = .55 + .2 * Math.sin(t * 9); if (s.air) { g.lLx = 1.1; g.lRx = .7; g.aLx = 1.9; g.aRx = 2.3; }
    } else if (s.mode === 'win') { const b = Math.abs(Math.sin(t * 6.2)); g.y = b * .16; g.aLx = g.aRx = 2.85; g.aLz = -.25 - Math.sin(t * 12.4) * .2; g.aRz = .25 + Math.sin(t * 12.4) * .2; g.aLe = g.aRe = .15; g.lLk = g.lRk = (1 - b) * .35; g.lLx = g.lRx = (1 - b) * .22; g.hz = Math.sin(t * 6.2) * .12; g.py = Math.sin(t * 3.1) * .3; face = 'open'; brow = .5; }
    else if (s.mode === 'lose') { K = 6; g.px = .28; g.hx = .4; g.hy = Math.sin(t * 1.5) * .25; g.aLx = g.aRx = .1; g.aLe = g.aRe = .05; g.y = -.02; face = 'sad'; brow = -.7; }
    else if (s.mode === 'air') { K = 22; const up = s.vy > 0; g.px = up ? .12 : -.05; g.lLx = up ? 1.0 : .55; g.lRx = up ? .55 : .8; g.lLk = up ? 1.3 : .6; g.lRk = up ? 1.0 : .8; g.aLx = up ? 2.0 : 1.2; g.aRx = up ? 2.0 : 1.2; g.aLz = -.75; g.aRz = .75; face = 'open'; brow = .3; g.sq = up ? -.06 : .0; }
    else { // стоит, идёт, бежит
      const r = Math.min(1, run / 4.2); this.ph += dt * (5.5 + run * 2.35) * (run > .25 ? 1 : 0); const a = Math.sin(this.ph), c = Math.cos(this.ph);
      if (run > .25) { K = 26; const w = .35 + .65 * r; g.lLx = a * 1.0 * w; g.lRx = -a * 1.0 * w; g.lLk = Math.max(0, -c) * 1.35 * w + .12; g.lRk = Math.max(0, c) * 1.35 * w + .12; g.aLx = -a * 1.05 * w; g.aRx = a * 1.05 * w; g.aLe = g.aRe = 1.15 * w + .15; g.px = .2 * r; g.y = Math.abs(c) * .055 * r - .012; g.pz = a * .055 * r; g.py = a * .1 * r; g.hx = -.12 * r; g.hz = -a * .04; }
      else { this.ph = 0; g.hy = Math.sin(t * .7) * .3; g.hx = Math.sin(t * .9) * .04; }
      if (s.mode === 'knock') { K = 24; const b = Math.sin(t * 15); g.px = .1 + Math.max(0, b) * .07; g.aRx = 1.75 + b * .55; g.aRz = .1; g.aRe = 1.0 - b * .45; g.aLx = .4; g.aLe = .9; g.hx = -.12; g.hy = 0; face = Math.sin(t * 4.4) > -.2 ? 'open' : 'sad'; brow = .75; }
      if (s.mode === 'unlock') { K = 18; g.px = .22; g.aRx = 1.25; g.aRe = .35; g.aRz = -.15; g.aLx = 1.0; g.aLe = .8; g.aLz = .2; g.py = Math.sin(t * 24) * .04; g.hx = .22; g.hy = 0; brow = .8; face = 'smile'; }
      if (s.carry && s.mode !== 'unlock') { g.aLx = g.aRx = 2.95; g.aLe = g.aRe = .12; g.aLz = -.16; g.aRz = .16; if (run > .25) { g.aLx += a * .08; g.aRx -= a * .08; } face = 'open'; brow = .4; }
      if (s.slow) { g.px += .15; face = 'sad'; brow = -.6; g.hz += Math.sin(t * 10) * .1; }
      if (s.mode === 'tackle') { K = 30; g.px = 1.05; g.y = -.14; g.aLx = g.aRx = 2.7; g.lLx = -.3; g.lRx = -.5; g.lLk = g.lRk = .3; g.hx = -.8; face = 'open'; brow = .8; }
      if (s.mode === 'freeze') { g.aLz = -.7; g.aRz = .7; g.aLe = g.aRe = .9; g.lLx = .5; g.lLk = .9; g.hx = 0; g.hy = Math.sin(t * 7) * .05; face = 'sad'; brow = -.8; K = 30; }
    }
    if (s.fear) { brow = -.5; if (face === 'smile') face = 'sad'; }
    const k = 1 - Math.exp(-K * dt), P = this.p; for (const n of KEYS) P[n] += (g[n] - P[n]) * k;
    // приземление «пружинит»
    if (this.wasAir && s.mode !== 'air' && s.mode !== 'kick') this.sqv = -2.2; this.wasAir = s.mode === 'air' || s.mode === 'kick'; this.sqv += (-this.squash * 190 - this.sqv * 16) * dt; this.squash += this.sqv * dt; const q = Math.max(-.25, Math.min(.2, this.squash + (s.mode === 'air' ? .03 : 0)));
    let d = yawT - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw += d * (1 - Math.exp(-(s.mode === 'kick' ? 30 : 15) * dt));
    this.root.position.set(s.x, s.y || 0, s.z); this.root.rotation.y = this.yaw; this.spin.rotation.x = s.flip || 0; this.spin.position.y = s.flip !== undefined ? .5 * (1 - Math.cos(s.flip)) : 0; this.spin.scale.set(1 - q * .5, 1 + q, 1 - q * .5);
    this.core.position.y = .4 + P.y; this.core.rotation.set(P.px, P.py, P.pz, 'YXZ'); this.head.rotation.set(P.hx, P.hy + this.look.y, P.hz, 'YXZ');
    for (let j = 0; j < 2; j++) { const n = j ? 'R' : 'L'; this.arm[j].rotation.set(-P['a' + n + 'x'], 0, P['a' + n + 'z']); this.fore[j].rotation.x = -P['a' + n + 'e']; this.leg[j].rotation.set(-P['l' + n + 'x'], 0, P['l' + n + 'z']); this.shin[j].rotation.x = P['l' + n + 'k']; }
    this.blink -= dt; let bl = 1; if (this.blink < .12) { bl = Math.abs(this.blink - .06) / .06; if (this.blink < 0) this.blink = 1.5 + Math.random() * 3; } for (const e of this.eyes) { e.scale.y = Math.max(.08, bl * eye); }
    this.brow = lerp(this.brow, brow, 1 - Math.exp(-16 * dt)); this.brows.forEach((b, j) => { b.rotation.z = (j ? 1 : -1) * this.brow * .5; b.position.y += 0; b.scale.y = 1; b.mesh.position.y = Math.max(-.02, this.brow < 0 ? -this.brow * .02 : -this.brow * .012); });
    for (const n in this.mouth) this.mouth[n].visible = n === face; if (face === 'open') this.mouth.open.scale.setScalar(s.mode === 'knock' ? 1 + Math.max(0, Math.sin(t * 15)) * .35 : 1.05);
    this.phone.visible = phone; probe(s.x, s.z, this.probe, pow); const U = this.mat.uniforms.uProbe.value; U.lerp(this.probe, .25); this.mat.uniforms.uRimK.value = .42 + .5 * (1 - pow);
  }
}
