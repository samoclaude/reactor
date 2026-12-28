// Мир, привязанный к комнате: камера по датчику поворота, искры, дым, взрывы и облака смока. На нём стоят и дроны, и гранаты в бою.
// Метры, игрок в нуле, Y вверх. Экранные координаты, как в eye.js: доли высоты экрана от перекрестья, вниз и вправо плюс.
import { T, V3, U } from './gfx.js';
import { puff, cloud } from './tex.js';
export const R = Math.random, rr = (a, b) => a + R() * (b - a), clamp = (v, a, b) => v < a ? a : v > b ? b : v, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), now = () => performance.now(), LAG = 85; // LAG — на столько мс картинка камеры отстаёт от датчиков
export const FLOOR = -1.35; // телефон держат примерно на такой высоте над полом
/** точка по углу: 0 — «вперёд» датчика, плюс — влево; r метров, высота y */
export const dir = (a, r = 1, y = 0, o = V3()) => o.set(-Math.sin(a) * r, y, -Math.cos(a) * r), bear = v => Math.atan2(-v.x, -v.z);
const OVER = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
const inst = (N, L, m) => { const q = new T.PlaneGeometry(2, 2), g = new T.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); for (const [k, n] of L) { const a = new T.InstancedBufferAttribute(new Float32Array(N * n), n); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); } g.instanceCount = 0; const o = new T.Mesh(g, m); o.frustumCulled = false; return o; };
export const PUFFS = 22, CR = 1.25; // клубов в облаке и его радиус
export class World {
  constructor(G) { this.G = G; this.s = new T.Scene(); this.c = new T.PerspectiveCamera(33, 2, .08, 40); this.q = new T.Quaternion(); this.qi = new T.Quaternion(); this.tq = new T.Quaternion(); this.v = V3(); this.v2 = V3(); this.v3 = V3(); this.P = []; this.S = []; this.O = []; this.show = 0; this.dots = []; this.f = 1.7; this.mkP(); this.mkS(); this.reset(); }
  reset() { this.P = []; this.S = []; this.show = 0; this.dots = []; this.yaw = null; this.flat = false; this.sq = 0; this.t0 = now(); for (const o of this.O) this.s.remove(o.o); this.O = []; }
  /* ---------- взгляд ---------- */
  /** камера мира смотрит туда же, куда телефон. Нет датчиков — мир прибит к экрану (flat) */
  look(t, dt) {
    const G = this.G, f = G.fakeQ, q = f || G.mo.quatAt(t - LAG); if (q) { if (this.flat) { this.flat = false; this.yaw = null; this.sq = 0; } this.tq.set(...q); if (!this.sq) { this.q.copy(this.tq); this.sq = 1; } else { const deg = this.q.angleTo(this.tq) * 57.3; this.q.slerp(this.tq, 1 - Math.exp(-dt * (9 + deg * 22))); } } else if (t - this.t0 > 900 && !this.sq && !this.flat) { this.flat = true; this.q.identity(); } if (this.yaw === null && (q || this.flat)) this.yaw = this.head();
    this.qi.copy(this.q).invert(); const z = G.cam.z * (1 + (G.cam.kick || 0)); this.f = G.eye.F * z; this.c.quaternion.copy(this.q); this.c.fov = 2 * Math.atan(.5 / this.f) * 57.2958; this.c.aspect = G.w / G.h; this.c.updateProjectionMatrix(); if (G.cam.shake) { const [a, b] = G.rot ? [G.cam.shake[1], -G.cam.shake[0]] : G.cam.shake; this.c.projectionMatrix.elements[8] -= 2 * a / G.w; this.c.projectionMatrix.elements[9] += 2 * b / G.h; this.c.projectionMatrixInverse.copy(this.c.projectionMatrix).invert(); } this.c.updateMatrixWorld(true); return this.yaw !== null;
  }
  /** куда смотрит камера: угол вокруг вертикали */
  head() { return bear(this.v.set(0, 0, -1).applyQuaternion(this.q)); }
  /** луч из точки экрана */
  ray(x = 0, y = 0, o = V3()) { return o.set(x / this.f, -y / this.f, -1).normalize().applyQuaternion(this.q); }
  /** где точка на экране: x, y — в высотах экрана от центра, z — метры вперёд */
  proj(p, o = {}) { const v = this.v2.copy(p).applyQuaternion(this.qi), z = -v.z; o.vx = v.x; o.vy = v.y; o.z = z; const k = this.f / Math.max(.05, z); o.x = v.x * k; o.y = -v.y * k; o.k = k; return o; }
  /* ---------- искры, дым, шары ---------- */
  mkP() {
    this.N = 260; this.pm = inst(this.N, [['ipos', 4], ['icol', 4], ['ivel', 3]], new T.ShaderMaterial({ ...OVER, uniforms: { t: { value: puff() }, uAmb: U.uAmb },
      vertexShader: 'attribute vec4 ipos; attribute vec4 icol; attribute vec3 ivel; varying vec2 v; varying vec4 c; void main(){ v = position.xy; c = icol; vec4 p = viewMatrix * vec4(ipos.xyz, 1.); vec2 d = (viewMatrix * vec4(ivel, 0.)).xy; float l = length(d); vec2 a = l > 1e-5 ? d / l : vec2(1., 0.); p.xy += a * position.x * (ipos.w + l) + vec2(-a.y, a.x) * position.y * ipos.w; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'precision highp float; varying vec2 v; varying vec4 c; uniform sampler2D t; uniform vec3 uAmb; void main(){ if (c.a >= 0.) { float a = texture2D(t, v * .5 + .5).a * c.a; gl_FragColor = vec4(sqrt(uAmb * c.rgb) * a, a); } else { float d = 1. - min(1., length(v)); float k = d * d; gl_FragColor = vec4((c.rgb * k + vec3(1., .92, .82) * k * k * k * 1.4) * -c.a, 0.); } }' })); this.pm.renderOrder = 6; this.s.add(this.pm);
  }
  part(p, v, T_, s, c, a, o = {}) { if (this.P.length > this.N - 40) this.P.shift(); this.P.push({ p: p.clone(), v: v.clone(), t: 0, T: T_, s, c, a, g: o.g || 0, gr: o.gr || 0, dr: o.dr || 0, st: o.st || 0 }); }
  sparks(p, n, k = 1, c = [1, .55, .2]) { for (let i = 0; i < n; i++) { const v = V3(R() - .5, R() - .35, R() - .5).normalize().multiplyScalar(rr(.8, 3.4) * k); this.part(p, v, rr(.22, .6), rr(.006, .013) * (k > 1 ? 1.4 : 1), c, -1.5, { g: 5, st: .035, dr: 1.5 }); } }
  smoke(p, n, k = 1) { for (let i = 0; i < n; i++) this.part(p, V3(R() - .5, R() * .7, R() - .5).multiplyScalar(.7 * k), rr(.5, 1.1), rr(.05, .10) * k, [.10, .10, .11], .55, { gr: 1.6, dr: 2.2 }); }
  boom(p, k = 1) { this.part(p, V3(), .13, .42 * k, [1, .72, .38], -2.4); this.part(p, V3(), .3, .26 * k, [1, .35, .08], -1.4); this.sparks(p, Math.round(20 * k), 1.2 * k); this.smoke(p, Math.round(7 * k), k); }
  /** добавить спрайты поверх частиц (шары дронов) */
  more() {}
  fxs(dt) {
    const g = this.pm.geometry, A = g.attributes, a = A.ipos.array, c = A.icol.array, w = A.ivel.array; let n = 0; const put = (p, s, col, al, v, st) => { if (n >= this.N) return; a.set([p.x, p.y, p.z, s], n * 4); c.set([col[0], col[1], col[2], al], n * 4); w.set(v ? [v.x * st, v.y * st, v.z * st] : [0, 0, 0], n * 3); n++; };
    for (let i = this.P.length - 1; i >= 0; i--) { const p = this.P[i]; p.t += dt; if (p.t >= p.T) { this.P.splice(i, 1); continue; } if (p.dr) p.v.multiplyScalar(Math.exp(-p.dr * dt)); p.v.y -= p.g * dt; p.p.addScaledVector(p.v, dt); const k = p.t / p.T, f = p.a > 0 ? Math.min(1, k * 7) * (1 - k) : 1 - k * k; put(p.p, p.s * (1 + p.gr * k), p.c, p.a * f, p.st ? p.v : null, p.st); }
    this.more(put); for (const d of this.dots) put(d, .012 + .004 * d.length(), [.776, .96, .169], -1.1); g.instanceCount = n; this.pm.visible = n > 0; if (n) for (const k of ['ipos', 'icol', 'ivel']) A[k].needsUpdate = true; this.puffs(dt);
  }
  /* ---------- облака смока ---------- */
  mkS() {
    this.ss = new T.Scene(); this.sm = inst(PUFFS * 4, [['ipos', 4], ['icol', 4]], new T.ShaderMaterial({ ...OVER, depthTest: false, uniforms: { t: { value: cloud() }, uAmb: U.uAmb },
      vertexShader: 'attribute vec4 ipos; attribute vec4 icol; varying vec2 v; varying vec4 c; void main(){ float s = sin(icol.x), k = cos(icol.x); v = position.xy * .5 + .5; c = icol; vec4 p = viewMatrix * vec4(ipos.xyz, 1.); p.xy += mat2(k, s, -s, k) * position.xy * ipos.w; c.y *= smoothstep(.12, .7, -p.z); gl_Position = projectionMatrix * p; }',
      fragmentShader: 'precision highp float; varying vec2 v; varying vec4 c; uniform sampler2D t; uniform vec3 uAmb; void main(){ vec2 q = vec2(mod(c.w, 2.), floor(c.w * .5)); vec4 k = texture2D(t, (q + clamp(v, .01, .99)) * .5); float a = k.a * c.y; vec3 l = mix(uAmb, vec3(dot(uAmb, vec3(.333))), .65); gl_FragColor = vec4(min(vec3(.97), min(vec3(1.), sqrt(l * .62 + .02)) * (k.r * .85 + .36) * c.z) * a, a); }' })); this.ss.add(this.sm);
    this.rt = new T.WebGLRenderTarget(64, 32, { depthBuffer: false }); this.cs = new T.Scene(); this.cc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2); this.cm = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ ...OVER, depthTest: false, uniforms: { t: { value: this.rt.texture }, uIn: { value: 0 }, uAmb: U.uAmb, uH: { value: [0, 1, 2].map(() => new T.Vector4(9, 9, .1, .1)) } }, vertexShader: 'varying vec2 v; void main(){ v = position.xy; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: 'precision highp float; varying vec2 v; uniform sampler2D t; uniform float uIn; uniform vec3 uAmb; uniform vec4 uH[3]; void main(){ vec4 k = texture2D(t, v * .5 + .5); for (int i = 0; i < 3; i++) k *= smoothstep(.72, 1.1, length((v - uH[i].xy) / uH[i].zw)); vec3 l = mix(uAmb, vec3(dot(uAmb, vec3(.333))), .65), f = min(vec3(1.), sqrt(l * .62 + .02)) * (.88 + .06 * v.y); float a = uIn * .985; gl_FragColor = k * (1. - a) + vec4(f * a, a); }' })); this.cm.frustumCulled = false; this.cs.add(this.cm);
  }
  /** облако в точке p на T_ секунд; age — сколько уже прошло */
  puff(p, T_ = 13, age = 0) { const L = Array.from({ length: PUFFS }, (_, i) => { const y = (i + .5) / PUFFS * 2 - 1, a = i * 2.39996, r = Math.sqrt(1 - y * y), d = i % 4 === 0 ? rr(.05, .35) : rr(.6, .92); return { o: V3(Math.cos(a) * r * d * CR, y * d * CR * .92, Math.sin(a) * r * d * CR), s: rr(.62, .9), r: R() * 6.28, w: rr(-.16, .16), ph: R() * 6.28, k: i & 3, l: .86 + .16 * y + rr(-.03, .03) }; }); const c = { p: p.clone(), t: age, T: T_, L, a: 0, r: 0 }; if (this.S.length > 2) this.S.shift(); this.S.push(c); return c; }
  puffs(dt) {
    let inn = 0, n = 0; const Q = []; for (let i = this.S.length - 1; i >= 0; i--) { const c = this.S[i]; c.t += dt; if (c.t > c.T) { this.S.splice(i, 1); continue; } this.walk(c, dt); const g = 1 - Math.exp(-c.t * 3), e = clamp((c.T - c.t) / 2.2, 0, 1); c.a = Math.min(1, c.t * 4) * e; c.r = CR * (.12 + .88 * g) * (1.12 - .12 * e); c.d = c.p.length(); inn = Math.max(inn, c.a * clamp((1.15 - c.d) / .5, 0, 1)); for (const u of c.L) { const k = (.12 + .88 * g) * (1.25 - .25 * e), x = c.p.x + u.o.x * k + Math.sin(c.t * .7 + u.ph) * .06, y = c.p.y + u.o.y * k + Math.sin(c.t * .5 + u.ph * 2) * .05 + c.t * .012, z = c.p.z + u.o.z * k + Math.cos(c.t * .6 + u.ph) * .06; this.v.set(x, y, z).applyQuaternion(this.qi); Q.push([this.v.z, x, y, z, u.s * (.25 + .75 * g) * (1.2 - .2 * e), u.r + u.w * c.t, .94 * c.a, u.l, u.k]); } }
    if (Q.length) { Q.sort((a, b) => a[0] - b[0]); const A = this.sm.geometry.attributes; for (const q of Q) { if (q[0] > .3) continue; A.ipos.setXYZW(n, q[1], q[2], q[3], q[4]); A.icol.setXYZW(n, q[5], q[6], q[7], q[8]); n++; } A.ipos.needsUpdate = A.icol.needsUpdate = true; } this.sm.geometry.instanceCount = n; this.cm.material.uniforms.uIn.value = inn; this.inn = inn;
  }
  /** телефон не знает, что ты идёшь, только что тебя качает. Идёшь внутри дыма — дым уезжает назад, и из него можно выйти */
  walk(c, dt) { const m = this.G.mo, w = now() - m.seen < 400 ? clamp((m.mv - .1) * 5, 0, 1) : 0; if (!w || Math.hypot(c.p.x, c.p.z) > CR * 1.5) return; const h = this.head(); c.p.x += Math.sin(h) * w * 1.1 * dt; c.p.z += Math.cos(h) * w * 1.1 * dt; }
  /** закрывает ли дым точку экрана, за которой что-то на расстоянии dist */
  fog(x, y, dist) { if (this.inn > .6) return true; const v = this.v3; for (const c of this.S) { if (c.a < .5 || c.d > dist - .1) continue; v.copy(c.p).applyQuaternion(this.qi); const dx = x / this.f, dy = -y / this.f, l = Math.hypot(dx, dy, 1), k = (v.x * dx + v.y * dy - v.z) / l; if (k > 0 && v.lengthSq() - k * k < c.r * c.r * .8) return true; } return false; }
  /** дым между игроком и точкой p */
  block(p) { const v = this.v3; for (const c of this.S) { if (c.a < .5) continue; const l = p.lengthSq() || 1, k = clamp(v.copy(c.p).dot(p) / l, 0, 1); if (v.copy(p).multiplyScalar(k).sub(c.p).lengthSq() < c.r * c.r * .8) return true; } return false; }
  /** люди ближе дыма видны поверх него: рамки в высотах экрана от центра [x, y, полширины, полвысоты] */
  holes(L) { const u = this.cm.material.uniforms.uH.value, a = this.G.w / this.G.h; for (let i = 0; i < 3; i++) { const h = L[i]; if (h) u[i].set(h[0] * 2 / a, -h[1] * 2, h[2] * 2 / a, h[3] * 2); else u[i].set(9, 9, .1, .1); } }
  /** нарисовать всё; дым — в четверть размера: он мягкий, а видеокарте втрое легче */
  draw(r) {
    if (!this.S.length || !this.sm.geometry.instanceCount && !this.inn) { if (this.pm.visible || this.O.length || this.show) r.render(this.s, this.c); return; }
    const d = Math.min(...this.S.map(c => c.d)), far = [], near = []; for (const o of this.O) if (o.o.visible) (o.p.length() > d ? far : near).push(o.o); const pv = this.pm.visible, w = Math.max(16, r.domElement.width >> 2), h = Math.max(16, r.domElement.height >> 2); if (far.length) { for (const o of near) o.visible = false; this.pm.visible = false; r.render(this.s, this.c); for (const o of near) o.visible = true; }
    if (this.rt.width !== w || this.rt.height !== h) this.rt.setSize(w, h); r.setRenderTarget(this.rt); r.clear(); r.render(this.ss, this.c); r.setRenderTarget(null); r.render(this.cs, this.cc); for (const o of far) o.visible = false; this.pm.visible = pv; if (pv || near.length || this.show) r.render(this.s, this.c); for (const o of far) o.visible = true;
  }
}
