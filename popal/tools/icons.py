# Обрезает рендеры из items.py и кладёт в img/i_*.webp: python icons.py <папка с png>
import sys, os
from PIL import Image
D = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'img')
for n in sys.argv[2:] or ('he', 'fl', 'sm', 'kev', 'helm', 'med'):
    q = Image.open(f'{D}/{n}.png').convert('RGBA'); b = q.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); q = q.crop(b); k = 220 / q.height; q = q.resize((max(1, round(q.width * k)), 220), Image.LANCZOS); q.save(f'{O}/i_{n}.webp', quality=88, method=6); print(n, q.size, os.path.getsize(f'{O}/i_{n}.webp'))
