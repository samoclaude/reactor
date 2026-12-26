# Картинки для новых карт: python tools/tex_maps.py [train club yard]
import sys, os, json, math, random
WANT = sys.argv[1:] or ['train', 'club', 'yard']; sys.argv = ['textures', '/tmp/work/texdump']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
import textures as TX
OUT = 'build/tex'; TX.OUT = OUT
class Sheet:
    def __init__(s, w, h, bg='#808080'): s.w, s.h = w, h; s.s, s.c = surf(w, h); s.c.set_source_rgb(*rgb(bg)); s.c.paint(); s.reg = {}
    def at(s, n, x, y, w, h): s.reg[n] = [x, y, w, h]; s.c.save(); s.c.translate(x, y); s.c.rectangle(0, 0, w, h); s.c.clip(); return s.c, w, h
    def end(s): s.c.restore()
    def save(s, n, k=5): save(grain(arr(s.s), 2, k), n); json.dump(dict(w=s.w, h=s.h, reg=s.reg), open(f'{OUT}/{n}.json', 'w'))
def fill(c, x, y, w, h, col, a=1): c.set_source_rgba(*rgb(col), a); c.rectangle(x, y, w, h); c.fill()
def rr(c, x, y, w, h, r): c.new_sub_path(); [c.arc(X, Y, r, a, a + math.pi / 2) for X, Y, a in ((x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0), (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi))]; c.close_path()
def dot(c, x, y, r, col, a=1): c.set_source_rgba(*rgb(col), a); c.arc(x, y, r, 0, 7); c.fill()
F = 'Dela Gothic One'
def rt(c, s, x, y, size, col, font='DejaVu Sans'): c.select_font_face(font, 0, 1); c.set_font_size(size); text(c, s, x - c.text_extents(s)[4], y, size, col, font, a='l')   # по правому краю
# ---------------------------------------------------------------- поезд
if 'train' in WANT:
    # линолеум: бежевый, в крапинку, с ромбиками
    S = 512; n1 = noise(S, S, 64, 3); n2 = noise(S, S, 4, 5); a = np.zeros((S, S, 3), np.float32); a[:] = np.array(rgb('#b98f63')); yy, xx = np.mgrid[0:S, 0:S]; T = S // 4; d = np.abs((xx % T) - T / 2) + np.abs((yy % T) - T / 2); a[d < T * .16] = np.array(rgb('#8d6240')); e = np.minimum(xx % T, yy % T); a[e < 3] *= .86
    a *= (.93 + .1 * n1 + .07 * (n2 - .5))[..., None]; r = np.random.default_rng(4); k = r.random((S, S)) > .985; a[k] *= 1.16; save(a * 255, 'lino')
    A = Sheet(1024, 1024)
    c, w, h = A.at('runner', 0, 0, 1024, 236); fill(c, 0, 0, w, h, '#8c1c2c'); [fill(c, 0, y, w, t, cc) for y, t, cc in ((8, 10, '#e6b04a'), (24, 26, '#1f2d57'), (56, 5, '#e6b04a'), (h - 18, 10, '#e6b04a'), (h - 50, 26, '#1f2d57'), (h - 61, 5, '#e6b04a'))]
    for i in range(8): X = 64 + i * 128; cross(c, X, h / 2, 40, '#f1dfb8', 7, inner='#e6b04a'); c.set_source_rgb(*rgb('#e6b04a')); [(c.save(), c.translate(X + 64, h / 2), c.rotate(math.pi / 4), c.rectangle(-9, -9, 18, 18), c.fill(), c.restore())]
    A.end()
    c, w, h = A.at('table', 0, 240, 250, 340); fill(c, 0, 0, w, h, '#f7efdc'); fill(c, 0, 0, w, 58, '#1f5fa8'); text(c, 'АЛМАТЫ', w / 2, 20, 23, '#ffffff'); text(c, 'АСТАНА', w / 2, 43, 23, '#ffd23f')
    for i, (t, s_) in enumerate((('Алматы', '18:40'), ('Шу', '22:55'), ('Балқаш', '03:10'), ('Мойынты', '05:20'), ('Қарағанды', '08:45'), ('Астана', '11:30'))): y = 84 + i * 43; text(c, t, 22, y, 24 if len(t) < 8 else 20, '#23263a', a='l'); text(c, s_, 206, y, 23, '#c33a2f'); fill(c, 14, y + 19, w - 28, 2, '#d9cdb0')
    A.end()
    c, w, h = A.at('route', 254, 240, 420, 260); fill(c, 0, 0, w, h, '#dfe9cf'); c.set_source_rgb(*rgb('#9cc7e0')); c.move_to(150, 110); c.curve_to(200, 80, 260, 130, 330, 95); c.curve_to(350, 110, 300, 135, 240, 140); c.curve_to(200, 145, 160, 135, 150, 110); c.fill(); c.set_source_rgb(*rgb('#b9a383')); [(c.move_to(230 + i * 40, 250), c.line_to(255 + i * 40, 205 - i % 2 * 12), c.line_to(282 + i * 40, 250), c.fill()) for i in range(4)]
    P = [(330, 215), (225, 205), (190, 165), (140, 130), (125, 85), (150, 40)]; c.set_source_rgb(*rgb('#d8402f')); c.set_line_width(7); c.move_to(*P[0]); [c.line_to(*q) for q in P[1:]]; c.stroke(); [dot(c, *q, 9, '#ffffff') or dot(c, *q, 5.5, '#d8402f') for q in P]; text(c, 'Алматы', 338, 192, 21, '#23263a'); text(c, 'Астана', 212, 34, 21, '#23263a'); A.end()
    c, w, h = A.at('nosmoke', 678, 240, 140, 140); fill(c, 0, 0, w, h, '#ffffff'); c.set_source_rgb(*rgb('#23263a')); c.rectangle(34, 66, 62, 13); c.fill(); fill(c, 98, 66, 9, 13, '#e08a3c'); c.set_source_rgb(*rgb('#d8302a')); c.set_line_width(13); c.arc(70, 70, 54, 0, 7); c.stroke(); c.move_to(32, 32); c.line_to(108, 108); c.stroke(); A.end()
    c, w, h = A.at('exit', 822, 240, 200, 76); fill(c, 0, 0, w, h, '#0f7a45'); text(c, 'ШЫҒУ', w / 2, h / 2, 46, '#eafff2'); A.end()
    c, w, h = A.at('news', 678, 384, 200, 146); fill(c, 0, 0, w, h, '#efe9da'); text(c, 'СКАНВОРД', w / 2, 16, 19, '#c33a2f'); r = random.Random(3)
    for i in range(12):
        for j in range(7): fill(c, 10 + i * 15, 32 + j * 15, 14, 14, '#2b2f3a' if r.random() < .24 else '#ffffff')
    A.end()
    c, w, h = A.at('check', 882, 320, 130, 130); [fill(c, i * 16.25, j * 16.25, 16.3, 16.3, '#f0d9ae' if (i + j) % 2 else '#7a4a26') for i in range(8) for j in range(8)]; A.end()
    c, w, h = A.at('cloth', 0, 584, 300, 150); fill(c, 0, 0, w, h, '#fbf6ea'); [fill(c, 0, y, w, 7, '#d8402f') for y in (10, h - 17)]; [(c.save(), c.translate(30 + i * 60, 118), horn(c, 40, '#2f6fb0', 6), c.restore()) for i in range(5)]; A.end()
    c, w, h = A.at('quilt', 304, 504, 300, 230); fill(c, 0, 0, w, h, '#355f8f'); c.set_line_width(5); c.set_source_rgba(*rgb('#8fb4dd'), .75)
    for i in range(-6, 9): c.move_to(i * 48, 0); c.line_to(i * 48 + h, h); c.move_to(i * 48 + h, 0); c.line_to(i * 48, h)
    c.stroke(); fill(c, 0, 0, w, 34, '#fdfaf2'); A.end()
    c, w, h = A.at('white', 610, 540, 30, 30); fill(c, 0, 0, w, h, '#ffffff'); A.end()
    A.save('d_train')
