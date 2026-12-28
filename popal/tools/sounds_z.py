# Собирает data/snd_z.bin: голоса и земля для режима «Зомби». Только записи CC0, источники — в CREDITS.md
import subprocess, os, json, struct, sys, numpy as np, wave
from scipy.signal import butter, sosfilt
SR = 48000; W = '/home/claude/w/snd/z'; L = '/home/claude/1993velezpadilla-source/config-old-3/assets/audio/cc0_horror_library/'; H = '/home/claude/reactor/heist3d/assets/sfx/'; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p, a=0, d=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32).copy(); i = int(a * SR); return x[i:i + int(d * SR)] if d else x[i:]
hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x).astype(np.float32); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x).astype(np.float32)
def fade(x, a=.004, b=.08): n, m = max(1, int(a * SR)), int(min(b, len(x) / SR * .8) * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 1.6; return x
def trim(x, th=.03): i = np.nonzero(np.abs(x) > th * np.abs(x).max())[0]; return x[max(0, i[0] - 100):i[-1] + 2000]
def pitch(x, r): i = np.arange(0, len(x) - 1, r); return np.interp(i, np.arange(len(x)), x).astype(np.float32)
norm = lambda x, p=.9: x / np.abs(x).max() * p
def even(x, rms=.20): return np.tanh(x * rms / np.sqrt((x ** 2)[np.abs(x) > .02 * np.abs(x).max()].mean()) * 1.05) / 1.02      # все голоса одной громкости
def mix(*L): n = max(len(x) for x in L); o = np.zeros(n, np.float32); [o.__setitem__(slice(0, len(x)), o[:len(x)] + x) for x in L]; return o
at = lambda x, t: np.concatenate([np.zeros(int(t * SR), np.float32), x])
OUT = {}
def put(n, x, br=64):
    f = f'{W}/{n}.wav'; w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-b:a', f'{br}k', '-ar', '44100', f'{W}/{n}.mp3'], check=True); OUT[n] = open(f'{W}/{n}.mp3', 'rb').read()
    s = np.abs(np.fft.rfft(x)); q = np.fft.rfftfreq(len(x), 1 / SR); print(f'{n:8} {len(x) / SR:.2f} с  центр {int((s * q).sum() / s.sum())} Гц  rms {np.sqrt((x ** 2).mean()):.2f}')
Z = lambda i: trim(load(f'{L}zombies_artisticdude/zombies/zombie-{i}.wav')); C1 = lambda n: trim(load(f'{L}creature_rubberduck_01/{n}.ogg')); C2 = lambda n: trim(load(f'{L}creature_rubberduck_02/{n}.ogg')); B = lambda n: trim(load(f'{L}breaking_falling_hits/bfh1_{n}.ogg')); G = lambda i: trim(load(f'{L}footsteps_snow_gravel/Corsica_S-Walking_on_snow_covered_gravel_{i:02}.flac'))
if os.path.exists(L + 'footsteps_snow_gravel') and not os.path.exists(f'{L}footsteps_snow_gravel/Corsica_S-Walking_on_snow_covered_gravel_01.flac'):
    import glob; FL = {os.path.basename(p): p for p in glob.glob(L + 'footsteps_snow_gravel/**/*.flac', recursive=True)}; G = lambda i: trim(load(FL[f'Corsica_S-Walking_on_snow_covered_gravel_{i:02}.flac']))
if '--list' in sys.argv:
    for i in range(1, 25):
        x = Z(i); s = np.abs(np.fft.rfft(x)); q = np.fft.rfftfreq(len(x), 1 / SR); e = [np.sqrt((c ** 2).mean()) for c in np.array_split(x, 6)]; print(i, round(len(x) / SR, 2), int((s * q).sum() / s.sum()), int(q[1:][np.argmax(s[1:])]), [round(float(v / max(e)), 1) for v in e])
    sys.exit()
# стоны на ходу
for k, (i, r) in enumerate(((16, .94), (17, .92), (18, .95), (21, .97), (19, 1.0), (20, .95))): put(f'zm{k}', fade(even(pitch(Z(i), r)), b=.15), 56)
# бросается: коротко и зло; умер: выдох и шлепок
for k, (i, r) in enumerate(((8, 1.0), (12, 1.04), (4, .96))): put(f'za{k}', fade(even(pitch(Z(i), r), .26)), 56)
th = B('hit_01')
for k, (i, r) in enumerate(((15, .86), (9, .9), (1, .84), (23, .92))): x = even(pitch(Z(i), r), .24); put(f'zd{k}', fade(norm(mix(x, at(norm(lp(th, 500)) * .8, len(x) / SR * .72)), .9), b=.12), 56)
# бегун — выше и чаще
for k, (i, r) in enumerate(((2, 1.22), (14, 1.26), (22, 1.2))): put(f'zf{k}', fade(even(pitch(Z(i), r), .22)), 56)
# громила: те же голоса вдвое ниже и рык поверх
a, b, c = pitch(Z(17), .56), pitch(C2('roar_05'), .62), pitch(Z(16), .5); put('roar', fade(norm(np.tanh(mix(norm(a), at(norm(b) * .8, .05), norm(lp(c, 700)) * .6) * 1.5), .95), .01, .5), 80); put('growl', fade(even(pitch(Z(18), .6), .26), b=.2), 64)
# земля: гравий и камни
R = [B(f'rock_falling_0{i}') for i in (1, 3, 5, 9)]; K = [B('rock_breaking_01'), B('rock_breaking_02'), B('rock_breaking_03')]
for k in range(3): put(f'dig{k}', fade(norm(mix(norm(pitch(K[k], .74)) * .8, at(norm(pitch(G(k * 3 + 1), .8)) * .7, .05), at(norm(pitch(R[k], .82)) * .7, .16), at(norm(pitch(G(k * 3 + 2), .72)) * .55, .34)), .85), b=.2), 64)
# рой: гром снизу и осыпь
t = load(H + 'thunder1.mp3'); e = np.convolve(np.abs(t), np.ones(4800) / 4800, 'same'); j = max(0, int(np.argmax(e)) - int(.5 * SR)); q = lp(t[j:j + int(3.2 * SR)], 260); q = norm(np.tanh(norm(q) * 2.4)); put('quake', fade(norm(mix(q, *[at(norm(pitch(R[i % 4], .7 + .05 * i)) * .42, .25 + i * .36) for i in range(7)]), .95), .05, 1.0), 72)
# шаг громилы, удар по игроку, плюха при попадании
put('stomp', fade(norm(mix(norm(lp(pitch(B('hit_02'), .6), 420)), at(norm(pitch(R[2], .8)) * .28, .05)), .95), b=.2), 64); put('claw', fade(norm(mix(norm(C2('attack_02'))[:int(.3 * SR)] * .7, norm(lp(B('hit_05'), 1500))), .9), b=.1), 56)
for k, n in enumerate(('hit_08', 'hit_09', 'hit_11')): put(f'thud{k}', fade(norm(lp(pitch(B(n), .92), 1700), .8), .001, .08), 56)
h = {}; b = b''
for k, v in OUT.items(): h[k] = [len(b), len(v)]; b += v
j = json.dumps(h, separators=(',', ':')).encode(); open(f'{ROOT}/data/snd_z.bin', 'wb').write(struct.pack('<I', len(j)) + j + b); print(len(OUT), 'звуков', (len(b) + len(j)) // 1024, 'КБ')
