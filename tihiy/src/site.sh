#!/bin/bash
# the game as a folder of the «Реактор» site:  ./site.sh <version>
set -e
V=${1:-1.0}; S=/home/claude/reactor/tihiy; cd /home/claude/th/game && ./build.sh min && mkdir -p $S/data $S/src $S/tools && rm -f $S/data/* && cp public/data/*.bin $S/data/ && cp public/game.js $S/game.js && cp fonts.css $S/fonts.css && cp src/*.js index.src.html build.sh single.sh site.sh play.cjs bot.js $S/src/ && cp /tmp/cover.jpg /tmp/phone.jpg $S/ 2>/dev/null || true
for d in world nanny tex snd tts; do mkdir -p $S/tools/$d; cp ../$d/*.py $S/tools/$d/; done
V=$V python3 - <<'P'
import glob,os,json,struct
V=os.environ['V']; R='/home/claude/th/game/public/'; O='/home/claude/reactor/tihiy/'; H={}; B=[]; o=0
for f in sorted(glob.glob(R+'data/*.webp')): b=open(f,'rb').read(); H[os.path.basename(f)]=[o,len(b)]; B.append(b); o+=len(b)
j=json.dumps(H,separators=(',',':')).encode(); open(O+'data/textures.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(B))
T=sum(os.path.getsize(f) for f in glob.glob(O+'data/*.bin') if not f.endswith('snd.bin'))
D='Хоррор на прохождение: ночь, заброшенный санаторий, камера и фонарик. Иди тихо, она слышит.'
open(O+'index.html','w').write(f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Тихий час</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#000000">
<meta name="description" content="{D}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23080a08'/%3E%3Cpath d='M32 30 8 62h48z' fill='%23e8dfc8' opacity='.35'/%3E%3Ccircle cx='32' cy='24' r='9' fill='%23e8dfc8'/%3E%3C/svg%3E">
<link rel="manifest" href="../manifest.webmanifest">
<link rel="apple-touch-icon" href="../icons/apple-touch-icon.png">
<meta property="og:title" content="Тихий час">
<meta property="og:description" content="{D}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://samoclaude.github.io/reactor/tihiy/cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="fonts.css?v={V}">
<style>
html,body{{margin:0;height:100%;background:#000}}
#pre{{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:#000;color:#b9b2a4;font:300 18px/1.4 'PT Sans',sans-serif;letter-spacing:.12em}}
#ph{{position:fixed;inset:0;overflow:auto;display:flex;flex-direction:column;justify-content:flex-end;gap:14px;padding:24px max(24px,env(safe-area-inset-right)) calc(34px + env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left));background:linear-gradient(180deg,#0000 30%,#000d 72%),#000 url(phone.jpg) center/cover;color:#ece7da;font:400 17px/1.5 'PT Sans',system-ui,sans-serif}}
#ph[hidden],#pre[hidden]{{display:none}}
#ph h1{{margin:0;font:300 clamp(54px,19vw,96px)/.98 Oswald,sans-serif;letter-spacing:.1em;text-transform:uppercase}}
#ph p{{margin:0;max-width:30em}}
#ph button{{appearance:none;border:0;border-radius:12px;min-height:54px;padding:0 22px;background:#e8dfc8;color:#14120c;font:700 18px 'PT Sans',system-ui,sans-serif;align-self:stretch;max-width:420px}}
#ph a{{color:inherit;opacity:.7;padding:8px 0}}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="pre">Загрузка…</div>
<div id="ph" hidden>
  <h1>Тихий час</h1>
  <p>Это игра для компьютера: нужны клавиатура, мышь и звук погромче. Отправь ссылку и открой её на ноутбуке в Chrome или Edge.</p>
  <button type="button" id="send">Отправить ссылку</button>
  <a href="../games/">‹ Все игры</a>
</div>
<script>
// На телефоне играть нечем (нет клавиатуры и мыши), поэтому тяжёлые файлы там не качаем. ?pc — открыть всё равно.
(() => {{
  const phone = matchMedia('(pointer:coarse)').matches && !matchMedia('(any-pointer:fine)').matches && !/[?&]pc/.test(location.search);
  if (phone) {{
    document.getElementById('pre').hidden = true; document.getElementById('ph').hidden = false;
    const b = document.getElementById('send'), url = location.origin + location.pathname;
    b.onclick = async () => {{
      try {{ if (navigator.share) {{ await navigator.share({{ title: 'Тихий час', url }}); return; }} }} catch (e) {{ if (e && e.name === 'AbortError') return; }}
      try {{ await navigator.clipboard.writeText(url); b.textContent = 'Ссылка скопирована'; }} catch (e) {{ b.textContent = url.replace(/^https?:\\/\\//, ''); }}
    }};
    return;
  }}
  window.__V = '{V}'; window.__PK = 'data/textures.bin'; window.__HUB = '../games/'; window.__DL = {{ total: {T} }};
  const s = document.createElement('script'); s.src = 'game.js?v={V}'; s.onerror = () => {{ document.getElementById('pre').textContent = 'Не загрузилось. Обнови страницу'; }}; document.body.append(s);
}})();
</script>
</body>
</html>
'''); print('v',V,'total',round(T/1e6,1),'MB', len(H),'textures')
P
du -sh $S $S/src $S/tools; ls -la $S $S/data
