// Гранаты: бросок, полёт, взрыв, вспышка и дым. Живут в мире W (world.js), поэтому одинаково работают и против дронов, и против людей.
// Бросок — событие в журнале боя, так что летит и срабатывает он на всех телефонах в один и тот же миг общего времени.
import { T, V3, U, image } from './gfx.js';
import { FLOOR, dir, bear, wrap, clamp, rr, R, now } from './world.js';
export const FUSE = { he: 1500, fl: 1350, sm: 1200 }, LIFE = 14, HE = 98, HR = 3.7; // мс от броска до срабатывания; сколько секунд стоит дым; урон в центре и радиус взрыва, м
const SIZE = { he: .15, fl: .17, sm: .18 }, Z0 = V3();
/** Кто где стоит. У каждого телефона свои оси, поворот между ними находится, когда двое видят друг друга: направления тогда смотрят ровно навстречу */
export class Space {
  constructor() { this.m = []; this.h = []; this.a = []; }
  /** я вижу игрока i: угол и метры */
  see(i, t, b, r) { this.m[i] = { t, b, r }; this.link(i); }
  /** игрок i видел меня */
  hear(i, t, b, r) { this.h[i] = { t, b, r }; this.link(i); }
  link(i) { const m = this.m[i], h = this.h[i]; if (!m || !h || Math.abs(m.t - h.t) > 500) return; const a = wrap(m.b + Math.PI - h.b), o = this.a[i]; this.a[i] = o === undefined ? a : wrap(o + wrap(a - o) * .3); }
  /** точка X из осей игрока i — в мои; null, если непонятно, где он */
  map(i, X, t) {
    const m = this.m[i], h = this.h[i], q = o => o && t - o.t < 8000 ? 1 / (150 + Math.max(0, t - o.t)) : 0, wm = q(m), wh = q(h); let a = this.a[i]; if (!wm && !wh) return null; if (a === undefined) { if (!wm) return null; a = wrap(m.b + Math.PI - bear(X)); } // оси ещё не сверены: раз кинул — значит, в мою сторону
    const c = Math.cos(a), s = Math.sin(a), o = V3(); if (wm) o.addScaledVector(dir(m.b, m.r), wm); if (wh) o.addScaledVector(dir(h.b + a, h.r), -wh); o.multiplyScalar(1 / (wm + wh)); return V3(o.x + X.x * c + X.z * s, X.y, o.z - X.x * s + X.z * c);
  }
}
export class Nades {
  /** W — мир, o: {air, boom(p, mine, t), flash(p, f), say(text)} */
  constructor(G) { this.G = G; this.L = []; this.pool = []; this.tex = {}; this.space = new Space(); this.seen = new Set(); this.hold = null; }
  async load(on) { await Promise.all(['he', 'fl', 'sm'].map(async k => { this.tex[k] = this.tex[k] || await image(`img/i_${k}.webp`, on); })); }
  begin(W, o) { this.clear(); this.W = W; this.o = o; this.space = new Space(); this.seen = new Set(); if (this.ring) this.ring.visible = false; }
  clear() { for (const n of this.L) this.drop(n); this.L = []; this.hold = null; if (this.W) { this.W.S = []; this.W.P = []; if (this.ring) this.ring.visible = false; } }
  drop(n) { if (n.o && this.W) { this.W.s.remove(n.o); this.W.O = this.W.O.filter(q => q !== n); this.pool.push(n.o); n.o = null; } }
  mesh(k) {
    let o = this.pool.pop(); if (!o) o = new T.Mesh(this.geo = this.geo || new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: null }, uS: { value: new T.Vector2(1, 1) }, uR: { value: 0 }, uAmb: U.uAmb }, vertexShader: 'varying vec2 v; uniform vec2 uS; uniform float uR; void main(){ v = uv; vec4 p = viewMatrix * vec4(modelMatrix[3].xyz, 1.); vec2 q = position.xy * uS; float s = sin(uR), c = cos(uR); p.xy += vec2(q.x * c - q.y * s, q.x * s + q.y * c); gl_Position = projectionMatrix * p; }', fragmentShader: 'precision highp float; varying vec2 v; uniform sampler2D t; uniform vec3 uAmb; void main(){ vec4 k = texture2D(t, vec2(v.x, 1. - v.y)); gl_FragColor = vec4(k.rgb * min(1.15, .42 + .4 * dot(uAmb, vec3(.333))) * k.a, k.a); }' })), o.frustumCulled = false, o.renderOrder = 5;
    const t = this.tex[k], u = o.material.uniforms; u.t.value = t; const a = t && t.image ? t.image.width / t.image.height : .6; u.uS.value.set(SIZE[k] * a / 2, SIZE[k] / 2); return o;
  }
  /* ---------- куда ---------- */
  /** точка, куда упадёт граната, если бросить сейчас */
  aim(k) {
    const W = this.W, G = this.G, ray = W.ray(), b = bear(ray), pit = Math.asin(clamp(ray.y, -1, 1)); if (this.o.air) { let g = null, m = .30; for (const d of W.L) if (d.st !== 'fall' && d.z > .4) { const l = Math.hypot(d.x, d.y); if (l < m) { m = l; g = d; } } if (g) return { X: g.p.clone().addScaledVector(g.v, .4), air: 1 }; if (pit < -.42) return { X: dir(b, clamp(-FLOOR / Math.tan(-pit), .5, 5), FLOOR + .05) }; return { X: ray.multiplyScalar(k === 'sm' ? 2.3 : 3.2), air: 1 }; }
    let g = null, m = .38; const t = now(); for (const q of this.o.zm ? this.o.zm.near().map(z => ({ ...z, t })) : this.space.m) if (q && t - q.t < 1500) { const a = Math.abs(wrap(b - q.b)); if (a < m) { m = a; g = q; } } // кто-то под прицелом или рядом — кидаем к нему, дым — чуть перед ним
    return { X: dir(b, g ? this.o.zm ? clamp(g.r, k === 'sm' ? 2.3 : 1.2, 11) : clamp(g.r - { sm: 1.5, fl: 1, he: .5 }[k], .7, 9) : pit < -.15 ? clamp(-FLOOR / Math.tan(-pit), .5, 8) : 3.2, FLOOR + .05) };
  }
  hand() { return this.W.v.set(-.17, -.20, -.42).applyQuaternion(this.W.q).clone(); }
  /** полетела: from, to — в моих осях, t0 — общее время броска */
  add(k, f, t0, from, to, q = {}) { const l = from && to ? from.distanceTo(to) : 0, n = { k, f, t0, from, to, l, fl: 300 + l * 85, air: q.air, mine: !!q.mine, p: V3(), sp: rr(7, 13) * (R() < .5 ? -1 : 1), tr: 0, e: q.e, X: q.X }; n.at = t0 + (n.air ? n.fl : FUSE[k]); if (from && to) this.show(n); this.L.push(n); return n; }
  show(n) { n.p.copy(n.from); n.o = this.mesh(n.k); n.o.position.copy(n.p); this.W.s.add(n.o); this.W.O.push(n); }
  /** броски из журнала. me — моё место */
  scan(log, me, T) {
    for (const e of log.L) { if (e.p !== 5 || e.r !== 1 || this.seen.has(e)) continue; this.seen.add(e); const x = e.x || [], X = V3(x[0] || 0, x[1] || 0, x[2] || 0), age = T - e.t; if (e.f === me) { this.add(e.w, me, e.t, this.hand(), X, { mine: 1, e, X }); this.G.snd.play('swap', .7, 1.15); continue; }
      const b = x[3 + me * 2], r = x[4 + me * 2]; if (r > 0) this.space.hear(e.f, now() - age, b, r); if (e.w !== 'sm' && age > 3000) continue; const n = this.add(e.w, e.f, e.t, null, null, { e, X }); this.place(n); }
  }
  /** чужой бросок: перевести в мои оси, как только понятно, где бросавший */
  place(n) { const t = now(), a = this.space.map(n.f, Z0, t), b = this.space.map(n.f, n.X, t); if (!a || !b) return false; a.y = -.1; n.from = a; n.to = b; n.l = a.distanceTo(b); n.fl = 300 + n.l * 85; if (!n.done) this.show(n); return true; }
  /* ---------- кадр ---------- */
  step(t, dt, now_) {
    const W = this.W, G = this.G; for (let i = this.L.length - 1; i >= 0; i--) { const n = this.L[i], s = now_ - n.t0; if (!n.to && !this.place(n)) { if (now_ >= n.at && n.k !== 'sm') { this.L.splice(i, 1); this.pop(n, null, now_); } else if (s > 9000) this.L.splice(i, 1); continue; }
      if (now_ >= n.at) { this.L.splice(i, 1); if (n.o) this.where(n, n.at - n.t0); else n.p.copy(n.to); this.drop(n); this.pop(n, n.p.clone(), now_); continue; } if (!n.o) continue; const was = n.gr; this.where(n, s); n.o.position.copy(n.p); n.o.material.uniforms.uR.value += n.sp * dt * (n.gr ? .35 : 1); if (n.gr && !was) { G.snd.any('clank', 2, clamp(1.1 / (.5 + n.p.length()), .12, .7), .08); if (!n.mine && !this.o.zm && n.k === 'he' && n.p.length() < 3.4) this.o.say && this.o.say('Граната!'); } n.tr -= dt; if (!n.gr && n.tr <= 0) { n.tr = .035; W.part(n.p, Z0, .32, .02, [.5, .5, .52], .28, { gr: 1.4 }); } }
    if (this.hold) this.mark();
  }
  /** где граната через s мс после броска: дуга, потом пара отскоков */
  where(n, s) { const k = clamp(s / n.fl, 0, 1); n.p.copy(n.from).lerp(n.to, k); n.p.y += 4 * (.22 + n.l * .055) * k * (1 - k); n.gr = !n.air && k >= 1; if (n.gr) { const u = (s - n.fl) / 1000, l = Math.max(.01, Math.hypot(n.to.x - n.from.x, n.to.z - n.from.z)), d = .45 * (1 - Math.exp(-u * 3.4)); n.p.x += (n.to.x - n.from.x) / l * d; n.p.z += (n.to.z - n.from.z) / l * d; n.p.y += Math.abs(Math.sin(u * 7.2)) * .26 * Math.exp(-u * 3.6); } }
  /** сработала. p — где (null — неизвестно, слышно только звук) */
  pop(n, p, T_) {
    const W = this.W, G = this.G, S = G.snd, l = p ? p.length() : 4, v = clamp(1.9 / (.7 + l * .55), .3, 1); n.done = 1;
    if (n.k === 'sm') { if (!p) return; p.y = n.air ? p.y : -.30; const age = Math.max(0, (T_ - n.at) / 1000); if (age > LIFE - 2) return; W.puff(p, LIFE, age); S.play('hiss', v * .8); if (this.o.air) return; } else if (n.k === 'he') { if (p) { p.y = Math.max(p.y, FLOOR + .12); W.boom(p, 1.9); W.smoke(p, 8, 2.1); W.sparks(p, 16, 2.2, [1, .7, .35]); } S.play('he', v); G.cam.shake = [(R() - .5) * 60 * v * v, (R() - .5) * 46 * v * v]; this.o.boom(p, n); } else { if (p) { W.part(p, Z0, .16, .9, [.9, .95, 1], -3); W.part(p, Z0, .4, .5, [.6, .75, 1], -1.6); W.sparks(p, 22, 1.7, [1, 1, 1]); W.smoke(p, 4, 1.1); } S.play('bang', v); this.o.flash(p, n); }
  }
  /* ---------- примерка броска ---------- */
  mark() {
    if (!this.ring) { this.ring = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { uT: U.uT }, vertexShader: 'varying vec2 v; void main(){ v = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'precision highp float; varying vec2 v; uniform float uT; void main(){ float r = length(v), a = atan(v.y, v.x), w = fwidth(r) * 1.5; float k = smoothstep(.90 - w, .90, r) * smoothstep(1., 1. - w, r) * step(.30, fract(a * 1.9099 + uT * .7)); k = max(k, smoothstep(.06 + w, .06, r)); k = max(k, .10 * smoothstep(.9, .88, r)); gl_FragColor = vec4(vec3(.776, .96, .169) * k, k); }' })); this.ring.frustumCulled = false; this.ring.renderOrder = 9; this.W.s.add(this.ring); }
    const W = this.W, k = this.hold, a = this.aim(k), g = this.ghost = this.ghost || { p: V3() }; if (this.ring.parent !== W.s) W.s.add(this.ring); g.from = this.hand(); g.to = a.X; g.air = a.air; g.l = g.from.distanceTo(a.X); g.fl = 1; W.dots.length = 0; for (let i = 2; i < 13; i++) { this.where(g, i / 13); W.dots.push(g.p.clone()); } // пунктир до места и кольцо там, где сработает
    this.ring.visible = true; this.ring.position.copy(a.X); if (this.o.zm) { this.ring.quaternion.setFromAxisAngle(V3(1, 0, 0), -Math.PI / 2); this.ring.scale.setScalar({ sm: 1.5, he: 1.6, fl: 1.1 }[k]); W.show = 1; return; } if (!a.air) { const h = Math.hypot(a.X.x, a.X.z) || 1; this.ring.position.set(a.X.x * (1 + .45 / h), -.32, a.X.z * (1 + .45 / h)); } this.ring.quaternion.copy(W.q); this.ring.scale.setScalar({ sm: .95, he: .6, fl: .42 }[k] * (a.air && k !== 'sm' ? .8 : 1)); W.show = 1;
  }
  unhold() { this.hold = null; if (this.ring) this.ring.visible = false; if (this.W) { this.W.show = 0; this.W.dots.length = 0; } }
  /** урон хаешки игроку i по тому, где я его видел последним */
  hurt(p, i) { const m = this.space.m[i]; if (!m || !p || now() - m.t > 2500) return 0; const d = dir(m.b, m.r, -.35).distanceTo(p); return d < HR ? Math.round(HE * (1 - d * d / (HR * HR))) : 0; }
}
