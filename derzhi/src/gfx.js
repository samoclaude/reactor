// Рендер: шейдеры, тени, небо, загрузка моделей.
import * as T from '../lib/three.js';
export { T };
export const NL = 4;
const v3 = (x = 0, y = 0, z = 0) => ({ value: new T.Vector3(x, y, z) });
// величины, общие для всех материалов
export const U = {
  uT: { value: 0 }, uSunD: v3(.4, .7, .6), uSunC: v3(2, 1.8, 1.4), uAmbU: v3(.5, .6, .8), uAmbD: v3(.2, .2, .15), uTop: v3(.1, .3, .8), uHor: v3(.9, .85, .7), uHorS: v3(1, .8, .5), uSunW: v3(.5, .3, .8), uFog: { value: 1 / 320 }, uMist: { value: new T.Vector4(0, 1, 0, 0) },
  uLp: { value: Array.from({ length: NL }, () => new T.Vector3(0, -99, 0)) }, uLc: { value: Array.from({ length: NL }, () => new T.Vector3()) }, uShM: { value: new T.Matrix4() }, uSh: { value: null }, uShOn: { value: 1 }, uStar: { value: 0 }, uExp: { value: 1 }, uGust: { value: 0 }, uMoon: { value: 0 }, uRock: { value: null }, uNoise: { value: null },
};
export const FOG = /* glsl */`
uniform vec3 uTop; uniform vec3 uHor; uniform vec3 uHorS; uniform vec3 uSunW; uniform float uFog; uniform vec4 uMist; uniform float uExp;
vec3 skyCol(vec3 d){ vec2 q = normalize(d.xz + 1e-5), s = normalize(uSunW.xz + 1e-5); float k = max(dot(q, s), 0.); vec3 h = mix(uHor, uHorS, k * k * k); float e = max(d.y, 0.); return mix(h, uTop, 1. - exp(-e * 4.6)); }
vec3 fogged(vec3 c, vec3 p){ vec3 d = p - cameraPosition; float L = length(d); d /= L; float f = 1. - exp(-max(L - 9., 0.) * uFog); c = mix(c, skyCol(vec3(d.x, max(d.y, 0.) * .6, d.z)), f); float m = uMist.w * smoothstep(uMist.y, 0., abs(p.y - uMist.x)) * smoothstep(3., 34., L); return mix(c, uHor * .9 + .08, m); }
vec3 tone(vec3 c){ c = max(c * uExp, 0.); float pk = max(c.r, max(c.g, c.b)); if (pk < .7) return c; float d = .3; float np = 1. - d * d / (pk - .7 + d); c *= np / pk; float g = 1. - 1. / (.12 * (pk - np) + 1.); return mix(c, vec3(np), g); }
vec3 grade(vec3 c){ c = clamp(c, 0., 1.); float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, 1.10); c = clamp(c, 0., 1.); return mix(c, c * c * (3. - 2. * c), .34); }
vec3 toS(vec3 c){ return grade(mix(c * 12.92, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c))); }
`;
const VERT = /* glsl */`
attribute vec4 acol; attribute vec4 aext;
#ifdef USE_INSTANCING
attribute vec4 itint;
#endif
uniform float uT; uniform float uGust; uniform mat4 uShM; uniform float uSnow;
varying vec4 vC; varying vec4 vE; varying vec3 vP; varying vec3 vN; varying vec4 vS; varying float vSn; varying vec3 vI;
void main(){
  vC = acol; vE = aext; vI = vec3(1.); vSn = uSnow; mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
  M = M * instanceMatrix; vI = itint.rgb; vSn = itint.a;
  #endif
  vec4 w = M * vec4(position, 1.); vN = normalize(mat3(M) * normal);
  #ifdef SWAY
  float s = aext.z; if (s > 0.) { float ph = M[3].x * .7 + M[3].z * .9 + M[3].y * .3; float a = sin(uT * 1.7 + ph) * .5 + sin(uT * 3.1 + ph * 1.7 + position.y * 1.3) * .28; vec2 t = normalize(vec2(w.z, -w.x) + 1e-4); w.xz += t * s * (a * .16 + uGust * (.5 + .12 * sin(uT * 17. + ph))); w.y -= s * abs(uGust) * .12; }
  #endif
  vP = w.xyz; vS = uShM * (w + vec4(vN * .07, 0.)); gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG = /* glsl */`
