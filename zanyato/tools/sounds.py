# Собирает data/sounds.js: только записи настоящих звуков и голоса. Без музыки.
import re, base64, subprocess, os, sys, glob, numpy as np, wave
W = '/tmp/work/cut'; os.makedirs(W, exist_ok=True); SR = 44100
TUM = glob.glob('/tmp/claude-tool-results/*/*225a0cba.js')[0]; HUB = '/home/claude/samoclaude/reactor/heist3d/assets/sfx/'; ESC = '/tmp/work/snd/'; VO = '/tmp/work/voice/'
tum = dict(re.findall(r'"(\w+)":"([A-Za-z0-9+/=]{200,})"', open(TUM).read()))
def load(p, a=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; x = np.frombuffer(subprocess.run(c, stdout=subprocess.PIPE, check=True).stdout, np.float32).copy(); i = int(a * SR); return x[i:i + int(d * SR)] if d else x[i:]
def fade(x, a=.004, b=.03): n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x
def norm(x, rms=None, pk=.9): 
    if rms: e = np.sqrt(np.mean(np.sort(np.abs(x))[-max(200, len(x) // 3):] ** 2)); x = x * rms / max(e, 1e-5)
    p = np.abs(x).max(); return x * pk / p if (not rms or p > pk) else x
def trim(x, th=.02): i = np.where(np.abs(x) > th * np.abs(x).max())[0]; return x[max(0, i[0] - 200):i[-1] + 1200]
def loop(x, L, X): n, m = int(L * SR), int(X * SR); y = x[:n + m].copy(); k = np.linspace(0, 1, m); y[:m] = y[:m] * np.sqrt(k) + y[n:n + m] * np.sqrt(1 - k); return y[:n]
OUT = {}
def put(n, x, br=64): 
    f = f'{W}/{n}.wav'; w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-b:a', f'{br}k', '-ar', '32000' if br < 60 else '44100', f'{W}/{n}.mp3'], check=True); OUT[n] = open(f'{W}/{n}.mp3', 'rb').read()
for n in ('wood0 wood1 wood2 wood3 hard0 hard1 hard2 hard3 soft0 soft1 soft2 jump0 jump1 jump2 land0 land1 bump0 bump1 thud0 thud1 thud2 clink0 clink1 clink2 clink3 whoosh0 whoosh1 slide tick0 tick1 tick2 fizz pop0 pop1 bubble0 bubble1 spring0 spring1 plop0 tap').split(): OUT[n] = base64.b64decode(tum[n])
put('lock', fade(norm(trim(load(HUB + 'lock.mp3')), .3))); put('turn', fade(norm(trim(load(HUB + 'safe_click.mp3')), .28))); put('dark', fade(norm(trim(load(HUB + 'breaker.mp3')), .32))); put('light', fade(norm(load(HUB + 'spark.mp3'), .2)[:int(.7 * SR)], b=.2)); put('keys', fade(norm(trim(load(HUB + 'jewel.mp3')), .26))); put('zap', fade(norm(trim(load(HUB + 'zap.mp3')), .22))); put('fall', fade(norm(trim(load(HUB + 'cloth1.mp3')), .2))); put('cough', fade(norm(trim(load(HUB + 'cough2.mp3')), .22))); put('dock', fade(norm(trim(load(HUB + 'plug.mp3')), .26)))
put('vac', norm(loop(load(ESC + '4-146200-A-36.wav', 1.0), 2.6, .5), .2), 56); put('flush', fade(norm(load(ESC + '1-28005-A-18.wav', 0, 3.7), .26), .01, .9), 56); put('door', fade(norm(load(ESC + '2-118624-A-30.wav', 0, .95), .34), b=.1)); put('knock0', fade(norm(load(ESC + '3-144510-A-30.wav', 0, .92), .32), b=.06)); put('knock1', fade(norm(load(ESC + '3-154378-A-30.wav', 0, .5), .3), b=.08)); put('below', fade(norm(load(ESC + '2-133889-A-30.wav', 0, 1.75), .34), b=.2)); put('courier', fade(norm(load(ESC + '1-103999-A-30.wav', 0, 1.05), .3), b=.08))
put('meow', fade(norm(load(ESC + '2-110011-A-5.wav', 0, 1.0), .24), b=.15), 56); put('hiss', fade(norm(load(ESC + '3-146972-A-5.wav', .06, .75), .24), b=.12), 56); put('laugh', fade(norm(load(ESC + '3-119459-A-26.wav', .05, 3.3), .22), b=.4), 56); put('claps', fade(norm(load(ESC + '3-130330-A-22.wav', 0, 2.9), .22), b=.6), 56); put('gulp', fade(norm(load(ESC + '3-133977-A-29.wav', 0, .34), .26), b=.05)); put('slap', fade(norm(trim(load(ESC + '2-76408-A-22.wav', .28, .25)), .34), b=.05)); put('creak', fade(norm(load(ESC + '1-51805-A-33.wav', .5, .9), .16), b=.2))
def voice(f, pre, L):
    x = load(VO + f)
    for n, a, b in L: y = trim(x[int(max(0, a - .045) * SR):int((b + .03) * SR)], .03); put(pre + n, fade(norm(y, .27), .006, .04), 56)
voice('a.wav', 'a_', [('out', .08, 1.5), ('long', 1.66, 3.05), ('open', 3.25, 4.42), ('busy', 4.56, 5.46), ('five', 5.6, 7.0), ('just', 7.12, 8.44), ('hey', 8.56, 9.78), ('ouch', 10.0, 10.6), ('yes', 10.88, 11.48), ('opa', 11.6, 12.48)])
voice('b.wav', 'b_', [('out', .07, 1.44), ('long', 1.76, 3.14), ('open', 3.33, 4.18), ('busy', 4.32, 5.22), ('five', 5.35, 6.28), ('just', 6.4, 7.62), ('hey', 7.76, 9.06), ('ouch', 9.28, 10.06), ('yes', 10.24, 10.84), ('opa', 11.12, 12.08)])
voice('c.wav', 'n_', [('stomp', .08, 1.36), ('quiet', 1.84, 2.8), ('post', 2.96, 4.0)])
os.makedirs('data', exist_ok=True); open('data/sounds.js', 'w').write('// Записи настоящих звуков (CC0: Freesound, Kenney; Pixabay) и реплики (ElevenLabs). Источники — в CREDITS.md\nexport default {' + ',\n'.join(f'"{k}":"{base64.b64encode(v).decode()}"' for k, v in OUT.items()) + '};\n'); print(len(OUT), 'звуков', sum(map(len, OUT.values())) // 1024, 'КБ', {k: len(v) // 1024 for k, v in OUT.items() if len(v) > 9000})
