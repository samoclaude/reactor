# Рисованные текстуры: паркет, плитка, ковры с орнаментом, экраны, плакаты.
import cairocffi as cairo, numpy as np, math, random, sys
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else 'build/tex'
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def arr(s): a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()]; return a[:, :, [2, 1, 0]].copy()
def noise(h, w, cell, seed, tile=True):
    r = np.random.default_rng(seed); gh, gw = h // cell, w // cell; g = r.random((gh, gw)); ys, xs = np.arange(h) / cell, np.arange(w) / cell; y0, x0 = ys.astype(int), xs.astype(int); fy, fx = ys - y0, xs - x0; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0 % gh][:, x0 % gw]; b = g[y0 % gh][:, (x0 + 1) % gw]; c = g[(y0 + 1) % gh][:, x0 % gw]; d = g[(y0 + 1) % gh][:, (x0 + 1) % gw]
    return (a * (1 - fx) + b * fx) * (1 - fy)[:, None] + (c * (1 - fx) + d * fx) * fy[:, None]
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/{n}.png')

# --- паркет «ёлочка», бесшовный: клетка 8×8 дощечек
def parquet(S=768):
    a = np.zeros((S, S, 3), np.float32); L, W = S // 4, S // 16                     # доска 4:1
    base = [rgb('#b98552'), rgb('#c4915c'), rgb('#ad7846'), rgb('#cc9c68'), rgb('#a8733f'), rgb('#bf8a55')]
    rnd = random.Random(4); yy, xx = np.mgrid[0:S, 0:S]; g1 = noise(S, S, 12, 1); g2 = noise(S, S, 4, 2); long = noise(S, S, 48, 7)
    done = np.zeros((S, S), bool); k = 0
    for i in range(-8, 24):
        for j in range(-6, 12):
            for o in (0, 1):
                # горизонтальная и вертикальная дощечки ёлочки
                x0 = i * W + j * 2 * L * 0; y0 = 0
                if o == 0: X, Y, w, h = (i * W + j * L * 2), (i * W), L, W
                else: X, Y, w, h = (i * W + L + j * L * 2), (i * W - L + W), W, L
                rnd2 = random.Random((i % 16) * 131 + (j % 2) * 17 + o * 7 + ((i // 16) * 0)); c = np.array(rnd2.choice(base)) * (0.93 + 0.14 * rnd2.random())
                ys = np.arange(Y, Y + h) % S; xs = np.arange(X, X + w) % S; ix = np.ix_(ys, xs)
                gr = (np.sin((g1[ix] * 5 + (np.arange(h)[:, None] if o == 0 else np.arange(w)[None, :]) * 0.42 + long[ix] * 9)) * 0.5 + 0.5)
                t = 0.9 + 0.1 * gr + 0.05 * (g2[ix] - 0.5); u = np.minimum(np.arange(h)[:, None], h - 1 - np.arange(h)[:, None]); v = np.minimum(np.arange(w)[None, :], w - 1 - np.arange(w)[None, :]); e = np.minimum(u, v); edge = np.clip((e + 0.4) / 2.2, 0, 1) * 0.42 + 0.58
                a[ix] = c[None, None] * (t * edge)[:, :, None]; done[ix] = True
    assert done.all(), 'дыры в паркете'
    save(a * 255, 'wood')
def tiles(name, S, n, cols, grout, g=3, var=.05, pattern=None, bev=True, seed=3):
    a = np.zeros((S, S, 3), np.float32); a[:] = np.array(rgb(grout)); T = S // n; rnd = np.random.default_rng(seed)
    for i in range(n):
        for j in range(n):
            c = np.array(rgb(cols[(i + j) % len(cols)] if pattern is None else pattern(i, j))) * (1 - var / 2 + var * rnd.random()); y0, x0 = i * T + g // 2, j * T + g // 2; h = T - g; yy, xx = np.mgrid[0:h, 0:h]; e = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, h - 1 - xx)).astype(np.float32)
            sh = 0.86 + 0.14 * np.clip(e / 3.0, 0, 1) if bev else 1.0; hl = 0.05 * np.clip(1 - np.minimum(yy, xx) / 5.0, 0, 1); gl = 0.03 * (yy / h - 0.5)
            a[y0:y0 + h, x0:x0 + h] = np.clip(c[None, None] * np.asarray(sh)[..., None] + (hl - gl)[..., None], 0, 1)
    save(a * 255, name)
parquet()
tiles('kitchen', 512, 2, ['#efe4d0', '#c9684a'], '#b9a88e', 6, .05)
tiles('bathwall', 512, 5, ['#f3a9b6'], '#fbe6e6', 6, .07)
tiles('bathfloor', 512, 8, ['#fbf4ee', '#3a3346'], '#cfc4c4', 4, .05)

# --- орнамент «қошқар мүйіз» (бараньи рога)
def horn(c, s, col, lw):
    """пара завитков из общей точки (0,0) вверх"""
    c.save(); c.set_source_rgb(*rgb(col)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for k in (-1, 1):
        c.save(); c.scale(k, 1); c.move_to(0, 0); c.curve_to(0, -.55 * s, .16 * s, -.95 * s, .52 * s, -.95 * s); c.curve_to(.92 * s, -.95 * s, 1.0 * s, -.36 * s, .62 * s, -.3 * s); c.curve_to(.36 * s, -.27 * s, .3 * s, -.62 * s, .54 * s, -.64 * s); c.set_line_width(lw); c.stroke(); c.restore()
    c.restore()
def cross(c, x, y, s, col, lw, dia=True, inner=None):
    for i in range(4):
        c.save(); c.translate(x, y); c.rotate(i * math.pi / 2); c.translate(0, -.12 * s); horn(c, s, col, lw); c.restore()
    if dia:
        c.save(); c.translate(x, y); c.rotate(math.pi / 4); r = .2 * s; c.rectangle(-r, -r, 2 * r, 2 * r); c.set_source_rgb(*rgb(inner or col)); c.fill(); c.restore()
def carpet(c, x, y, w, h, bg, bd, fg, ac, fringe=True, med=1):
    c.save(); c.translate(x, y); c.rectangle(0, 0, w, h); c.clip()
    if fringe:
        c.set_source_rgb(*rgb('#efe0bd')); c.paint(); f = 10
        c.set_source_rgba(.45, .36, .25, .55); c.set_line_width(1.4)
        for i in range(0, int(h), 6): c.move_to(0, i); c.line_to(f, i); c.move_to(w - f, i); c.line_to(w, i)
        c.stroke()
    else: f = 0
    c.rectangle(f, 0, w - 2 * f, h); c.set_source_rgb(*rgb(bd)); c.fill(); b = min(w, h) * .17
    # кайма из треугольников-«тұмарша» и малых рогов
    c.set_source_rgb(*rgb(ac)); c.set_line_width(3); c.rectangle(f + 6, 6, w - 2 * f - 12, h - 12); c.stroke()
    nx = max(4, round((w - 2 * f - 2 * b) / (b * 1.02))); ny = max(2, round((h - 2 * b) / (b * 1.02)))
    for i in range(nx):
        for k in (0, 1):
            X = f + b + (i + .5) * (w - 2 * f - 2 * b) / nx; c.save(); c.translate(X, h - b * .13 if k else b * .13); c.rotate(0 if k else math.pi); horn(c, b * .62, fg, b * .1); c.restore()
    for i in range(ny):
        for k in (0, 1):
            Y = b + (i + .5) * (h - 2 * b) / ny; c.save(); c.translate(w - f - b * .13 if k else f + b * .13, Y); c.rotate(-math.pi / 2 if k else math.pi / 2); horn(c, b * .62, fg, b * .1); c.restore()
    for X in (f + b / 2, w - f - b / 2):
        for Y in (b / 2, h - b / 2): cross(c, X, Y, b * .34, ac, b * .07)
    c.rectangle(f + b, b, w - 2 * f - 2 * b, h - 2 * b); c.set_source_rgb(*rgb(bg)); c.fill_preserve(); c.set_source_rgb(*rgb(ac)); c.set_line_width(4); c.stroke()
    iw, ih = w - 2 * f - 2 * b, h - 2 * b; n = max(1, round(iw / ih)) if med else 1; s = min(iw / n, ih) * .36
    for i in range(n):
        X, Y = f + b + (i + .5) * iw / n, h / 2; c.save(); c.translate(X, Y); c.scale(1, 1); c.rotate(math.pi / 4); q = s * 1.02; c.rectangle(-q, -q, 2 * q, 2 * q); c.restore(); c.set_source_rgb(*rgb(bd)); c.fill_preserve(); c.set_source_rgb(*rgb(ac)); c.set_line_width(3); c.stroke()
        cross(c, X, Y, s * .92, fg, s * .15, inner=ac)
        for dx in (-1, 1):
            for dy in (-1, 1):
                c.save(); c.translate(X + dx * (iw / n) * .5 * .97, Y + dy * ih * .5 * .97); c.rotate(math.atan2(dy, dx) - math.pi / 2 + math.pi); horn(c, s * .55, ac, s * .09); c.restore()
    c.restore()
def grain(a, seed=1, k=10): r = np.random.default_rng(seed); return a.astype(np.float32) + (r.random(a.shape[:2])[..., None] - .5) * k

# --- лист «картинок» 2048×1024
A, c = surf(2048, 1024); c.set_source_rgb(.5, .5, .5); c.paint(); REG = {}
def reg(n, x, y, w, h): REG[n] = [x, y, w, h]
def text(c, s, x, y, size, col, font='DejaVu Sans', bold=True, a='c'):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size); e = c.text_extents(s); c.move_to(x - (e[2] / 2 + e[0] if a == 'c' else 0), y - (e[3] / 2 + e[1])); c.set_source_rgb(*rgb(col)); c.show_text(s)
carpet(c, 0, 0, 900, 700, '#8e1f2f', '#1d2a52', '#f1dfb8', '#d99a2b'); reg('rug', 0, 0, 900, 700)
carpet(c, 904, 0, 720, 420, '#a32a2a', '#5a1626', '#f3dcae', '#e0a53a', fringe=False); reg('wallrug', 904, 0, 720, 420)
# телевизор: футбол «Темирлан — Ернур»
def tv(x, y, w, h):
    c.save(); c.translate(x, y); c.rectangle(0, 0, w, h); c.clip()
    for i in range(10): c.set_source_rgb(*rgb('#3fae4e' if i % 2 else '#37a046')); c.rectangle(i * w / 10, 0, w / 10 + 1, h); c.fill()
    c.set_source_rgba(1, 1, 1, .9); c.set_line_width(4); c.move_to(w / 2, 0); c.line_to(w / 2, h); c.stroke(); c.arc(w / 2, h / 2, h * .2, 0, 7); c.stroke(); c.rectangle(-10, h * .22, w * .14, h * .56); c.stroke(); c.rectangle(w - w * .14 + 10, h * .22, w * .14, h * .56); c.stroke()
    r = random.Random(3)
    for i in range(12):
        X, Y = r.uniform(.1, .9) * w, r.uniform(.24, .92) * h; c.set_source_rgba(0, .1, 0, .35); c.save(); c.translate(X + 4, Y + 8); c.scale(1, .5); c.arc(0, 0, 9, 0, 7); c.restore(); c.fill(); c.set_source_rgb(*rgb('#ff8a3d' if i % 2 else '#35c9e8')); c.arc(X, Y, 8, 0, 7); c.fill(); c.set_source_rgb(*rgb('#2a1c14')); c.arc(X, Y - 7, 4.5, 0, 7); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(w * .56, h * .42, 6, 0, 7); c.fill()
    c.set_source_rgba(.05, .06, .14, .92); c.rectangle(14, 12, 210, 34); c.fill(); text(c, 'ТЕМ 1:1 ЕРН', 119, 29, 21, '#ffffff'); c.set_source_rgb(*rgb('#ffd23f')); c.rectangle(228, 12, 62, 34); c.fill(); text(c, "89'", 259, 29, 20, '#1b1830'); c.restore()
tv(904, 424, 460, 260); reg('tv', 904, 424, 460, 260)
# монитор: шутер (свой, без чужих картинок)
def pc(x, y, w, h):
    c.save(); c.translate(x, y); c.rectangle(0, 0, w, h); c.clip(); g = cairo.LinearGradient(0, 0, 0, h * .6); g.add_color_stop_rgb(0, *rgb('#7cc4f0')); g.add_color_stop_rgb(1, *rgb('#ffe2ac')); c.set_source(g); c.paint()
    c.set_source_rgb(*rgb('#d8b06a')); c.rectangle(0, h * .5, w, h * .5); c.fill()
    for (X, Y, W2, H2, cc) in ((0, .18, .3, .5, '#c9975a'), (.72, .1, .28, .6, '#bd8a4e'), (.3, .3, .42, .22, '#e3bd80')): c.set_source_rgb(*rgb(cc)); c.rectangle(X * w, Y * h, W2 * w, H2 * h); c.fill()
    c.set_source_rgb(*rgb('#5a3d22')); c.rectangle(.44 * w, .36 * h, .13 * w, .17 * h); c.fill(); c.arc(.505 * w, .36 * h, .065 * w, math.pi, 0); c.fill()
    c.set_source_rgb(*rgb('#8a5a2c')); c.rectangle(.15 * w, .52 * h, .15 * w, .16 * h); c.fill(); c.set_source_rgb(*rgb('#6b4320')); c.set_line_width(3); c.rectangle(.15 * w, .52 * h, .15 * w, .16 * h); c.move_to(.15 * w, .52 * h); c.line_to(.3 * w, .68 * h); c.stroke()
    c.set_source_rgb(*rgb('#2b2f3a')); c.move_to(.6 * w, h); c.line_to(.56 * w, .74 * h); c.line_to(.62 * w, .7 * h); c.line_to(.82 * w, h); c.fill(); c.set_source_rgb(*rgb('#3fd2ff')); c.rectangle(.585 * w, .745 * h, .03 * w, .05 * h); c.fill()
    c.set_source_rgb(*rgb('#53ff6a')); c.set_line_width(2.5); X, Y = w / 2, h / 2
    for a, b, d, e in ((-13, 0, -5, 0), (13, 0, 5, 0), (0, -13, 0, -5), (0, 13, 0, 5)): c.move_to(X + a, Y + b); c.line_to(X + d, Y + e)
    c.stroke(); c.set_source_rgba(0, 0, 0, .55); c.rectangle(10, h - 34, 92, 24); c.rectangle(w - 102, h - 34, 92, 24); c.rectangle(w / 2 - 44, 8, 88, 24); c.fill(); text(c, '100', 56, h - 22, 17, '#ffffff'); text(c, '30/90', w - 56, h - 22, 17, '#ffffff'); text(c, '15 : 15', w / 2, 20, 16, '#ffffff'); c.restore()
pc(1368, 424, 380, 216); reg('pc', 1368, 424, 380, 216)
# плакат: горы и яблоко
def poster(x, y, w, h):
    c.save(); c.translate(x, y); c.rectangle(0, 0, w, h); c.clip(); g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *rgb('#ff9a5c')); g.add_color_stop_rgb(.7, *rgb('#ffe0a3')); c.set_source(g); c.paint(); c.set_source_rgb(*rgb('#fff3d6')); c.arc(w * .7, h * .28, w * .13, 0, 7); c.fill()
    for pts, cc in (([(0, .62), (.2, .42), (.36, .58), (.55, .34), (.78, .56), (1, .4), (1, 1), (0, 1)], '#6b6fa8'), ([(0, .76), (.25, .58), (.5, .78), (.74, .6), (1, .74), (1, 1), (0, 1)], '#3d3f77')):
        c.set_source_rgb(*rgb(cc)); c.move_to(*[pts[0][0] * w, pts[0][1] * h]); [c.line_to(a * w, b * h) for a, b in pts[1:]]; c.fill()
    c.set_source_rgb(1, 1, 1)
    for a, b, s in ((.2, .42, .07), (.55, .34, .09), (1, .4, .06)): c.move_to(a * w, b * h); c.line_to((a - s) * w, (b + s * .9) * h); c.line_to((a - s * .3) * w, (b + s * .6) * h); c.line_to((a + s * .2) * w, (b + s * .95) * h); c.line_to((a + s) * w, (b + s * .9) * h); c.fill()
    c.set_source_rgb(*rgb('#e2352f')); X, Y, r = w * .5, h * .84, w * .15; c.move_to(X, Y - r * .62); c.curve_to(X + r * .5, Y - r * 1.05, X + r * 1.25, Y - r * .6, X + r, Y + r * .2); c.curve_to(X + r * .8, Y + r * .95, X + r * .3, Y + r * 1.05, X, Y + r * .86); c.curve_to(X - r * .3, Y + r * 1.05, X - r * .8, Y + r * .95, X - r, Y + r * .2); c.curve_to(X - r * 1.25, Y - r * .6, X - r * .5, Y - r * 1.05, X, Y - r * .62); c.fill(); c.set_source_rgb(*rgb('#5a3520')); c.set_line_width(3); c.move_to(X, Y - r * .6); c.curve_to(X, Y - r * .9, X + r * .1, Y - r * 1.05, X + r * .2, Y - r * 1.15); c.stroke(); c.set_source_rgb(*rgb('#4d9a3c')); c.save(); c.translate(X + r * .55, Y - r * 1.0); c.rotate(-.5); c.scale(1, .45); c.arc(0, 0, r * .45, 0, 7); c.restore(); c.fill(); c.restore()
poster(1628, 0, 200, 280); reg('poster', 1628, 0, 200, 280)
# постер: мяч
c.save(); c.translate(1832, 0); c.rectangle(0, 0, 200, 280); c.clip(); c.set_source_rgb(*rgb('#1f7a53')); c.paint(); c.set_source_rgb(*rgb('#2a9468')); [(c.rectangle(0, i * 40, 200, 20), c.fill()) for i in range(7)]
c.set_source_rgb(1, 1, 1); c.arc(100, 130, 62, 0, 7); c.fill(); c.set_source_rgb(*rgb('#1b1830'))
def penta(X, Y, r, a0): [c.line_to(X + r * math.cos(a0 + i * 1.2566), Y + r * math.sin(a0 + i * 1.2566)) for i in range(5)]; c.close_path(); c.fill()
penta(100, 130, 21, -math.pi / 2)
for i in range(5): a = -math.pi / 2 + i * 1.2566; c.set_line_width(3); c.move_to(100 + 21 * math.cos(a), 130 + 21 * math.sin(a)); c.line_to(100 + 44 * math.cos(a), 130 + 44 * math.sin(a)); c.stroke()
c.save(); c.arc(100, 130, 62, 0, 7); c.clip(); [penta(100 + 58 * math.cos(-math.pi / 2 + i * 1.2566), 130 + 58 * math.sin(-math.pi / 2 + i * 1.2566), 17, math.pi / 2 + i * 1.2566) for i in range(5)]; c.restore(); text(c, 'ГОЛ!', 100, 235, 38, '#ffd23f'); c.restore(); reg('poster2', 1832, 0, 200, 280)
# коврик у входа
c.save(); c.translate(1628, 284); c.rectangle(0, 0, 404, 136); c.clip(); c.set_source_rgb(*rgb('#6b4a2f')); c.paint(); c.set_source_rgb(*rgb('#8a6240')); c.set_line_width(8); c.rectangle(10, 10, 384, 116); c.stroke(); text(c, 'САЛЕМ', 202, 68, 66, '#f3dcae'); c.restore(); reg('mat', 1628, 284, 404, 136)
# коврик в туалете
c.save(); c.translate(0, 704); c.rectangle(0, 0, 300, 220); c.clip(); c.set_source_rgb(*rgb('#fff6ea')); c.paint(); c.set_source_rgb(*rgb('#53c2c4')); [(c.rectangle(0, 14 + i * 44, 300, 22), c.fill()) for i in range(5)]; c.restore(); reg('bathmat', 0, 704, 300, 220)
# узор кухонного полотенца/половика
c.save(); c.translate(304, 704); c.rectangle(0, 0, 420, 220); c.clip(); c.set_source_rgb(*rgb('#2c6e6b')); c.paint(); c.set_source_rgb(*rgb('#f1dfb8')); c.set_line_width(6)
for i in range(6): horn_x = 35 + i * 70; c.save(); c.translate(horn_x, 178); horn(c, 58, '#f1dfb8', 9); c.restore(); c.save(); c.translate(horn_x, 42); c.rotate(math.pi); horn(c, 58, '#e8a13c', 9); c.restore()
c.restore(); reg('kilim', 304, 704, 420, 220)
# плед дивана (клетка) и көрпе
c.save(); c.translate(728, 704); c.rectangle(0, 0, 172, 220); c.clip(); c.set_source_rgb(*rgb('#c23b3b')); c.paint()
for i in range(0, 240, 43): c.set_source_rgba(1, .9, .7, .55); c.rectangle(i, 0, 12, 220); c.fill(); c.rectangle(0, i, 172, 12); c.fill(); c.set_source_rgba(.1, .1, .25, .45); c.rectangle(i + 20, 0, 14, 220); c.fill(); c.rectangle(0, i + 20, 172, 14); c.fill()
c.restore(); reg('plaid', 728, 704, 172, 220)
# ночь за окном: горы и огни
def window(x, y, w, h):
    c.save(); c.translate(x, y); c.rectangle(0, 0, w, h); c.clip(); g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *rgb('#0f1d4a')); g.add_color_stop_rgb(1, *rgb('#3a5aa8')); c.set_source(g); c.paint(); r = random.Random(8); c.set_source_rgb(1, 1, 1)
    for i in range(40): c.arc(r.uniform(0, w), r.uniform(0, h * .5), r.uniform(.6, 1.7), 0, 7); c.fill()
    c.set_source_rgb(*rgb('#fff2c4')); c.arc(w * .76, h * .24, h * .1, 0, 7); c.fill()
    for pts, cc in (([(0, .6), (.14, .42), (.27, .56), (.43, .36), (.6, .58), (.8, .44), (1, .6), (1, 1), (0, 1)], '#8fa4d8'), ([(0, .72), (.2, .58), (.42, .72), (.66, .56), (1, .74), (1, 1), (0, 1)], '#22336e')): c.set_source_rgb(*rgb(cc)); c.move_to(pts[0][0] * w, pts[0][1] * h); [c.line_to(a * w, b * h) for a, b in pts[1:]]; c.fill()
    for i in range(16):
        X = i * w / 16; H = r.uniform(.12, .3) * h; c.set_source_rgb(*rgb('#121a3d')); c.rectangle(X, h - H, w / 16 + 1, H); c.fill()
        for k in range(12):
            if r.random() < .55: c.set_source_rgb(*rgb(r.choice(['#ffcf6b', '#ffe6a8', '#ff9d5c']))); c.rectangle(X + r.randint(2, max(3, int(w / 16) - 6)), h - H + r.uniform(4, H - 5), 3.4, 3.4); c.fill()
    c.restore()
window(904, 688, 460, 330); reg('window', 904, 688, 460, 330)
# мини-поле у ворот
c.save(); c.translate(1752, 424); c.rectangle(0, 0, 290, 230); c.clip()
for i in range(8): c.set_source_rgb(*rgb('#4aa857' if i % 2 else '#419c4e')); c.rectangle(i * 37, 0, 38, 230); c.fill()
c.set_source_rgba(1, 1, 1, .92); c.set_line_width(5); c.rectangle(9, 9, 300, 212); c.stroke(); c.arc(9, 115, 46, -1.6, 1.6); c.stroke(); c.rectangle(214, 50, 90, 130); c.stroke(); c.arc(168, 115, 4, 0, 7); c.fill(); c.restore(); reg('pitch', 1752, 424, 290, 230)
# обложки/экраны поменьше
c.save(); c.translate(1368, 644); c.rectangle(0, 0, 380, 374); c.clip(); c.set_source_rgb(*rgb('#f4ead6')); c.paint(); c.restore(); reg('white', 1378, 654, 20, 20)
im = arr(A); im = grain(im, 2, 6); save(im, 'decal')
import json; json.dump(dict(w=2048, h=1024, reg=REG), open(f'{OUT}/decal.json', 'w'))