# ---------------------------------------------------------------- клуб
if 'club' in WANT:
    S = 1024; s_, c = surf(S, S); fill(c, 0, 0, S, S, '#2b2658'); r = random.Random(12); COLS = ['#a8409c', '#3484b4', '#7450d8', '#bd8234', '#3aa389']
    c.set_line_cap(1); c.set_line_join(1)
    for i in range(92): # ковёр как в игровых залах: загогулины, кольца, треугольники — приглушённые, чтобы не спорили с игроками
        x, y, k, col = r.random() * S, r.random() * S, r.randrange(4), r.choice(COLS); a = r.random() * 6.28; q = r.uniform(.7, 1.25)
        for dx in (-S, 0, S):
            for dy in (-S, 0, S):
                if not (-90 < x + dx < S + 90 and -90 < y + dy < S + 90): continue
                c.save(); c.translate(x + dx, y + dy); c.rotate(a); c.scale(q, q); c.set_source_rgba(*rgb(col), .78); c.set_line_width(9)
                if k == 0: c.arc(0, 0, 22, 0, 7); c.stroke()
                elif k == 1: c.move_to(-46, 0); [c.curve_to(-46 + j * 23 + 8, (-1) ** j * 26, -46 + j * 23 + 15, (-1) ** j * 26, -46 + (j + 1) * 23, 0) for j in range(4)]; c.stroke()
                elif k == 2: c.move_to(0, -24); c.line_to(22, 16); c.line_to(-22, 16); c.close_path(); c.stroke()
                else: [dot(c, j * 20 - 20, 0, 6.5, col, .8) for j in range(3)]
                c.restore()
    a = arr(s_); n1 = noise(S, S, 5, 2); n2 = noise(S, S, 90, 4); a = a * (.86 + .2 * n1 + .1 * n2)[..., None]; save(a, 'carpet')
    A = Sheet(1024, 1024)
    c, w, h = A.at('neon', 0, 0, 640, 170); fill(c, 0, 0, w, h, '#120c26'); glow = np.zeros((h, w), np.uint8)
    text(c, 'БРАТАН', w / 2, 66, 104, '#ff4fb0', F); text(c, 'компьютерный клуб 24/7', w / 2, 142, 30, '#4fe4ff'); A.end()
    c, w, h = A.at('price', 644, 0, 210, 300); fill(c, 0, 0, w, h, '#15122b'); fill(c, 0, 0, w, 50, '#ffcf3f'); text(c, 'ПРАЙС', w / 2, 26, 30, '#1b1431', F)
    for i, (t, q) in enumerate((('1 час', '600 ₸'), ('3 часа', '1500 ₸'), ('Ночь', '2500 ₸'), ('Донер', '1400 ₸'), ('WC', 'по очереди'))): y = 80 + i * 45; text(c, t, 14, y, 22, '#ffffff', a='l'); rt(c, q, w - 12, y, 21 if i < 4 else 16, '#6ff0ff'); fill(c, 12, y + 19, w - 24, 2, '#3a3168')
    A.end()
    c, w, h = A.at('p1', 858, 0, 166, 240); fill(c, 0, 0, w, h, '#e2352f'); dot(c, w / 2, 96, 58, '#ffcf3f'); dot(c, w / 2, 96, 40, '#e2352f'); dot(c, w / 2, 96, 24, '#ffcf3f'); c.set_source_rgb(1, 1, 1); c.set_line_width(7); [(c.move_to(w / 2 + a * 32, 96 + b * 32), c.line_to(w / 2 + a * 76, 96 + b * 76), c.stroke()) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; text(c, 'ТУРНИР', w / 2, 188, 25, '#ffffff', F); text(c, '5 на 5, в субботу', w / 2, 218, 15, '#ffffff'); A.end()
    c, w, h = A.at('p2', 858, 244, 166, 240); fill(c, 0, 0, w, h, '#2f1c63'); [fill(c, 0, 96 + i * 7, w, 7, cc) for i, cc in enumerate(('#ff5fa8', '#ff7fa0', '#ff9f98', '#ffbf90'))]; dot(c, w / 2, 96, 42, '#ffd23f'); fill(c, 0, 124, w, 116, '#1c1240'); c.set_source_rgb(*rgb('#ff4fb0')); c.set_line_width(3); [(c.move_to(w / 2 + i * 9, 124), c.line_to(w / 2 + i * 46, 200), c.stroke()) for i in range(-3, 4)]; [(c.move_to(0, y), c.line_to(w, y), c.stroke()) for y in (132, 145, 165, 192)]; fill(c, 0, 200, w, 40, '#1c1240'); text(c, 'ГОНКИ', w / 2, 220, 30, '#4fe4ff', F); A.end()
    c, w, h = A.at('p3', 644, 304, 210, 150); fill(c, 0, 0, w, h, '#fff4e2'); fill(c, 0, 0, w, 10, '#2f6fb0'); text(c, 'НЕ ОРИ', w / 2, 48, 36, '#1b1431', F); text(c, 'в микрофон', w / 2, 86, 27, '#e2352f'); text(c, 'Админ всё слышит', w / 2, 122, 17, '#5a5470'); A.end()
    c, w, h = A.at('top', 0, 174, 300, 200); fill(c, 0, 0, w, h, '#10232b'); text(c, 'ТОП НЕДЕЛИ', w / 2, 28, 28, '#8bff7a', F); [(text(c, t, 20, 74 + i * 42, 25, '#ffffff', a='l'), rt(c, q, w - 18, 74 + i * 42, 25, '#ffcf3f')) for i, (t, q) in enumerate((('1  Ернур', '2450'), ('1  Темирлан', '2450'), ('3  admin', '12')))]; A.end()
    c, w, h = A.at('kb', 304, 174, 170, 62); fill(c, 0, 0, w, h, '#14131f'); [[(c.set_source_rgb(*[.35 + .6 * max(0, math.cos((i / 15 + j * .06 + k / 3) * 6.283)) for k in range(3)]), c.rectangle(5 + i * 10.8, 6 + j * 11, 8.6, 8.4), c.fill()) for i in range(15)] for j in range(4)]; fill(c, 40, 51, 80, 7, '#c9c4e6'); A.end()
    c, w, h = A.at('pad', 478, 174, 162, 120); fill(c, 0, 0, w, h, '#191631'); c.set_source_rgb(*rgb('#ff4fb0')); c.set_line_width(4); c.rectangle(3, 3, w - 6, h - 6); c.stroke(); [(c.save(), c.translate(w / 2, h / 2), horn(c, 44, '#3d3570', 7), c.restore()) for _ in (0,)]; A.end()
    for n, X, bg, cols in (('v1', 0, '#c8232c', ['#e2352f', '#2f8fd8', '#4fae63', '#ffb02e', '#ffffff']), ('v2', 204, '#1c5fb0', ['#ffcf3f', '#ff8a3d', '#8bd15a', '#d86fd0', '#e2352f'])):
        c, w, h = A.at(n, X, 380, 200, 330); fill(c, 0, 0, w, h, bg); fill(c, 12, 16, 128, 236, '#e9f7ff'); r = random.Random(X)
        for j in range(5):
            y = 22 + j * 46
            for i in range(5): X_ = 18 + i * 24; q = r.choice(cols); rr(c, X_, y + 4, 18, 32, 4 if n == 'v1' else 2); c.set_source_rgb(*rgb(q)); c.fill(); fill(c, X_ + 3, y + 14, 12, 7, '#ffffff', .85)
            fill(c, 12, y + 38, 128, 5, '#9fb0bd')
        fill(c, 150, 30, 40, 64, '#0f1626'); text(c, '350', 170, 48, 18, '#57ffb0'); [fill(c, 154 + i * 12, 64 + j * 10, 9, 7, '#c9d2da') for i in range(3) for j in range(3)]; fill(c, 156, 112, 28, 8, '#0f1626'); fill(c, 12, 266, 128, 40, '#0f1626'); text(c, 'СУ' if n == 'v1' else 'СНЕК', 170, 160, 20 if n == 'v1' else 13, '#ffffff', F); A.end()
    c, w, h = A.at('marq', 408, 380, 200, 60); fill(c, 0, 0, w, h, '#ffcf3f'); text(c, 'ЗМЕЙКА', w / 2, 30, 29, '#1b1431', F); A.end()
    c, w, h = A.at('snake', 408, 444, 200, 160); fill(c, 0, 0, w, h, '#0f2a1a'); [fill(c, 10 + x * 18, 8 + y * 18, 16, 16, q) for x, y, q in [(2, 6, '#8bff7a'), (3, 6, '#8bff7a'), (4, 6, '#8bff7a'), (5, 6, '#8bff7a'), (5, 5, '#8bff7a'), (5, 4, '#8bff7a'), (6, 4, '#8bff7a'), (7, 4, '#d8ff7a'), (8, 2, '#ff5f5f')]]; A.end()
    c, w, h = A.at('mat', 612, 460, 240, 110); fill(c, 0, 0, w, h, '#3b3f55'); c.set_source_rgb(*rgb('#ffcf3f')); c.set_line_width(5); c.rectangle(8, 8, w - 16, h - 16); c.stroke(); text(c, 'САЛЕМ!', w / 2, h / 2, 35, '#ffcf3f', F); A.end()
    c, w, h = A.at('rug', 612, 574, 330, 330); fill(c, 0, 0, w, h, '#4a2f7f'); c.save(); c.translate(w / 2, h / 2); [dot(c, 0, 0, R_, q) for R_, q in ((160, '#6a3fc0'), (140, '#231a4a'), (118, '#6a3fc0'), (104, '#2f8fa8'), (70, '#231a4a'))]; cross(c, 0, 0, 46, '#ffcf3f', 8); c.restore(); A.end()
    c, w, h = A.at('white', 946, 574, 30, 30); fill(c, 0, 0, w, h, '#ffffff'); A.end()
    A.save('d_club', 4)
# ---------------------------------------------------------------- дача
if 'yard' in WANT:
    S = 1024; r = np.random.default_rng(6); n1 = noise(S, S, 128, 3); n2 = noise(S, S, 32, 5); n3 = noise(S, S, 8, 7); a = np.zeros((S, S, 3), np.float32); g1, g2, g3 = [np.array(rgb(h)) for h in ('#7fae4a', '#5f9440', '#98bf58')]; k = np.clip(n1 * .7 + n2 * .5 - .1, 0, 1)[..., None]; a[:] = g2 * (1 - k) + g1 * k; a = a * (1 - .35 * (n3[..., None] > .66)) + g3 * .35 * (n3[..., None] > .66)
    s_, c = surf(S, S); c.set_source_rgba(0, 0, 0, 0); c.set_operator(1); c.paint(); c.set_operator(2); rd = random.Random(4); c.set_line_cap(1)
    for i in range(5200): # травинки мазками
        x, y = rd.random() * S, rd.random() * S; L = rd.uniform(7, 19); an = rd.uniform(-2.0, -1.1); col = rd.choice(['#a9cf62', '#8dbb4e', '#548a3a', '#4b7f37', '#c4dc74']); c.set_source_rgba(*rgb(col), rd.uniform(.45, .9)); c.set_line_width(rd.uniform(1.6, 3.2))
        for dx in (0, -S if x > S - 24 else S if x < 24 else 0):
            for dy in (0, -S if y > S - 24 else S if y < 24 else 0): c.move_to(x + dx, y + dy); c.line_to(x + dx + math.cos(an) * L, y + dy + math.sin(an) * L); c.stroke()
    for i in range(46): x, y = rd.uniform(20, S - 20), rd.uniform(20, S - 20); col = rd.choice(['#fff6e2', '#ffd84f', '#fff6e2']); [dot(c, x + math.cos(q) * 4.6, y + math.sin(q) * 4.6, 3.3, col) for q in [j * 1.2566 for j in range(5)]]; dot(c, x, y, 2.6, '#e8a92e')
    b = np.frombuffer(s_.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32) / 255; al = b[..., 3:4]; a = a * (1 - al) + b[..., [2, 1, 0]]; save(a * 255, 'grass')
    S = 512; n1 = noise(S, S, 64, 9); n2 = noise(S, S, 7, 2); a = np.zeros((S, S, 3), np.float32); a[:] = np.array(rgb('#7a5236')); a *= (.8 + .3 * n1 + .22 * (n2 - .5))[..., None]; st = r.random((S, S)) > .9975; st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((S, S))) > 0; a[st] = np.array(rgb('#b59a7e')); save(a * 255, 'soil')
    # доски: светлые, с сучками
    S = 512; s_, c = surf(S, S); rd = random.Random(9); W_ = S / 4
    for i in range(4):
        base = np.array(rgb(rd.choice(['#c48e58', '#b98350', '#cb9862', '#b07a48']))); c.set_source_rgb(*base); c.rectangle(i * W_, 0, W_, S); c.fill()
        for j in range(16): x = i * W_ + rd.uniform(3, W_ - 3); c.set_source_rgba(*(base * rd.uniform(.72, .92)), .5); c.set_line_width(rd.uniform(1, 2.6)); A_ = rd.uniform(1, 5); c.move_to(x, 0); [c.line_to(x + math.sin(t / 8 * 6.283 + i) * A_, t * S / 8) for t in range(1, 9)]; c.stroke()
        for j in range(2): x, y = i * W_ + rd.uniform(24, W_ - 24), rd.uniform(40, S - 40); [(c.set_source_rgba(*(base * q), .8), c.save(), c.translate(x, y), c.scale(.6, 1), c.arc(0, 0, R_, 0, 7), c.restore(), c.fill()) for q, R_ in ((.7, 13), (.82, 9), (.55, 5))]
        c.set_source_rgba(.2, .11, .05, .75); c.rectangle(i * W_ - 2, 0, 4, S); c.fill()
    a = arr(s_); save(a, 'planks')
    A = Sheet(1024, 1024)
    c, w, h = A.at('path', 0, 0, 420, 420); fill(c, 0, 0, w, h, '#c7a981'); rd = random.Random(2) # брусчатка-дорожка
    for j in range(6):
        for i in range(-1, 5): x, y = i * 96 + (j % 2) * 48, j * 70; rr(c, x + 5, y + 5, 86, 60, 15); q = rd.uniform(.88, 1.06); c.set_source_rgb(*[min(1, v * q) for v in rgb(rd.choice(['#a89c92', '#b7a798', '#9c948f']))]); c.fill()
    A.end()
    c, w, h = A.at('cloth', 424, 0, 330, 200); fill(c, 0, 0, w, h, '#fdf8ee'); [fill(c, i * 33, 0, 16.5, h, '#e2453a', .55) for i in range(10)]; [fill(c, 0, i * 33.3, w, 16.6, '#e2453a', .55) for i in range(6)]; A.end()
    c, w, h = A.at('sign', 758, 0, 180, 90); fill(c, 0, 0, w, h, '#f1dfb8'); text(c, 'ЗЛОЙ ГУСЬ', w / 2, 30, 23, '#b8302a', F); text(c, 'во дворе', w / 2, 63, 22, '#3a2a1c'); A.end()
    c, w, h = A.at('news', 758, 94, 150, 110); fill(c, 0, 0, w, h, '#efe9da'); [fill(c, 8 + (i % 2) * 70, 24 + (i // 2) * 14, 62, 6, '#8d8a80') for i in range(12)]; text(c, 'ОГОРОД', w / 2, 13, 17, '#3f7f3a'); A.end()
    c, w, h = A.at('rug', 424, 204, 330, 190); fill(c, 0, 0, w, h, '#a32a2a'); [fill(c, x, 0, 9, h, '#f0cf8a') for x in (12, w - 21)]; [(c.save(), c.translate(w / 2 + i * 84, h / 2), cross(c, 0, 0, 34, '#f3dcae', 7, inner='#e0a53a'), c.restore()) for i in (-1, 0, 1)]; A.end()
    c, w, h = A.at('win', 0, 424, 170, 170); fill(c, 0, 0, w, h, '#ffd98a'); fill(c, 0, 0, w, h * .4, '#ffe7b0'); [(c.set_source_rgba(*rgb('#fff8ea'), .9), c.move_to(x0, 0), c.curve_to(x0, 60, x1, 90, x2, 150), c.line_to(x2, 0), c.close_path(), c.fill()) for x0, x1, x2 in ((72, 60, 0), (98, 110, 170))]; A.end()
    c, w, h = A.at('kilt', 174, 424, 200, 260); fill(c, 0, 0, w, h, '#4f86c4'); [(c.save(), c.translate(20 + i * 40, 20 + j * 40), c.rotate(.785), fill(c, -13, -13, 26, 26, ['#ffcf3f', '#ff7a5a', '#fff6e6', '#8bd15a'][(i + j * 3) % 4]), c.restore()) for i in range(5) for j in range(7)]; A.end()
    c, w, h = A.at('white', 380, 424, 30, 30); fill(c, 0, 0, w, h, '#ffffff'); A.end()
    c, w, h = A.at('drag', 424, 398, 330, 300); fill(c, 0, 0, w, h, '#7fae4a'); A.end()
    A.save('d_yard', 4)
