# Собирает папку игры для сайта «Реактор»: python3 tools/site.py <куда> <версия>
# Отличия от страницы в Claude: приложение и работа без сети (общие для всех игр), превью ссылки, кнопка «Все игры», версии файлов против старого кэша.
import os, re, shutil, sys
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT, V = sys.argv[1], sys.argv[2]
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for d in ['src', 'data', 'img', 'fonts', 'lib']: shutil.copytree(os.path.join(SRC, d), os.path.join(OUT, d))
shutil.copytree(os.path.join(SRC, 'tools'), os.path.join(OUT, 'tools'), ignore=shutil.ignore_patterns('__pycache__'))   # скрипты, которыми собраны модели, свет и звуки
for f in ['style.css', 'CREDITS.md']: shutil.copy(os.path.join(SRC, f), OUT)
shutil.copy(os.path.join(SRC, 'cover.jpg'), OUT)
h = open(os.path.join(SRC, 'index.html'), encoding='utf8').read()
h = re.sub(r'<meta name="claude:search"[^>]*>\n', '', h)
mods = [f'{d}/{f}' for d in ['src', 'data', 'lib'] for f in sorted(os.listdir(os.path.join(SRC, d))) if f.endswith('.js')]
imp = ',\n'.join(f'  "./{m}": "./{m}?v={V}"' for m in mods)
head = f"""<link rel="manifest" href="../manifest.webmanifest">
<link rel="apple-touch-icon" href="../icons/apple-touch-icon.png">
<meta property="og:title" content="Занято!">
<meta property="og:description" content="Один туалет, два брата и четыре места: квартира, поезд, компьютерный клуб, дача с гусем. Заходи, кто дольше просидит?">
<meta property="og:type" content="website">
<meta property="og:image" content="https://samoclaude.github.io/reactor/zanyato/cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="style.css?v={V}">
<!-- ?v= у модулей, чтобы браузер не брал старые из кэша: версию меняет tools/site.py -->
<script type="importmap">
{{ "imports": {{
{imp} }} }}
</script>
<script>window.BUILD = '{V}'; window.HUB = '../games/';</script>"""
assert '<link rel="stylesheet" href="style.css">' in h
h = h.replace('<link rel="stylesheet" href="style.css">', head)
h = h.replace('<script type="module" src="src/main.js"></script>', f"""<script type="module" src="./src/main.js?v={V}"></script>
<script>if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).catch(() => {{}}));</script>""")
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(h)
print('готово', OUT, len(mods), 'модулей,', sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs) // 1024, 'КБ')
