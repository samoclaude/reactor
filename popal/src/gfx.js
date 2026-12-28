// Рендер оружия и рук поверх камеры: загрузка моделей, материал, отражения из самой комнаты.
import * as T from '../lib/three.js';
import { detail, pattern, canvas } from './tex.js';
export { T, V3 };
const V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export const ver = u => u + (window.BUILD ? '?v=' + window.BUILD : '');
// общее для всех материалов: свет комнаты
export const U = { uEnv: { value: null }, uDet: { value: null }, uUp: { value: V3(.15, .95, .28) }, uAmb: { value: V3(1, 1, 1) }, uKey: { value: 1 }, uFlash: { value: 0 }, uFlashP: { value: V3() }, uT: { value: 0 }, uExp: { value: 1 }, uFade: { value: 0 } };
const VERT = /* glsl */`
attribute vec4 acol; attribute vec4 apar; varying vec2 vU; varying vec3 vN; varying vec3 vP; varying vec3 vO; varying vec3 vM; varying vec4 vC; varying vec4 vA;
void main(){ vU = uv; vC = acol; vA = apar; vO = position * 100.; vM = normal; vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
export const LIGHT = /* glsl */`
uniform sampler2D uEnv; uniform vec3 uUp; uniform vec3 uAmb; uniform float uKey; uniform float uFlash; uniform vec3 uFlashP; uniform float uExp; uniform float uFade;
vec3 envm(vec3 d, float l){ vec2 u = vec2(atan(d.x, -d.z) * .15915494 + .5, acos(clamp(d.y, -1., 1.)) * .31830989); vec3 c = textureLod(uEnv, u, l).rgb; float m = max(c.r, max(c.g, c.b)); return c * c * (1. + 2.6 * smoothstep(.78, 1., m)); }
vec2 brdf(float r, float nv){ vec4 q = r * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(q.x * q.x, exp2(-9.28 * nv)) * q.x + q.y; return vec2(-1.04, 1.04) * a + q.zw; }
vec3 shade(vec3 N, vec3 P, vec3 base, float rough, float metal, float ao, float sk){
  vec3 V = normalize(-P); float nv = clamp(dot(N, V), 0., 1.) + 1e-3; rough = clamp(rough, .08, 1.); vec3 F0 = mix(vec3(.04), base, metal), dif = base * (1. - metal);
  vec3 irr = envm(N, 5.3) * 1.15 + uAmb * (.22 + .5 * (dot(N, uUp) * .5 + .5)); vec3 L = normalize(uUp + vec3(.32, 0., .30)); float nl = max(dot(N, L), 0.); vec3 H = normalize(L + V); float a = rough * rough, a2 = a * a, nh = max(dot(N, H), 0.), dd = nh * nh * (a2 - 1.) + 1.; float D = a2 / (3.1416 * dd * dd); float G = 1. / (4. * mix(max(nl, .001) * nv, 1., a * .5) + .02);
  vec3 key = uAmb * 1.55 * uKey; vec2 b = brdf(rough, nv); vec3 R = reflect(-V, N); float so = clamp(pow(nv + ao, exp2(-14. * rough - 1.)) - 1. + ao, 0., 1.);
  vec3 c = dif * (irr * ao + key * nl * (.25 + .75 * ao)) + envm(R, rough * 6.2) * (F0 * b.x + b.y) * so * 1.25 * sk + key * nl * sk * min(D * G, 14.) * (F0 + (1. - F0) * pow(1. - max(dot(V, H), 0.), 5.)) * (.2 + .8 * ao);
  if (uFlash > .001) { vec3 q = uFlashP - P; float d2 = dot(q, q); float w = max(dot(N, q / sqrt(d2 + 1e-6)) * .8 + .2, 0.); c += (dif + F0 * .35) * vec3(1., .66, .30) * uFlash * w / (d2 * 42. + .10); }
  return c; }
