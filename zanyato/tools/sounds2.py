# Добавляет в data/sounds.js звуки новых карт. Только настоящие записи CC0 (ESC-50/Freesound), источники — в CREDITS.md
import re, base64, subprocess, os, json, numpy as np, wave
from scipy.signal import butter, sosfilt
W = '/tmp/work/cut2'; os.makedirs(W, exist_ok=True); SR = 44100; E = '/tmp/work/esc/'; H = '/home/claude/reactor/heist3d/assets/sfx/'
def load(p, a=0, d=None): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32).copy(); i = int(a * SR); return x[i:i + int(d * SR)] if d else x[i:]
def hp(x, f, n=4): return sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x)
def lp(x, f, n=4): return sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x)
def fade(x, a=.004, b=.03): n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x
def norm(x, rms=None, pk=.9):
    if rms: e = np.sqrt(np.mean(np.sort(np.abs(x))[-max(200, len(x) // 3):] ** 2)); x = x * rms / max(e, 1e-5)
    p = np.abs(x).max(); return x * pk / p if (not rms or p > pk) else x
def loop(x, L, X): n, m = int(L * SR), int(X * SR); y = x[:n + m].copy(); k = np.linspace(0, 1, m); y[:m] = y[:m] * np.sqrt(k) + y[n:n + m] * np.sqrt(1 - k); return y[:n]
def pitch(x, r): i = np.arange(0, len(x) - 1, r); return np.interp(i, np.arange(len(x)), x).astype(np.float32)   # r>1 — выше и короче
OUT = {}
def put(n, x, br=64):
    f = f'{W}/{n}.wav'; w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-b:a', f'{br}k', '-ar', '32000' if br < 60 else '44100', f'{W}/{n}.mp3'], check=True); OUT[n] = open(f'{W}/{n}.mp3', 'rb').read()
def env(x, w=220): n = len(x) // w; return np.array([np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) for i in range(n)])
# поезд
put('rails', norm(loop(hp(load(E + '4-165845-A-45.wav', .1), 45), 4.2, .5), .24), 56); put('tunnel', fade(norm(load(E + '4-168446-A-45.wav', 0, 2.6), .34), .12, 1.2), 56)
sq = norm(pitch(hp(load(E + '3-103401-C-33.wav', .95, 2.9), 500), 1.95), .3); n = len(sq); lowb = norm(lp(load(E + '4-168446-A-45.wav', .15, n / SR), 500), .4); t = np.linspace(0, 1, n); put('brake', fade(norm(sq * np.clip(t * 7, 0, 1) * np.clip((1 - t) * 3, 0, 1) * .75 + lowb * np.exp(-t * 2.2), .32), .01, .35), 64)
put('cartroll', norm(loop(hp(load(E + '3-151269-A-35.wav', .4), 130), 2.6, .5), .2), 56)
# клуб: стук клавиш и тихий гул
ty = hp(load(E + '4-167155-A-32.wav'), 180); hm = load(H + 'hum.mp3'); hm = np.tile(hm, 1 + len(ty) // max(1, len(hm)))[:len(ty)]; put('hum', norm(loop(norm(ty, .2) + norm(hm, .05), 4.2, .5), .2), 56)
# дача
put('crickets', norm(loop(load(H + 'crickets.mp3', .3), 3.6, .5), .2), 56); put('thunder', fade(norm(load(H + 'thunder_crack.mp3'), .36), .003, .4), 56); put('rain', fade(norm(load(H + 'storm_rain.mp3', .5, 6.5), .2), .5, 1.6), 56)
x = load(E + '4-188287-A-9.wav'); put('honk0', fade(norm(pitch(lp(x[int(.04 * SR):int(.33 * SR)], 4200), .74), .3), .008, .07), 56); put('honk1', fade(norm(pitch(lp(x[int(1.47 * SR):int(1.74 * SR)], 4200), .68), .3), .01, .07), 56)
h = load(E + '4-232495-A-6.wav'); put('hen0', fade(norm(h[:int(.24 * SR)], .26), .004, .05), 56); put('hen1', fade(norm(h[int(1.15 * SR):int(1.62 * SR)], .26), .006, .09), 56)
g = hp(load(E + '3-94342-A-25.wav'), 600); e = env(g); L = []
for i in np.argsort(-e):
    if all(abs(i - j) > 60 for j in L) and 12 < i < len(e) - 40: L.append(i)
    if len(L) == 3: break
for k, i in enumerate(L): put(f'grass{k}', fade(norm(g[(i - 9) * 220:(i + 26) * 220], .24), .006, .07))
put('leaves', fade(norm(pitch(g[int(1.0 * SR):int(3.4 * SR)], 1.5), .24), .1, .6), 56)
s = open('data/sounds.js', encoding='utf8').read(); s = s[:s.rindex('};')]; [s := re.sub(rf',?\n?"{k}":"[^"]*"', '', s) for k in OUT]; s = s.rstrip().rstrip(',') + ',\n' + ',\n'.join(f'"{k}":"{base64.b64encode(v).decode()}"' for k, v in OUT.items()) + '};\n'; open('data/sounds.js', 'w', encoding='utf8').write(s)
print({k: f'{len(v) // 1024}КБ' for k, v in OUT.items()}, 'всего', len(s) // 1024, 'КБ', 'шаги на', [round(i * 220 / SR, 2) for i in L])
