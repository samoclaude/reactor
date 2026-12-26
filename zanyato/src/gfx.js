// Рендер: загрузка моделей, свет квартиры (запечён заранее) и шейдеры.
import * as T from '../lib/three.js';

export const MAXO = 12, MAXL = 4;
// общие для всех материалов величины: тени-«шарики», живые огни, питание
export const shared = {
  uOcc: { value: Array.from({ length: MAXO }, () => new T.Vector4(0, -50, 0, 0.1)) },
  uLp: { value: Array.from({ length: MAXL }, () => new T.Vector3(0, -50, 0)) },
  uLc: { value: Array.from({ length: MAXL }, () => new T.Vector3()) },
  uSp: { value: [new T.Vector3(0, -50, 0), new T.Vector3(0, -50, 0)] },
  uSd: { value: [new T.Vector3(0, 0, 1), new T.Vector3(0, 0, 1)] },
  uSc: { value: [new T.Vector3(), new T.Vector3()] },
  uPow: { value: 1 }, uT: { value: 0 }, uExp: { value: 1.12 }, uSun: { value: new T.Vector4(-.32, .9, .295, .62) }, // откуда падают живые тени и насколько они густые
};
const LIGHTS = /* glsl */`
uniform vec3 uLp[${MAXL}]; uniform vec3 uLc[${MAXL}]; uniform vec3 uSp[2]; uniform vec3 uSd[2]; uniform vec3 uSc[2];
vec3 liveLight(vec3 p, vec3 n){
  vec3 L = vec3(0.);
  for (int i = 0; i < ${MAXL}; i++) { vec3 d = uLp[i] - p; float l2 = dot(d, d); float a = max(0., 1. - l2 / 16.); L += uLc[i] * (max(0., dot(n, d) / sqrt(l2 + 1e-4)) * .85 + .15) * a * a / (l2 + .12); }
  for (int i = 0; i < 2; i++) { vec3 d = p - uSp[i]; float l = length(d); vec3 dn = d / (l + 1e-4); float c = dot(dn, uSd[i]); float cone = smoothstep(.80, .95, c); L += uSc[i] * cone * (max(0., -dot(n, dn)) * .8 + .2) / (1. + l * l * .16); }
  return L;
}
vec3 tone(vec3 c){ // мягкое плечо: яркое не выгорает в белое
  c = max(c, 0.); float pk = max(c.r, max(c.g, c.b)); if (pk < .72) return c; float d = .28; float np = 1. - d * d / (pk - .72 + d); c *= np / pk; float g = 1. - 1. / (.05 * (pk - np) + 1.); return mix(c, vec3(np), g);
}
vec3 toS(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
`;
const FLAT_V = /* glsl */`
attribute vec4 acol; attribute vec2 lm;
#ifdef MAP
attribute vec2 auv;
#endif
varying vec4 vC; varying vec2 vL; varying vec2 vU; varying vec3 vP; varying vec3 vN;
void main(){ vC = acol; vL = lm; vU = vec2(0.);
#ifdef MAP
vU = auv;
#endif
vP = position; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;
const FLAT_F = /* glsl */`
precision highp float; varying vec4 vC; varying vec2 vL; varying vec2 vU; varying vec3 vP; varying vec3 vN;
uniform sampler2D map; uniform sampler2D lmA; uniform sampler2D lmB; uniform vec2 uS; uniform float uPow; uniform float uExp; uniform float uT; uniform vec4 uSun; uniform vec4 uOcc[${MAXO}];
${LIGHTS}
void main(){
  vec3 alb = vC.rgb * vC.rgb;
  #ifdef MAP
  alb *= texture2D(map, vU).rgb;
  #endif
  vec3 n = normalize(vN);
  vec3 a = texture2D(lmA, vL).rgb; a *= a * uS.x; vec3 b = texture2D(lmB, vL).rgb; b *= b * uS.y;
  vec3 L = a * uPow + b * mix(1.25, .12, uPow);
  float o = 1., sh = 1.; vec3 S = uSun.xyz;
  for (int i = 0; i < ${MAXO}; i++) {
    vec3 d = uOcc[i].xyz - vP; float r2 = uOcc[i].w * uOcc[i].w; float l2 = dot(d, d);
    if (l2 < r2 * 40.) { float nl = max(0., dot(n, d) / sqrt(l2)); o *= 1. - min(.82, nl * r2 / l2 * .95); float t = dot(d, S); if (t > 0.) { float c2 = l2 - t * t; sh *= mix(uSun.w, 1., smoothstep(r2 * .3, r2 * (1.7 + t * .9), c2)); } }
  }
  L *= o * mix(1., sh, max(0., n.y * .8 + .2)); L += liveLight(vP, n);
  float e = (vC.a * 255. - 128.) / 20.; float em = max(e, 0.) * uPow + max(-e, 0.) * mix(1.5, 1., uPow);
  vec3 c = alb * L * uExp + alb * em;
  gl_FragColor = vec4(toS(tone(c)), 1.);
}`;
const DYN_V = /* glsl */`
attribute vec4 acol; varying vec4 vC; varying vec3 vP; varying vec3 vN;
void main(){ vC = acol; vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const DYN_F = /* glsl */`
precision highp float; varying vec4 vC; varying vec3 vP; varying vec3 vN;
uniform vec3 uProbe; uniform vec3 uTint; uniform float uTintK; uniform vec3 uEmit; uniform vec3 uRim; uniform float uRimK; uniform float uExp; uniform float uAlpha; uniform float uPow;
${LIGHTS}
void main(){
  vec3 alb = vC.rgb * vC.rgb; alb = mix(alb, uTint, uTintK); float rough = vC.a; vec3 n = normalize(vN); vec3 v = normalize(cameraPosition - vP); if (dot(n, v) < 0.) n = -n;
  const vec3 K = vec3(-.42, .76, .5); float d = dot(n, K); float wrap = max(0., d * .72 + .28);
  vec3 amb = uProbe * mix(.55, 1.05, n.y * .5 + .5) + vec3(.045, .05, .075);
  vec3 L = amb + (uProbe * vec3(1.06, 1., .93) * .92 + .04) * wrap + liveLight(vP, n);
  float gl = 1. - rough; float nv = max(0., dot(n, v)); vec3 h = normalize(K + v); float sp = pow(max(0., dot(n, h)), mix(8., 160., gl * gl)) * gl * gl * 1.6;
  float fr = pow(1. - nv, 3.); vec3 r = reflect(-v, n); float sky = smoothstep(-.1, .9, r.y);
  vec3 c = alb * L + uProbe * (sp * 1.5 + sky * gl * gl * mix(.10, .75, fr)) + uRim * uRimK * pow(1. - nv, 2.4) * mix(.5, 1., n.y * .5 + .5);
  c = c * uExp + uEmit * (alb + .0);
  gl_FragColor = vec4(toS(tone(c)), uAlpha);
}`;

export function unb64(s) { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; }
export function meshes(head, buf, lm) {
  const out = {};
  for (const k in head) {
    const h = head[k], n = h.n; let o = h.o; const g = new T.BufferGeometry();
    const p16 = new Int16Array(buf.slice(o, o + n * 6)); o += n * 6; const pos = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) pos[i] = p16[i] / h.s; g.setAttribute('position', new T.BufferAttribute(pos, 3));
    g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf.slice(o, o + n * 3)), 3, true)); o += n * 3;
    g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(buf.slice(o, o + n * 4)), 4, true)); o += n * 4;
    if (lm) { if (h.u) { g.setAttribute('auv', new T.BufferAttribute(new Float32Array(buf.slice(o, o + n * 8)), 2)); o += n * 8; } g.setAttribute('lm', new T.BufferAttribute(new Uint16Array(buf.slice(o, o + n * 4)), 2, true)); o += n * 4; }
    g.setIndex(new T.BufferAttribute(h.big ? new Uint32Array(buf.slice(o, o + h.i * 4)) : new Uint16Array(buf.slice(o, o + h.i * 2)), 1)); out[k] = { g, p: h.p };
  }
  return out;
}
export function dynMat(opt = {}) {
  const m = new T.ShaderMaterial({ vertexShader: DYN_V, fragmentShader: DYN_F, uniforms: { ...shared, uProbe: { value: new T.Vector3(.5, .45, .42) }, uTint: { value: new T.Vector3() }, uTintK: { value: 0 }, uEmit: { value: new T.Vector3() }, uRim: { value: new T.Vector3(...(opt.rim || [0, 0, 0])) }, uRimK: { value: opt.rimK || 0 }, uAlpha: { value: 1 } }, side: opt.side || T.FrontSide, transparent: !!opt.transparent });
  return m;
}
export async function loadTex(url, o = {}) {
  const im = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('нет картинки ' + url)); i.src = url + (window.BUILD ? '?v=' + window.BUILD : ''); }); if (im.decode) await Promise.race([im.decode().catch(() => {}), new Promise(r => setTimeout(r, 2500))]); // во вкладке на заднем плане decode может не ответить
  const t = new T.Texture(im); t.colorSpace = o.linear ? T.NoColorSpace : T.SRGBColorSpace; if (o.repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = !o.nomip; t.minFilter = o.nomip ? T.LinearFilter : T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = o.aniso || 1; t.needsUpdate = true; return t;
}
// свет карты: две запечённые картинки и сетка проб для героев
let LG = null; export function setLight(l) { LG = l; } export function readLight(l) { return { ...l, A: new Uint8Array(unb64(l.on)), B: new Uint8Array(unb64(l.off)), on: null, off: null }; }
export function flatMats(tex, keys, light) {
  const base = { ...shared, lmA: { value: tex.on }, lmB: { value: tex.off }, uS: { value: new T.Vector2(light.scale.on, light.scale.off) } }; const M = {};
  for (const k of keys) M[k] = new T.ShaderMaterial({ vertexShader: FLAT_V, fragmentShader: FLAT_F, uniforms: { ...base, map: { value: k === 'plain' ? null : tex[k] } }, defines: k === 'plain' ? {} : { MAP: 1 } });
  return M;
}
// освещённость в точке пола — чтобы герой темнел в тёмном углу
export function probe(x, z, out, pow) {
  const { A, B, nx: NX, nz: NZ, w: W, d: D } = LG; const u = Math.min(NX - 1.001, Math.max(0, (x / W + .5) * NX - .5)), v = Math.min(NZ - 1.001, Math.max(0, (z / D + .5) * NZ - .5)), i = u | 0, j = v | 0, fu = u - i, fv = v - j;
  for (let c = 0; c < 3; c++) { let s = 0; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) { const k = ((j + b) * NX + i + a) * 3 + c, w = (a ? fu : 1 - fu) * (b ? fv : 1 - fv); const p = A[k] / 255, q = B[k] / 255; s += w * 4 * (p * p * pow + q * q * (1.25 * (1 - pow) + .12 * pow)); } out.setComponent(c, s); }
  const av = .5 * pow + .16 * (1 - pow), k = .42; out.set(out.x + (av - out.x) * k, out.y + (av * .9 - out.y) * k, out.z + (av * (.86 + .5 * (1 - pow)) - out.z) * k); return out;
}
export { T };
