"""Final hybrid thumbnails for videos 1 and 3, two finishes each (paper, cork). Uses helpers from make.py."""
import numpy as np
from scipy import ndimage
src = open('make.py').read(); exec(src[:src.index('# ---- video 1')])
FB = R + 'channels/fonts/ArchivoBlack.ttf'

def charles2(h, outline=0):
    im = Image.open('ch_point.png').convert('RGB'); w0, h0 = im.size
    c = im.crop((int(w0 * 0.10), int(h0 * 0.06), int(w0 * 0.60), int(h0 * 0.95)))
    a = np.asarray(c).astype(np.float32); bg = a[5:60, -80:-5].reshape(-1, 3).mean(0)
    dist = np.sqrt(((a - bg) ** 2).sum(2)); line = dist > 22
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(line, iterations=5))
    solid = ndimage.binary_opening(solid, iterations=2)
    lab, n = ndimage.label(solid); sizes = ndimage.sum(solid, lab, range(1, n + 1)); solid = lab == (1 + int(np.argmax(sizes)))
    m = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    c = c.convert('RGBA'); c.putalpha(m)
    if outline:
        pad = outline * 3; big = Image.new('RGBA', (c.size[0] + 2 * pad, c.size[1] + 2 * pad), (0, 0, 0, 0))
        ring = Image.new('L', big.size, 0); ring.paste(m, (pad, pad)); ring = ring.filter(ImageFilter.MaxFilter(2 * outline + 1)).filter(ImageFilter.GaussianBlur(1.2))
        white = Image.new('RGBA', big.size, (255, 255, 255, 255)); white.putalpha(ring)
        sh = Image.new('RGBA', big.size, (0, 0, 0, 255)); sh.putalpha(ring.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.5)))
        big.alpha_composite(sh, (6, 8)); big.alpha_composite(white); big.alpha_composite(c, (pad, pad)); c = big
    s = h / c.size[1]; return c.resize((int(c.size[0] * s), h), Image.LANCZOS)

def head(base, txt, y, cork, maxw=1800, size=150, x=60):
    while ImageDraw.Draw(base).textlength(txt, font=ImageFont.truetype(FB, size)) > maxw: size -= 4
    f = ImageFont.truetype(FB, size); d = ImageDraw.Draw(base)
    if cork: d.text((x, y), txt, font=f, fill=(255, 255, 255), stroke_width=11, stroke_fill=(28, 24, 22))
    else: d.text((x, y), txt, font=f, fill=INK)

def redbox(base, txt, xy, size=120, ang=-2.5):
    f = ImageFont.truetype(FB, size); tw = int(ImageDraw.Draw(base).textlength(txt, font=f)); th = int(size * 1.18)
    t = Image.new('RGBA', (tw + 70, th + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, tw + 68, th + 36], 16, fill=RED + (255,)); d.text((34, 10), txt, font=f, fill=(255, 255, 255))
    sh = Image.new('RGBA', t.size, (0, 0, 0, 0)); sh.putalpha(t.split()[3].point(lambda v: int(v * 0.4))); sh = sh.filter(ImageFilter.GaussianBlur(8))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC); sh = sh.rotate(ang, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(sh, (int(xy[0]) + 8, int(xy[1]) + 10)); base.alpha_composite(t, (int(xy[0]), int(xy[1])))

def ground(cork):
    if not cork: return paper().convert('RGBA')
    bg = Image.open(CH + '003-boulder/art/ref/title_bg.png').convert('RGB').resize((1920, 1080), Image.LANCZOS)
    return bg.point(lambda v: int(v * 0.78)).convert('RGBA')

def build(n, cork):
    b = ground(cork)
    if n == 1:
        ph = ImageOps.autocontrast(ImageOps.grayscale(Image.open('src_hotel.jpg').crop((140, 120, 1180, 505))), cutoff=1).point(lambda v: int(255 * (v / 255) ** 0.72)).convert('RGB')
        head(b, '1926: MISSING 11 DAYS', 22, cork)
        taped(b, ph, (420, 350, 1860, 883), -1.5, 'The hotel, photographed in 2009')
        marker_ellipse(b, 1330, 580, 170, 140, w=17, seed=4)
        redbox(b, 'FOUND HERE', (330, 222), 150)
        marker_arrow(b, (960, 440), (1155, 540), w=17)
    else:
        mp = Image.open('src_map.jpg').convert('RGB'); crop = mp.crop((0, 44, 1200, 724))
        head(b, '9 MONTHS AFTER JONBENET', 22, cork)
        taped(b, crop, (500, 290, 1840, 1049), -1.2, 'Map: OpenStreetMap contributors')
        s = 1340 / 1200; hx, hy = 500 + 600 * s, 290 + 340 * s; r = 264 * s
        marker_ellipse(b, hx, hy, r, r, w=18, seed=9)
        d = ImageDraw.Draw(b)
        for q in (-1, 1): d.line([(hx - 30, hy - 30 * q), (hx + 30, hy + 30 * q)], fill=RED + (255,), width=20)
        letter(b, 'her house', (hx + 70, hy - 130), 70, INK, 5)
        marker_arrow(b, (hx + 130, hy - 52), (hx + 40, hy - 18), w=10)
        redbox(b, '2 MILES AWAY', (270, 200), 130)
    c = charles2(560, outline=7 if cork else 5); b.alpha_composite(c, (-30, H - c.size[1] + 24))
    name = f'final_{n}_{"cork" if cork else "paper"}'; b.convert('RGB').save(name + '.jpg', quality=93); return name

names = [build(n, c) for n in (1, 3) for c in (False, True)]
cur = {1: CH + '001-eleven-days/thumbnails/thumb-13-cliff-edge-1920x1080.jpg', 3: CH + '003-boulder/thumbnails/thumb-16-connected-sneak-1920x1080.jpg'}
sheet = Image.new('RGB', (800 * 2 + 20, 2 * 700), 'white'); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(F, 26)
for r_, n in enumerate((1, 3)):
    y = r_ * 700
    for k, fin in enumerate(('paper', 'cork')):
        im = Image.open(f'final_{n}_{fin}.jpg'); sheet.paste(im.resize((800, 450)), (k * 820, y)); sheet.paste(im.resize((320, 180)), (k * 820, y + 470))
    sheet.paste(Image.open(cur[n]).convert('RGB').resize((320, 180)), (1300, y + 470)); d.text((1300, y + 655 - 30 + 30 - 20, ) if False else (1300, y + 652), 'current', font=f, fill=(60, 60, 60)); d.text((0, y + 652), 'paper, feed size', font=f, fill=(60, 60, 60)); d.text((820, y + 652), 'cork, feed size', font=f, fill=(60, 60, 60))
sheet.save('final_sheet.jpg', quality=88); print(names)
