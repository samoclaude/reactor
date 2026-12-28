# Собирает data/snd.bin: только записи настоящих звуков, без музыки и без синтеза. Источники — в CREDITS.md
import re, base64, subprocess, os, json, struct, numpy as np, wave
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; W = '/home/claude/w/snd/cut'; os.makedirs(W, exist_ok=True); C = '/home/claude/w/snd/cdda/sound/CC-Sounds/'; H = '/home/claude/reactor/heist3d/assets/sfx/'; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p, a=0, d=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32).copy(); i = int(a * SR); return x[i:i + int(d * SR)] if d else x[i:]
hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x).astype(np.float32); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x).astype(np.float32)
def fade(x, a=.0008, b=.03): n, m = max(1, int(a * SR)), int(min(b, len(x) / SR * .8) * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 1.6; return x
def onset(x, th=.12): i = np.argmax(np.abs(x) > th * np.abs(x).max()); return x[max(0, i - 60):]
def pitch(x, r): i = np.arange(0, len(x) - 1, r); return np.interp(i, np.arange(len(x)), x).astype(np.float32)
def sat(x, g=1.6): return np.tanh(x / np.abs(x).max() * g) / np.tanh(g)
def norm(x, p=.9): return x / np.abs(x).max() * p
def mix(*L): n = max(len(x) for x in L); o = np.zeros(n, np.float32); [o.__setitem__(slice(0, len(x)), o[:len(x)] + x) for x in L]; return o
def at(x, t): return np.concatenate([np.zeros(int(t * SR), np.float32), x])
OUT = {}
def put(n, x, br=64):
    f = f'{W}/{n}.wav'; w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-b:a', f'{br}k', '-ar', '44100', f'{W}/{n}.mp3'], check=True); OUT[n] = open(f'{W}/{n}.mp3', 'rb').read()
F = C + 'fire_gun/'; RL = C + 'reload/'
# выстрелы
hg = onset(load(F + 'handguns/handgun_1.ogg')); put('berkut0', fade(sat(mix(hg[:int(1.0 * SR)], lp(hg[:int(.3 * SR)], 160) * 1.2), 2.0), b=.55), 96)
R5 = [onset(load(F + f'rifles/automatic_rifle/indoor_gunfire/556_auto_rifle_shot_0{i}.ogg')) for i in (1, 2, 3)]
for i, x in enumerate(R5): put(f'bars{i}', fade(sat(mix(x[:int(.42 * SR)], lp(x[:int(.2 * SR)], 180) * .8), 2.4), b=.22), 96); y = pitch(hp(x, 220), 1.28); put(f'osa{i}', fade(sat(y[:int(.24 * SR)], 2.0), b=.14) * .82, 80)
sg = onset(load(F + 'shotguns/shotgun_1.ogg')); put('tulpar0', fade(sat(mix(sg[:int(1.15 * SR)], lp(sg[:int(.35 * SR)], 140) * 1.3), 2.0), b=.6), 96)
m1 = onset(load(F + 'generic/genericgun_1.ogg')); bx = onset(load(C + 'explosion/default/explosion_default_1.ogg')); put('sunkar0', fade(sat(mix(m1, R5[1] * .28, lp(bx, 240)[:int(.8 * SR)] / np.abs(bx).max() * .55 * np.abs(m1).max()), 2.0), b=.6), 96)
# механика
P = [load(RL + f'pocket_pistol/pocket_pistol_load_0{i}.ogg') for i in (1, 2, 3, 4)]; B = [load(RL + f'mag_fed_bolt_action_rifle/bolt_action_rifle_load_0{i}.ogg') for i in (1, 2, 3, 4)]; cutx = lambda x, a, d, b=.04: fade(x[int(a * SR):int((a + d) * SR)], .002, b)
put('p_out', norm(cutx(P[0], .115, .13), .75)); put('p_in', norm(mix(cutx(P[1], .66, .15), cutx(P[0], .34, .12) * .5), .9)); put('p_slide', norm(cutx(P[3], .985, .24, .1), .9))
put('r_out', norm(cutx(B[2], .06, .22, .08), .75)); put('r_in', norm(cutx(B[0], 2.27, .33, .12), .9)); put('r_slide', norm(cutx(B[3], 2.51, .26, .1), .9)); put('pump', norm(mix(cutx(B[1], 2.17, .20, .06), at(cutx(B[1], 2.485, .26, .1), .24)), .95), 80); put('bolt', norm(mix(cutx(B[2], .06, .22, .08), at(cutx(B[2], 3.365, .28, .1), .33)), .9), 80)
S = [load(RL + f'tube_fed_shotgun/shell_load_0{i}.ogg') for i in (1, 2, 3, 4)]; put('shell0', norm(cutx(S[0], .38, .16), .85)); put('shell1', norm(cutx(S[1], .50, .16), .85)); put('shell2', norm(cutx(S[3], .56, .28, .1), .85))
put('dry', norm(onset(load(F + 'empty_1.ogg')), .7)); b0, b1 = load(F + 'brass_eject.ogg'), load(F + 'brass_eject_1.ogg'); put('brass0', norm(cutx(b0, .60, .30, .15), .5), 56); put('brass1', norm(cutx(b1, 1.38, .34, .15), .5), 56); put('brass2', norm(cutx(b0, .07, .18, .08), .5), 56)
# попадания: записи Kenney из наших прошлых игр
z = dict(re.findall(r'"(\w+)":"([A-Za-z0-9+/=]{200,})"', open('/home/claude/reactor/zanyato/data/sounds.js').read()))
def zz(n): p = f'{W}/z_{n}.mp3'; open(p, 'wb').write(base64.b64decode(z[n])); return onset(load(p), .06)
tk, ck, ck2, th, th1, po, wh, wh1, cl = [zz(n) for n in ('tick0', 'clink0', 'clink2', 'thud0', 'thud1', 'pop0', 'whoosh0', 'whoosh1', 'claps')]
put('hit', fade(norm(mix(hp(pitch(tk, 1.25), 900) / np.abs(tk).max(), hp(pitch(onset(load(F + 'empty_1.ogg')), 1.5), 1200) * .5)[:int(.09 * SR)], .8), b=.04)); put('head', fade(norm(mix(pitch(ck, 1.12)[:int(.35 * SR)], hp(tk, 900)[:int(.08 * SR)] * .6), .85), b=.2)); put('kill', fade(norm(mix(norm(lp(pitch(th, .8), 900)), at(norm(pitch(ck2, .92)) * .55, .02), norm(po) * .5)[:int(.5 * SR)], .92), b=.25), 80)
put('hurt', fade(norm(mix(norm(lp(th1, 1400)), norm(hp(pitch(th, 1.3), 300)) * .5)[:int(.28 * SR)], .95), b=.14), 80); put('swap', fade(norm(wh, .5), b=.08), 56); put('spawn', fade(norm(mix(norm(wh1) * .6, at(norm(cutx(P[3], .985, .24, .1)), .16)), .8), b=.1), 72)
put('heart', fade(norm(load(H + 'heart.mp3'), .8), b=.05), 56); put('tap', fade(norm(load(H + 'button.mp3'), .6), b=.03), 56); put('beep', fade(norm(load(H + 'key.mp3'), .7), b=.03), 56); put('go', fade(norm(load(H + 'access.mp3'), .7), b=.1), 64); put('bad', fade(norm(load(H + 'denied.mp3'), .6), b=.05), 56); put('win', fade(norm(cl, .8), b=.8), 64); put('shield', fade(norm(load(H + 'zap.mp3'), .55), b=.1), 56); put('snap', fade(norm(load(H + 'flash.mp3'), .7), b=.1), 56)
# дроны: гул — пылесос, разогнанный почти вдвое; петля ровно секунда, хвост заранее сведён с началом (см. Sound.loop)
v = hp(pitch(load(f'{W}/z_vac.mp3') if os.path.exists(f'{W}/z_vac.mp3') else zz('vac'), 1.85), 160); a, Lp, fd, pd = int(.29 * SR), SR, int(.24 * SR), int(.11 * SR); y = v[a - int(.05 * SR):a + Lp + pd].copy() if len(v) >= a + Lp + pd else np.pad(v, (0, a + Lp + pd - len(v)), 'wrap')[a - int(.05 * SR):a + Lp + pd].copy(); o = int(.05 * SR); w_ = np.linspace(0, 1, fd) ** .5; w2 = np.linspace(1, 0, fd) ** .5
y[o + Lp - fd:o + Lp] = y[o + Lp - fd:o + Lp] * w2 + v[a - fd:a] * w_; y[o + Lp:o + Lp + pd] = v[a:a + pd]; put('hum', norm(y, .7), 72)
bs, bh = onset(load(C + 'explosion/small/explosion_small.ogg')), onset(load(C + 'explosion/huge/explosion_huge_2.ogg')); put('boom', fade(norm(mix(norm(bs), norm(lp(bh, 900)[:int(.7 * SR)]) * .55, at(norm(pitch(ck2, .8)) * .28, .05), at(norm(pitch(ck, .7)) * .2, .19)), .92), b=.35), 80); put('boom2', fade(norm(bh[:int(1.9 * SR)], .95), b=1.0), 80)
sv, zp = load(H + 'servo.mp3'), load(H + 'zap.mp3'); q_ = norm(pitch(sv[int(.08 * SR):int(.62 * SR)], .62)); put('charge', fade(norm(q_ * np.linspace(.25, 1, len(q_)), .7), .03, .06), 56); put('plasma', fade(norm(mix(norm(pitch(zp, .82))[:int(.3 * SR)], norm(pitch(wh, .9)) * .6), .8), b=.12), 64)
# гранаты и закупка: всё из тех же записей
bd, lc, crk = onset(load(C + 'explosion/default/explosion_default_2.ogg')), onset(load(C + 'fire_gun/launchers/launcher_1.ogg')), load(H + 'thunder_crack.mp3'); sl = lambda x, d: x[:int(d * SR)]
put('he', fade(norm(sat(mix(norm(bd), norm(lp(bh, 700)[:int(1.7 * SR)]) * .75, norm(fade(hp(crk, 300), .001, .7)) * .22, at(norm(pitch(ck2, .7)) * .12, .10), at(norm(pitch(ck, .62)) * .10, .26)), 1.9), .96), b=.9), 88)
put('bang', fade(norm(sat(mix(norm(hp(sl(R5[1], .35), 500)), norm(hp(bd, 900)) * .9, norm(hp(crk, 1200)) * .45), 2.6), .96), b=.45), 80)
for i, (c, r) in enumerate(((ck, .80), (zz('clink3'), .72))): put(f'clank{i}', fade(norm(mix(norm(pitch(c, r)), norm(lp(th, 900))[:int(.10 * SR)] * .55, at(norm(pitch(c, r * 1.12)) * .35, .13)), .7), b=.12), 56)
# звон в ушах: удар по металлу (Kenney), растянутый из коротких кусочков записи
c = pitch(ck2, 1.5); e = np.sqrt(np.convolve(c ** 2, np.ones(960) / 960, 'same')) + 1e-4; c = (c / e)[int(.03 * SR):int(.12 * SR)]; g = int(.06 * SR); rg = np.zeros(int(3.4 * SR), np.float32); rn = np.random.default_rng(7); win = np.hanning(g).astype(np.float32)
for i in range(0, len(rg) - g, g // 4): j = rn.integers(0, len(c) - g); rg[i:i + g] += c[j:j + g] * win
rg = sosfilt(butter(2, [4300, 6600], 'band', fs=SR, output='sos'), rg).astype(np.float32); put('ring', fade(norm(rg * np.exp(-np.arange(len(rg)) / SR * .85), .5), .06, .8), 48)
# смок: хлопок запала и шипение (газировка Kenney и дождь по крыше, срезанный снизу)
fz, rn_ = zz('fizz'), hp(load(H + 'rain_van.mp3', 2, 4.2), 2200, 4); n = len(rn_); gs = np.zeros(n, np.float32); q = fade(norm(fz), .08, .25); i = 0
while i < n - len(q): gs[i:i + len(q)] += q; i += int(len(q) * .45)
put('hiss', fade(norm(mix(norm(lc) * .75, (norm(gs) * .34 + norm(lp(rn_, 9000)) * .62) * np.minimum(1, np.arange(n) / SR / .12) * np.exp(-np.arange(n) / SR * .62)), .8), b=1.0), 64)
put('pin', fade(norm(mix(norm(cutx(load(H + 'snip.mp3'), .02, .16)), at(norm(pitch(tk, 1.3)) * .5, .07)), .7), b=.06), 56)
ks = onset(zz('keys')); put('cash', fade(norm(mix(norm(cutx(P[1], .66, .12)) * .7, at(norm(sl(ks, .34)) * .6, .03)), .75), b=.14), 56)
put('vest', fade(norm(mix(norm(cutx(load(H + 'cloth2.mp3'), .30, .50, .12)) * .75, at(norm(onset(zz('lock'))[:int(.22 * SR)]) * .7, .36)), .8), b=.10), 56)
# нож: взмах и попадание (клинки — rubberduck, CC0)
RD = '/home/claude/1993velezpadilla-source/config-old-3/assets/audio/cc0_horror_library/'; bl = [onset(load(f'{RD}rpg_sfx_rubberduck/blade_0{i}.ogg'), .05) for i in (1, 2, 3)]; fl_ = onset(load(f'{RD}breaking_falling_hits/bfh1_hit_08.ogg'))
put('slash', fade(norm(mix(norm(hp(pitch(wh1, 1.35), 500)) * .9, at(norm(hp(pitch(bl[1], 1.1), 1500)) * .28, .03)), .75), .004, .1), 64); put('stab', fade(norm(mix(norm(lp(fl_, 1500)), norm(hp(pitch(bl[0], 1.15), 1800))[:int(.16 * SR)] * .34), .9), .001, .1), 64)
h = {}; b = b''
for k, v in OUT.items(): h[k] = [len(b), len(v)]; b += v
j = json.dumps(h, separators=(',', ':')).encode(); open(f'{ROOT}/data/snd.bin', 'wb').write(struct.pack('<I', len(j)) + j + b); print(len(OUT), 'звуков', (len(b) + len(j)) // 1024, 'КБ')
