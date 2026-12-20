src = open('final.py').read(); exec(src[:src.index('names = [build')])
ART = CH + '003-boulder/art/'
def art(n):
    im = Image.open(ART + n + '.png').convert('RGB'); w, h = im.size; m = int(w * 0.012); return im.crop((m, m, w - m, h - m))
def ch(b, side, h, cork):
    c = charles2(h, outline=7 if cork else 5)
    if side == 'r': c = ImageOps.mirror(c); b.alpha_composite(c, (W - c.size[0] + 30, H - c.size[1] + 24))
    else: b.alpha_composite(c, (-30, H - c.size[1] + 24))
def boxfor(im, x, y, w): return (x, y, x + w, y + int(w * im.size[1] / im.size[0]))
import os; os.makedirs('finals', exist_ok=True)
out = []
for cork in (True, False):
    tag = 'cork' if cork else 'paper'
    # video 1
    n = build(1, cork); f = f'finals/Twistories 001 thumbnail - {tag}.jpg'; Image.open(n + '.jpg').save(f, quality=94); out.append(f)
    # video 2 map
    b = ground(cork)
    mp = Image.open('src_map2.jpg').convert('RGB').crop((0, 150, 1200, 750))
    head(b, 'DEAD IN 1957?', 22, cork)
    taped(b, mp, (440, 285, 1860, 995), -1.0, 'Map: OpenStreetMap contributors')
    s = 1420 / 1200; ox, oy = 440 + 207 * s, 285 + 290 * s; ex, ey = 440 + 965 * s, 285 + 255 * s
    d = ImageDraw.Draw(b)
    for q in (-1, 1): d.line([(ex - 34, ey - 34 * q), (ex + 34, ey + 34 * q)], fill=RED + (255,), width=22)
    marker_arrow(b, (ex - 70, ey + 10), (ox + 75, oy), w=19)
    marker_ellipse(b, ox, oy, 66, 56, w=15, seed=2)
    redbox(b, '1957: DROWNED', (ex - 640, ey - 215), 84, -2)
    redbox(b, '1965: ON TV', (ox - 170, oy + 85), 96, -2)
    ch(b, 'l', 560, cork); f = f'finals/Twistories 002 thumbnail - {tag}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
    # video 3 D
    b = ground(cork)
    r, a = art('m_rhouse'), art('m_ahouse')
    head(b, 'CONNECTED?', 8, cork, size=210)
    taped(b, r, boxfor(r, 50, 270, 800), -3, None)
    taped(b, a, boxfor(a, 790, 430, 800), 2.5, None)
    d = ImageDraw.Draw(b); p0, p1 = (470, 300), (1200, 455)
    d.line([p0, ((p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2 + 26), p1], fill=(150, 20, 24, 255), width=9, joint='curve')
    for p in (p0, p1): d.ellipse([p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17], fill=(205, 30, 34, 255), outline=(90, 10, 12, 255), width=3)
    redbox(b, '2 MILES', (720, 285), 78, -8)
    redbox(b, 'JONBENET: DEC 1996', (70, 700), 58, -3)
    redbox(b, 'THE OTHER GIRL: SEPT 1997', (640, 905), 58, 2)
    ch(b, 'r', 500, cork); f = f'finals/Twistories 003 thumbnail - {tag}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
sh = Image.new('RGB', (1300 * 2 + 20, 3 * 740), 'white')
for i, f in enumerate(sorted(out)):
    im = Image.open(f); assert im.size == (1920, 1080); sh.paste(im.resize((1300, 731)), ((i % 2) * 1320, (i // 2) * 740))
sh.save('/tmp/fin.jpg', quality=85); print(sorted(out), [os.path.getsize(f) // 1024 for f in sorted(out)])