precision highp float; precision highp sampler2DShadow;
varying vec4 vC; varying vec4 vE; varying vec3 vP; varying vec3 vN; varying vec4 vS; varying float vSn; varying vec3 vI;
uniform vec3 uSunD; uniform vec3 uSunC; uniform vec3 uAmbU; uniform vec3 uAmbD; uniform vec3 uLp[${NL}]; uniform vec3 uLc[${NL}]; uniform sampler2DShadow uSh; uniform float uShOn; uniform float uT;
uniform sampler2D uRock; uniform sampler2D uNoise; uniform vec3 uTint; uniform float uTintK; uniform vec3 uRimC; uniform float uRimK; uniform vec3 uGlow; uniform float uAlpha;
${FOG}
float shadow(float nl){
  vec3 s = vS.xyz; if (uShOn < .5 || s.x < .01 || s.x > .99 || s.y < .01 || s.y > .99 || s.z > 1.) return 1.; const float t = 1. / 1024.; float z = s.z - .0012 - .0016 * (1. - nl);
  float a = texture(uSh, vec3(s.xy + vec2(-.6, -1.1) * t, z)) + texture(uSh, vec3(s.xy + vec2(1.1, -.5) * t, z)) + texture(uSh, vec3(s.xy + vec2(-1.1, .5) * t, z)) + texture(uSh, vec3(s.xy + vec2(.5, 1.1) * t, z)); a *= .25;
  vec2 e = smoothstep(vec2(.5), vec2(.40), abs(s.xy - .5)); return mix(1., a, e.x * e.y);
}
void main(){
  vec3 n = normalize(vN); vec3 alb = vC.rgb * vC.rgb * vI; float ao = vC.a, rough = vE.x, em = vE.y;
  #ifdef CHAR
  ao = 1.; rough = vC.a; em = 0.;
  #endif
  vec3 v = normalize(cameraPosition - vP);
  #ifdef DOUBLE
  if (dot(n, v) < 0.) n = -n;
  #endif
  #ifdef ROCK
  if (vE.w > .02) { // камень: текстура с трёх сторон, рельеф
    vec3 q = vP * .30; vec3 b = pow(abs(n), vec3(4.)); b /= b.x + b.y + b.z; vec3 X = texture2D(uRock, q.zy).rgb, Y = texture2D(uRock, q.xz).rgb, Z = texture2D(uRock, q.xy).rgb; float h = X.r * b.x + Y.r * b.y + Z.r * b.z;
    vec3 d = vec3(0., (X.b - .5), (X.g - .5)) * b.x + vec3((Y.g - .5), 0., (Y.b - .5)) * b.y + vec3((Z.g - .5), (Z.b - .5), 0.) * b.z; n = normalize(n - vec3(d.x, d.y, d.z) * 1.5 * vE.w); alb *= mix(1., .42 + h * 1.02, vE.w); ao *= mix(1., smoothstep(-.05, .42, h) * .55 + .45, vE.w);
  }
  if (vE.w < .5) { float g = texture2D(uNoise, vP.xz * .21 + vP.y * .07).r + texture2D(uNoise, vP.zx * .83).g * .5; alb *= .72 + g * .38; }
  #endif
  if (vSn > .01) { float k = texture2D(uNoise, vP.xz * .33 + vP.y * .11).g; float s = smoothstep(.12, .55, n.y + (k - .5) * .55 + (vSn - 1.) * .5) * min(1., vSn * 1.6); alb = mix(alb, vec3(.86, .92, 1.), s); rough = mix(rough, .75, s); ao = mix(ao, sqrt(ao), s); }
  alb = mix(alb, uTint, uTintK);
  float d = dot(n, uSunD), wr = max(0., d * .86 + .14); float sh = d > -.1 ? shadow(max(d, 0.)) : 1.;
  vec3 amb = mix(uAmbD, uAmbU, n.y * .5 + .5) * (ao * .85 + .15) * ao; vec3 L = amb + uSunC * wr * sh * (.35 + .65 * ao);
  for (int i = 0; i < ${NL}; i++) { vec3 q = uLp[i] - vP; float l2 = dot(q, q); if (l2 < 90.) { float a = 1. - l2 / 90.; L += uLc[i] * (max(0., dot(n, q) / sqrt(l2 + 1e-3)) * .8 + .2) * a * a / (l2 * .55 + .7) * (ao * .6 + .4); } }
  float nv = max(0., dot(n, v)), gl = 1. - rough, fr = pow(1. - nv, 3.); vec3 hh = normalize(uSunD + v);
  float sp = pow(max(0., dot(n, hh)), mix(6., 170., gl * gl)) * gl * gl * 1.5 * sh; vec3 r = reflect(-v, n);
  
  #ifdef CHAR
  L = L * 1.12 + .07;
  #endif
  vec3 c = alb * L + uSunC * sp + skyCol(r) * gl * gl * mix(.05, .7, fr) * ao; 
  c += (uRimC + uAmbU * .55) * uRimK * pow(1. - nv, 2.6) * (n.y * .4 + .6) * (.4 + .6 * ao);
  c += alb * em * 3.2 + uGlow * (.35 + alb);
  gl_FragColor = vec4(toS(tone(fogged(c, vP))), uAlpha);
}`;
export function mat(o = {}) {
  const d = {}; if (o.rock) d.ROCK = 1; if (o.sway) d.SWAY = 1; if (o.char) d.CHAR = 1; if (o.double) d.DOUBLE = 1;
  return new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines: d, side: o.double ? T.DoubleSide : T.FrontSide, transparent: !!o.alpha, uniforms: { ...U, uTint: v3(), uTintK: { value: 0 }, uRimC: v3(...(o.rim || [0, 0, 0])), uRimK: { value: o.rimK === undefined ? .16 : o.rimK }, uGlow: v3(), uAlpha: { value: 1 }, uSnow: { value: o.snow || 0 } } });
}
/* ---------- тени: своя карта, только то, что рядом ---------- */
export class Shadow {
  constructor(n = 1024) {
    this.rt = new T.WebGLRenderTarget(n, n, { depthBuffer: true, stencilBuffer: false }); const d = this.rt.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; U.uSh.value = d;
    this.cam = new T.OrthographicCamera(-13, 13, 13, -13, 1, 70); this.cam.layers.set(1); this.bias = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
    this.mat = new T.ShaderMaterial({ vertexShader: 'void main(){ mat4 M = modelMatrix;\n#ifdef USE_INSTANCING\nM = M * instanceMatrix;\n#endif\ngl_Position = projectionMatrix * viewMatrix * M * vec4(position, 1.); }', fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', side: T.DoubleSide });
  }
  render(R, scene, at, dir) { const c = this.cam; c.position.copy(at).addScaledVector(dir, 34); c.up.set(0, 1, 0); c.lookAt(at); c.updateMatrixWorld(); U.uShM.value.copy(this.bias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); const o = scene.overrideMaterial, rt = R.getRenderTarget(); scene.overrideMaterial = this.mat; R.setRenderTarget(this.rt); R.clear(); R.render(scene, c); R.setRenderTarget(rt); scene.overrideMaterial = o; }
}
/* ---------- небо ---------- */
export function sky() {
  const m = new T.ShaderMaterial({ depthWrite: false, depthTest: false, side: T.BackSide, uniforms: { ...U, uCl: { value: .5 } }, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
    fragmentShader: /* glsl */`precision highp float; varying vec3 vD; uniform float uT; uniform float uStar; uniform float uCl; uniform float uMoon; uniform vec3 uSunC; uniform sampler2D uNoise; ${FOG}
    float h1(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
    void main(){ vec3 d = normalize(vD); vec3 c = skyCol(d); vec3 s = normalize(uSunW); float k = max(dot(d, s), 0.);
      vec3 disc = mix(uSunC * (pow(k, 900.) * 3. + pow(k, 60.) * .28 + pow(k, 9.) * .13), vec3(.9, .95, 1.) * (smoothstep(.99925, .9994, k) * 2.2 * (.75 + .25 * texture2D(uNoise, d.xy * 9.).r) + pow(k, 220.) * .28 + pow(k, 24.) * .10), uMoon); c += disc;
      if (d.y > .0) { vec2 q = d.xz / (d.y + .16); float a = texture2D(uNoise, q * .055 + uT * .0011).r * .6 + texture2D(uNoise, q * .17 - uT * .0017).r * .28 + texture2D(uNoise, q * .5 + uT * .002).g * .16; float b = smoothstep(.56 - uCl * .12, .80, a) * smoothstep(0., .16, d.y) * uCl; vec3 cc = mix(uHor, vec3(1.), .35) * (.75 + .35 * smoothstep(.5, .9, a)) + uSunC * pow(k, 6.) * .2; c = mix(c, cc * mix(1., .35, uStar), b * .8); }
      if (uStar > .01) { vec3 g = d * 130.; vec3 id = floor(g); float r = h1(id); vec3 f = fract(g) - .5; float tw = .65 + .35 * sin(uT * (1. + r * 3.) + r * 40.); float st = step(.935, r) * smoothstep(.36, .0, length(f)) * tw * (r - .925) * 42.; float mw = exp(-pow(dot(d, normalize(vec3(.55, .42, -.72))) * 3.4, 2.)); float nz = texture2D(uNoise, d.xy * 1.6 + d.zz * .7).r; st *= 1. + mw * 1.5; c += uStar * smoothstep(-.02, .2, d.y) * (st * mix(vec3(1., .86, .72), vec3(.75, .87, 1.), fract(r * 57.)) + mw * nz * nz * vec3(.17, .16, .30)); }
      gl_FragColor = vec4(toS(tone(c)), 1.); }` });
  const o = new T.Mesh(new T.IcosahedronGeometry(1, 3), m); o.frustumCulled = false; o.renderOrder = -10; return o;
}
/* ---------- загрузка ---------- */
export function unb64(s) { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; }
export function meshes(head, buf, ext) {
  const out = {}; for (const k in head) {
    const h = head[k], n = h.n; let o = h.o; const g = new T.BufferGeometry(); const p16 = new Int16Array(buf.slice(o, o + n * 6)); o += n * 6; const pos = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) pos[i] = p16[i] / h.s; g.setAttribute('position', new T.BufferAttribute(pos, 3));
    g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf.slice(o, o + n * 3)), 3, true)); o += n * 3; g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(buf.slice(o, o + n * 4)), 4, true)); o += n * 4; if (ext) { g.setAttribute('aext', new T.BufferAttribute(new Uint8Array(buf.slice(o, o + n * 4)), 4, true)); o += n * 4; }
    g.setIndex(new T.BufferAttribute(h.big ? new Uint32Array(buf.slice(o, o + h.i * 4)) : new Uint16Array(buf.slice(o, o + h.i * 2)), 1)); g.computeBoundingSphere(); out[k] = { g, p: h.p };
  } return out;
}
export async function tex(url, o = {}) {
  const im = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('нет картинки ' + url)); i.src = url + (window.BUILD ? '?v=' + window.BUILD : ''); }); const t = new T.Texture(im); t.colorSpace = T.NoColorSpace; if (!o.clamp) t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = o.aniso || 1; t.flipY = !!o.flip; t.needsUpdate = true; return t;
}
export const lin = h => { h = h.replace('#', ''); return [0, 2, 4].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2)); };
export const srgb = h => { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255); };
