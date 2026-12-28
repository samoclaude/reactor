// Отдельный поток: находит людей в кадре (17 точек тела) и вырезает силуэт. Картинка с камеры дальше телефона не уходит.
import * as tf from '../lib/tf.js';
import { Look, LS, stand } from './look.js';
let pose = null, seg = null, look = null, cv = null, cx = null; const WK = typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope; let post = (m, t) => self.postMessage(m, t || []);
const mk = (w, h) => typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h });
async function get(url, on) { const r = await fetch(url); if (!r.ok) throw new Error('нет файла ' + url); if (!r.body) return r.arrayBuffer(); const rd = r.body.getReader(), P = []; let k = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; P.push(value); k += value.length; on(value.length); } const o = new Uint8Array(k); k = 0; for (const p of P) { o.set(p, k); k += p.length; } return o.buffer; }
const model = async (base, n, v) => { const on = b => post({ t: 'load', b }); const [j, w] = await Promise.all([get(`${base}data/${n}.json${v}`, on).then(b => JSON.parse(new TextDecoder().decode(b))), get(`${base}data/${n}.bin${v}`, on)]); return tf.loadGraphModel({ load: async () => ({ modelTopology: j.modelTopology, format: j.format, generatedBy: j.generatedBy, convertedBy: j.convertedBy, signature: j.signature, userDefinedMetadata: j.userDefinedMetadata, weightSpecs: j.weightsManifest[0].weights, weightData: w }) }); };
const eyes = async (base, v) => { const on = b => post({ t: 'load', b }), [j, w] = await Promise.all(['json', 'bin'].map(e => get(`${base}data/look.${e}${v}`, on))); return new Look(JSON.parse(new TextDecoder().decode(j)), w); };
const MV = '?v=1'; // версия файлов моделей своя: они большие, и при обновлениях игры заново качать их незачем
const P1 = im => tf.tidy(() => pose.execute(tf.cast(tf.expandDims(tf.browser.fromPixels(im), 0), 'int32')));
const S1 = im => tf.tidy(() => { let o = seg.execute(tf.div(tf.cast(tf.expandDims(tf.browser.fromPixels(im), 0), 'float32'), 255)); if (Array.isArray(o)) o = o[0]; return tf.cast(o, 'float32'); });
const blank = (w, h) => { const c = mk(w, h), x = c.getContext('2d'); x.fillStyle = '#777'; x.fillRect(0, 0, w, h); return x.getImageData(0, 0, w, h); };
const wait = ms => new Promise(r => setTimeout(r, ms));
/** Прогрев. Видеокарте надо собрать пару сотен мелких программ: раздаём их все сразу, она собирает пачкой, а мы считаем проценты */
async function warm(L) {
  const B = tf.backend(), G = B.gpgpu, X = G.parallelCompilationExtension, had = new Set(Object.keys(B.binaryCache)); try { tf.env().set('ENGINE_COMPILE_ONLY', true); for (const f of L) f().dispose(); } finally { tf.env().set('ENGINE_COMPILE_ONLY', false); }
  const N = Object.entries(B.binaryCache).filter(e => !had.has(e[0])).map(e => e[1]); let i = 0, t = performance.now(); const say = () => post({ t: 'comp', k: N.length ? i / N.length : 1 });
  if (X) { let R = N; while (R.length) { R = R.filter(b => !G.gl.getProgramParameter(b.webGLProgram, X.COMPLETION_STATUS_KHR)); i = N.length - R.length; say(); if (R.length) await wait(50); } } else for (const b of N) { B.checkCompletion_(b); i++; if (performance.now() - t > 60) { say(); await wait(0); t = performance.now(); } }
  B.checkCompileCompletion(); B.getUniformLocations();
}
/** сколько мс уходит на один кадр */
async function clock(w, h) { const im = blank(w, h), T = []; for (let i = 0; i < 4; i++) { const t = performance.now(), o = P1(im); await o.data(); o.dispose(); T.push(performance.now() - t); } return Math.min(...T); }
/* подпись одежды: средний цвет верха и низа в Lab, с поправкой на свет в кадре */
function lab(r, g, b) { const f = v => v > .008856 ? Math.cbrt(v) : 7.787 * v + .1379, l = v => (v /= 255) > .04045 ? Math.pow((v + .055) / 1.055, 2.4) : v / 12.92; r = l(r); g = l(g); b = l(b); const x = f((.4124 * r + .3576 * g + .1805 * b) / .9505), y = f(.2126 * r + .7152 * g + .0722 * b), z = f((.0193 * r + .1192 * g + .9505 * b) / 1.089); return [116 * y - 16, 500 * (x - y), 200 * (y - z)]; }
function sign(id, w, h, k) {
  const d = id.data, px = (x, y) => { x = Math.max(0, Math.min(w - 1, x * w | 0)); y = Math.max(0, Math.min(h - 1, y * h | 0)); const o = (y * w + x) * 4; return lab(d[o] * id.g[0], d[o + 1] * id.g[1], d[o + 2] * id.g[2]); }; const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], med = L => { const o = []; for (let i = 0; i < 3; i++) { const v = L.map(q => q[i]).sort((a, b) => a - b); o.push(v[v.length >> 1]); } const s = L.map(q => q[0]).sort((a, b) => a - b); o.push(s[Math.floor(s.length * .85)] - s[Math.floor(s.length * .15)]); return o; };
  const T = [], G = []; for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) { const u = .14 + i * .13, a = mix(k[5], k[11], u), b = mix(k[6], k[12], u), p = mix(a, b, .12 + j * .19); T.push(px(p[0], p[1])); } for (const [a, b] of [[11, 13], [12, 14]]) if (k[b][2] > .15) for (let i = 0; i < 6; i++) { const p = mix(k[a], k[b], .15 + i * .15); G.push(px(p[0], p[1])); } return [med(T), G.length ? med(G) : null];
}
function pixels(im) { if (!cv || cv.width !== im.width || cv.height !== im.height) { cv = mk(im.width, im.height); cx = cv.getContext('2d', { willReadFrequently: true }); } cx.drawImage(im, 0, 0); const id = cx.getImageData(0, 0, im.width, im.height), d = id.data; let r = 0, g = 0, b = 0, n = 0; for (let i = 0; i < d.length; i += 64) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; } const m = (r + g + b) / 3 / n + 1, k = v => Math.max(.75, Math.min(1.35, Math.pow(m / (v / n + 1), .7))); id.g = [k(r), k(g), k(b)]; id.m = m; return id; }
async function run(m) {
  if (m.t === 'init') { tf.env().set('WEBGL_FORCE_F16_TEXTURES', true); await tf.setBackend('webgl'); await tf.ready(); const b = m.base; [pose, seg, look] = await Promise.all([model(b, 'pose', MV), model(b, 'seg', MV), eyes(b, MV)]); post({ t: 'comp', k: 0 }); await warm([() => P1(blank(m.W, m.H)), () => S1(blank(256, 256)), () => look.net(blank(LS, LS))]); const ms = await clock(m.W, m.H); const o = S1(blank(256, 256)); await o.data(); o.dispose(); await look.see(blank(LS, LS)); post({ t: 'ready', ms, be: tf.getBackend() }); return; }
  if (m.t === 'size') { await warm([() => P1(blank(m.W, m.H))]); post({ t: 'sized', W: m.W, H: m.H, ms: await clock(m.W, m.H) }); return; }
  if (m.t === 'pose') {
    const t0 = performance.now(), im = m.im; let o, L = []; try { o = P1(im); const d = await o.data(); let id = null; for (let p = 0; p < 6; p++) { const b = p * 56, s = d[b + 55]; if (s < .07) continue; const k = []; let c = 0; for (let i = 0; i < 17; i++) { const q = d[b + i * 3 + 2]; c += q; k.push([d[b + i * 3 + 1], d[b + i * 3], q]); } const e = { s, c: c / 17, k, b: [d[b + 52], d[b + 51], d[b + 54], d[b + 53]] }; if (m.sig && s > .16) { id = id || pixels(im); e.sig = sign(id, im.width, im.height, k); } L.push(e); } } finally { if (o) o.dispose(); im.close && im.close(); } post({ t: 'pose', id: m.id, at: m.at, L, ms: performance.now() - t0 }); return;
  }
  if (m.t === 'look') { const t0 = performance.now(), im = m.im, L = []; try { let id = null; for (const b of await look.see(im, .18)) { const k = stand(b), e = { s: b[0], k, b: b.slice(1) }; if (m.sig && b[0] > .3) { id = id || pixels(im); e.sig = sign(id, im.width, im.height, k); } L.push(e); } } finally { im.close && im.close(); } post({ t: 'look', at: m.at, L, ms: performance.now() - t0 }); return; }
  if (m.t === 'seg') { const o = S1(m.im); const d = await o.data(); o.dispose(); m.im.close && m.im.close(); const n = 256 * 256, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = Math.max(0, Math.min(255, d[i] * 255)); post({ t: 'seg', id: m.id, n: 256, a }, [a.buffer]); }
}
let q = Promise.resolve(); const take = d => { q = q.then(() => run(d)).catch(x => post({ t: 'err', id: d.id, on: d.t, msg: String(x && x.message || x) })); }; if (WK) self.onmessage = e => take(e.data);
/** если отдельный поток не завёлся (старый айфон), считаем в основном */
export const local = cb => { post = m => cb(m); return { postMessage: m => take(m) }; };