vec3 toneOut(vec3 c){ c *= uExp; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); c = pow(clamp(c, 0., 1.), vec3(.4545)); float g = dot(c, vec3(.3, .59, .11)); return mix(c, vec3(g) * .72, uFade); }`;
const FRAG = /* glsl */`
precision highp float; precision highp sampler2DArray; varying vec2 vU; varying vec3 vN; varying vec3 vP; varying vec3 vO; varying vec3 vM; varying vec4 vC; varying vec4 vA;
uniform sampler2DArray uDet; uniform float uT; uniform vec3 uA; uniform vec3 uB; uniform vec3 uC; uniform vec3 uD; uniform vec3 uE; uniform vec3 uG; uniform float uGk; uniform float uPs; uniform float uWear; uniform float uShine; uniform mat3 uRot;
#ifndef HAND
uniform sampler2D uMap; uniform sampler2D uPat; uniform sampler2D uScr; uniform float uHit;
#endif
${LIGHT}
void main(){
  vec3 N = normalize(vN), base = pow(vC.rgb, vec3(2.2)); float rough = vC.a, metal = vA.x, role = vA.y, code = floor(vA.z * 6.375 + .5);
  #ifdef HAND
    float ao = vA.a, k = floor(vA.z * 12.75 + .5); float lay = k > 11.5 ? 4. : k > 10.5 ? 1. : k > 9.5 ? 0. : k > 8. ? 4. : 3., s = k > 11.5 ? .30 : k > 10.5 ? .42 : k > 9.5 ? .55 : k > 8. ? .62 : .35, st = k > 11.5 ? .75 : k > 10.5 ? .55 : k > 9.5 ? .55 : k > 8. ? .8 : .12;
    vec3 b = pow(abs(vM), vec3(5.)); b /= b.x + b.y + b.z; vec3 q = vO * s; vec4 X = texture(uDet, vec3(q.zy, lay)), Y = texture(uDet, vec3(q.xz, lay)), Z = texture(uDet, vec3(q.xy, lay)); vec4 m = X * b.x + Y * b.y + Z * b.z; vec3 dn = vec3(0., X.g - .5, X.r - .5) * b.x + vec3(Y.r - .5, 0., Y.g - .5) * b.y + vec3(Z.r - .5, Z.g - .5, 0.) * b.z;
    N = normalize(N + uRot * dn * st * 1.7); base *= mix(1., .55 + .75 * m.b, min(1., st * 1.1)) * (.84 + .32 * m.a); rough = clamp(rough + (m.a - .5) * .16, .1, 1.); float cloth = k > 5.5 ? 1. : 0.;
    if (role > .6) base = uE * (.5 + .5 * m.b) * .8; else if (role > .25) base = mix(vec3(.20), uD * 1.6 + .035, .72) * (.60 + .62 * m.b) * (.84 + .32 * m.a); else if (k > 9.5) base = base * 2.1 + .012;
    ao = mix(ao, 1., .06); float nf = pow(1. - clamp(dot(N, normalize(-vP)), 0., 1.), 2.6); vec3 c = shade(N, vP, base, rough, 0., ao * ao * .35 + ao * .65, mix(1., k > 11.5 ? .12 : .38, cloth)) + (uAmb * (.5 + .5 * dot(N, uUp))) * nf * ao * cloth * (base * .9 + .03);
  #else
    vec3 m = texture(uMap, vU).rgb; float ao = m.r, wear = m.g, cav = m.b; vec4 d = texture(uDet, vec3(vU * 6., 3.)); float nz = d.a; vec3 am = abs(vM); vec2 pu = am.x > am.y && am.x > am.z ? vO.zy : am.y > am.z ? vO.xz : vO.xy; vec2 g2 = d.rg - .5; float gs = .10;
    if (code == 4.) { vec4 s = texture(uDet, vec3(pu * .55, 2.)); g2 = s.rg - .5; gs = 1.3; base *= .65 + .6 * s.b; } else if (metal < .5 && role < .1) { vec4 s = texture(uDet, vec3(pu * .5, 1.)); g2 = s.rg - .5; gs = .20; }
    vec3 dn = am.x > am.y && am.x > am.z ? vec3(0., g2.y, g2.x) : am.y > am.z ? vec3(g2.x, 0., g2.y) : vec3(g2, 0.); N = normalize(N + uRot * dn * gs);
    if (role > .1) { vec3 pc; if (role > .9) { vec2 p = vec2(-vO.z, vO.y) / uPs; vec2 t = texture(uPat, p).rg; pc = mix(mix(uA, uB, t.r), uC, t.g); rough = mix(rough, uShine, .8); } else pc = role > .6 ? uE : uD; if (role > .4) { base = pc; } }
    float w = smoothstep(.40, .78, wear * .62 + (nz - .46) * 1.25 - (1. - cav) * .25) * uWear; if (code == 0. || code == 4.) { if (role > .4) { vec3 bare = vec3(.30, .30, .31); base = mix(base, bare, w); metal = mix(metal, 1., w); rough = mix(rough, .36, w); } else if (metal > .5) { base *= 1. + 1.3 * w; rough = mix(rough, rough * .72, w); } else base *= 1. + .55 * w; }
    base *= mix(.42, 1., smoothstep(.05, .85, cav)) * (.90 + .2 * nz); rough = clamp(rough + (nz - .5) * .20 + (1. - cav) * .15, .06, 1.);
    vec3 c = shade(N, vP, base, rough, metal, ao, 1.);
    if (code == 1.) c = uG * (1.15 + uGk * 2.6) + vec3(uGk * .4); else if (code == 2.) { c = texture(uScr, vU).rgb; c = c * c * 2.4 + envm(reflect(normalize(vP), N), 1.5) * .05; }
    else if (code == 3.) { vec3 V = normalize(-vP), G = normalize(uRot * vec3(vO.x * .20, (vO.y - 9.04) * .20, vO.z > 0. ? 1. : -1.)); vec3 r = reflect(-V, G); float f = pow(1. - max(dot(G, V), 0.), 3.); c = envm(r, 1.4) * mix(vec3(.95, .42, .86), vec3(.40, .72, 1.), smoothstep(-.25, .45, r.y + r.x * .5)) * (.22 + f) + vec3(.006, .010, .018); }
    if (uHit > .004) c += uHit * vec3(1., .46, .26) * (.22 + pow(1. - clamp(dot(N, normalize(-vP)), 0., 1.), 2.) * 1.5);
  #endif
  gl_FragColor = vec4(toneOut(c), 1.);
}`;
const LENS = /* glsl */`precision highp float; varying vec2 vU; varying vec3 vN; varying vec3 vP; varying vec3 vO; varying vec3 vM; varying vec4 vC; varying vec4 vA; uniform float uSolid; ${LIGHT}
void main(){ vec3 V = normalize(-vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = clamp(dot(N, V), 0., 1.), f = pow(1. - nv, 3.); vec3 coat = mix(vec3(.45, .72, 1.), vec3(1., .42, .72), smoothstep(-.35, .35, N.x + vO.y * .06 - .4)); vec3 r = envm(reflect(-V, N), uSolid > .5 ? 1.6 : 3.2) * coat;
  if (uSolid > .5) { gl_FragColor = vec4(toneOut(r * (.10 + f) + vec3(.006, .009, .014)), 1.); return; } float k = .05 + f * .55; vec3 c = min(r, vec3(1.)) * k; gl_FragColor = vec4(c, .07 + f * .4); }`;
export const lin = h => { h = h.replace('#', ''); return V3(...[0, 2, 4].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2))); };
export function material(o = {}) {
  return new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: o.lens ? LENS : FRAG, defines: o.hand ? { HAND: 1 } : {}, transparent: !!o.lens, depthWrite: !o.lens, side: o.lens ? T.DoubleSide : T.FrontSide, blending: o.lens ? T.CustomBlending : T.NoBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneMinusSrcAlphaFactor,
    uniforms: { ...U, uMap: { value: null }, uPat: { value: null }, uScr: { value: null }, uA: { value: V3(.3, .3, .3) }, uB: { value: V3(.1, .1, .1) }, uC: { value: V3(1, 1, 1) }, uD: { value: V3(.05, .05, .05) }, uE: { value: V3(.4, .8, .05) }, uG: { value: V3(.4, 1, .1) }, uGk: { value: 0 }, uPs: { value: 15 }, uWear: { value: 1 }, uShine: { value: .42 }, uRot: { value: new T.Matrix3() }, uSolid: { value: o.solid ? 1 : 0 }, uHit: { value: 0 } } });
}
/* ---------- окружение: студийный свет + то, что видит камера ---------- */
export class Env {
  constructor() { this.c = canvas(256, 128); this.x = this.c.getContext('2d'); this.t = new T.CanvasTexture(this.c); this.t.flipY = false; this.t.colorSpace = T.NoColorSpace; this.t.minFilter = T.LinearMipmapLinearFilter; this.t.magFilter = T.LinearFilter; this.t.generateMipmaps = true; this.t.wrapS = T.RepeatWrapping; U.uEnv.value = this.t; U.uDet.value = detail(); this.amb = [.55, .52, .5]; this.paint(null); }
  /** src — видео или картинка; rot — если картинка повёрнута относительно экрана */
  paint(src, w, h, rot = 0) {
    const x = this.x, [r, g, b] = this.amb.map(v => Math.round(255 * Math.min(1, .25 + v * .85))); const q = x.createLinearGradient(0, 0, 0, 128), C = k => `rgb(${Math.min(255, r * k) | 0},${Math.min(255, g * k) | 0},${Math.min(255, b * k) | 0})`; q.addColorStop(0, C(1.12)); q.addColorStop(.38, C(.78)); q.addColorStop(.52, C(.42)); q.addColorStop(1, C(.18)); x.globalAlpha = 1; x.fillStyle = q; x.fillRect(0, 0, 256, 128);
    if (src && w && h) { x.globalAlpha = .62; try { const D = (dx, dw, m) => { x.save(); x.translate(dx + dw / 2, 66); if (m) x.scale(-1, 1); if (rot) x.rotate(rot); const a = rot ? 74 : dw, c = rot ? dw : 74; x.drawImage(src, -a / 2, -c / 2, a, c); x.restore(); }; D(80, 96, 0); D(176, 80, 1); D(0, 80, 1); } catch (e) {} }
    x.globalAlpha = 1; const s = (X, Y, W, H, a) => { x.fillStyle = `rgba(255,252,246,${a})`; x.fillRect(X, Y, W, H); }; s(26, 12, 46, 15, .92); s(170, 10, 50, 17, .95); s(104, 4, 44, 9, .6); s(8, 40, 7, 34, .5); s(236, 38, 7, 34, .55); this.t.needsUpdate = true;
  }
}
/* ---------- модели ---------- */
export async function bytes(url, on) { const r = await fetch(ver(url)); if (!r.ok) throw new Error('нет файла ' + url); const n = +r.headers.get('content-length') || 0; if (!on || !r.body || !n) { const b = await r.arrayBuffer(); if (on) on(b.byteLength); return b; } const rd = r.body.getReader(), P = []; let k = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; P.push(value); k += value.length; on(value.length); } const o = new Uint8Array(k); k = 0; for (const p of P) { o.set(p, k); k += p.length; } return o.buffer; }
export async function unpack(url, on) {
  let b = await bytes(url, on); const h = new Uint8Array(b, 0, 2); if (h[0] === 31 && h[1] === 139) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); // сервер мог распаковать сам
  const n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), base = 4 + n, out = {};
  for (const k in J.m) {
    const m = J.m[k], N = m.n; let o = base + m.o; const col = (c, by) => { const a = b.slice(o, o + N * c * by); o += N * c * by; return a; }; const P = new Int16Array(col(3, 2)), Q = new Int8Array(col(3, 1)), W = new Int16Array(col(2, 2)), C = new Uint8Array(col(4, 1)), A = new Uint8Array(col(4, 1)), I = new Int32Array(b.slice(o, o + m.i * 4));
    const p = new Float32Array(N * 3), q = new Int8Array(N * 3), u = new Uint16Array(N * 2), c = new Uint8Array(N * 4), a = new Uint8Array(N * 4); for (let j = 0; j < 3; j++) { let s = 0; for (let i = 0; i < N; i++) { s = s + P[j * N + i] << 16 >> 16; p[i * 3 + j] = s / m.s; q[i * 3 + j] = Q[j * N + i]; } } for (let j = 0; j < 2; j++) { let s = 0; for (let i = 0; i < N; i++) { s = s + W[j * N + i] & 65535; u[i * 2 + j] = s; } } for (let j = 0; j < 4; j++) for (let i = 0; i < N; i++) { c[i * 4 + j] = C[j * N + i]; a[i * 4 + j] = A[j * N + i]; }
    const ix = N > 65535 ? new Uint32Array(m.i) : new Uint16Array(m.i); let s = 0; for (let i = 0; i < m.i; i++) { s += I[i]; ix[i] = s; }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(q, 3, true)); g.setAttribute('uv', new T.BufferAttribute(u, 2, true)); g.setAttribute('acol', new T.BufferAttribute(c, 4, true)); g.setAttribute('apar', new T.BufferAttribute(a, 4, true)); g.setIndex(new T.BufferAttribute(ix, 1)); out[k] = g;
  } J.g = out; return J;
}
export async function image(url, on) { const b = await bytes(url, on), im = await createImageBitmap(new Blob([b], { type: 'image/webp' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }).catch(() => null); let t; if (im) { t = new T.Texture(im); t.flipY = false; } else { const i = new Image(); i.src = URL.createObjectURL(new Blob([b])); await i.decode(); t = new T.Texture(i); t.flipY = false; } t.colorSpace = T.NoColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t; }
export { pattern };
