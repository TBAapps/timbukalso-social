"""Hybrid thumbnail mock-ups (1920x1080): a real photo taped to sketchbook paper, red marker, hand lettering, Charles small in the corner.
python3 make.py -> v1.jpg v2.jpg v3.jpg and sheet.jpg (each one full size and at 320 px beside the current thumbnail)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R = '/home/claude/timbukalso-social/'
CH = R + 'channels/mystery-smalls/'
F = R + 'channels/fonts/ArchitectsDaughter.ttf'
W, H = 1920, 1080
PAPER = (251, 245, 235); INK = (48, 48, 54); RED = (205, 36, 40)

def paper():
    rng = np.random.default_rng(3)
    a = np.full((H, W, 3), PAPER, np.float32) + rng.normal(0, 2.2, (H, W, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(150, H, 62): d.line([(0, y), (W, y)], fill=(226, 232, 238), width=2)      # faint ruled lines
    return im

def charles(h=560):
    im = Image.open(CH + '003-boulder/art/ch_ear.png').convert('RGB')
    w0, h0 = im.size
    c = ImageOps.mirror(im.crop((int(w0 * 0.19), int(h0 * 0.03), int(w0 * 0.69), int(h0 * 0.99))))
    a = np.asarray(c).astype(np.float32); bg = a[5:40, 5:60].reshape(-1, 3).mean(0)        # paper colour beside him
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    alpha = np.clip((dist - 10) / 26, 0, 1)
    m = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    # fill the inside of the figure so pale skin and the cap are not see-through
    solid = np.asarray(m) > 60
    from scipy import ndimage
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(solid, iterations=6))
    m = Image.fromarray(np.maximum(np.asarray(m), (solid * 255).astype(np.uint8))).filter(ImageFilter.GaussianBlur(1))
    c.putalpha(m)
    s = h / c.size[1]
    return c.resize((int(c.size[0] * s), h), Image.LANCZOS)

def taped(base, photo, box, ang, caption=None):
    x0, y0, x1, y1 = box; pw, ph = x1 - x0, y1 - y0
    b = 20
    card = Image.new('RGBA', (pw + 2 * b, ph + 2 * b + (46 if caption else 0)), (255, 255, 255, 255))
    card.paste(photo.resize((pw, ph), Image.LANCZOS), (b, b))
    d = ImageDraw.Draw(card)
    if caption: d.text((b + 4, ph + b + 6), caption, font=ImageFont.truetype(F, 30), fill=(90, 90, 96))
    for cx in (130, card.size[0] - 130):                                                    # tape
        t = Image.new('RGBA', (210, 62), (236, 222, 170, 205)); card.alpha_composite(t, (cx - 105, 0)) if False else None
    rot = card.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', rot.size, (0, 0, 0, 0)); sh.putalpha(rot.split()[3].point(lambda v: int(v * 0.42)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    px, py = x0 - b - (rot.size[0] - card.size[0]) // 2, y0 - b - (rot.size[1] - card.size[1]) // 2
    base.alpha_composite(sh, (px + 14, py + 18)); base.alpha_composite(rot, (px, py))
    for (tx, ty, ta) in ((px + 150, py - 6, ang + 4), (px + rot.size[0] - 330, py - 10, ang - 5)):
        t = Image.new('RGBA', (220, 64), (238, 224, 168, 215)).rotate(ta, expand=True, resample=Image.BICUBIC)
        base.alpha_composite(t, (tx, ty))

def marker_ellipse(base, cx, cy, rx, ry, w=13, seed=1):
    random.seed(seed); d = ImageDraw.Draw(base)
    for k in range(2):
        pts = []; ph = random.uniform(0, 6.28); n = 90
        for i in range(n + 9):
            t = ph + 2 * math.pi * i / n; wob = 1 + 0.035 * math.sin(3 * t + k) + random.uniform(-0.008, 0.008) + 0.0009 * i
            pts.append((cx + rx * wob * math.cos(t), cy + ry * wob * math.sin(t)))
        d.line(pts, fill=RED + (235,), width=w, joint='curve')

def marker_arrow(base, p0, p1, w=14):
    d = ImageDraw.Draw(base); (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.16, (y0 + y1) / 2 - (x1 - x0) * 0.16
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1) for t in [i / 30 for i in range(31)]]
    d.line(pts, fill=RED + (240,), width=w, joint='curve')
    a = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
    for da in (2.55, -2.55): d.line([(x1, y1), (x1 + 62 * math.cos(a + da), y1 + 62 * math.sin(a + da))], fill=RED + (240,), width=w)

def letter(base, txt, xy, size, col=INK, bold=5, ang=0, hl=None):
    f = ImageFont.truetype(F, size); tw = int(ImageDraw.Draw(base).textlength(txt, font=f)); th = int(size * 1.25)
    t = Image.new('RGBA', (tw + 40, th + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    if hl: d.rounded_rectangle([4, int(th * 0.2), tw + 36, th + 12], 14, fill=hl)
    for dx in range(-bold // 2, bold // 2 + 1):
        for dy in range(-bold // 2, bold // 2 + 1): d.text((20 + dx, 8 + dy), txt, font=f, fill=col)
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC); base.alpha_composite(t, (int(xy[0]), int(xy[1]))); return tw

def finish(base, name, ch_h=560):
    c = charles(ch_h); base.alpha_composite(c, (18, H - ch_h + 6))
    base.convert('RGB').save(f'/home/claude/repack/{name}.jpg', quality=92)

FB = R + 'channels/fonts/ArchivoBlack.ttf'
def head(base, txt, y, maxw=1800, size=150, x=60):
    while ImageDraw.Draw(base).textlength(txt, font=ImageFont.truetype(FB, size)) > maxw: size -= 4
    ImageDraw.Draw(base).text((x, y), txt, font=ImageFont.truetype(FB, size), fill=INK); return size
def redbox(base, txt, xy, size=120, ang=-2.5):
    f = ImageFont.truetype(FB, size); tw = int(ImageDraw.Draw(base).textlength(txt, font=f)); th = int(size * 1.18)
    t = Image.new('RGBA', (tw + 70, th + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, tw + 68, th + 36], 16, fill=RED + (255,)); d.text((34, 10), txt, font=f, fill=(255, 255, 255))
    sh = Image.new('RGBA', t.size, (0, 0, 0, 0)); sh.putalpha(t.split()[3].point(lambda v: int(v * 0.35))); sh = sh.filter(ImageFilter.GaussianBlur(8))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC); sh = sh.rotate(ang, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(sh, (int(xy[0]) + 8, int(xy[1]) + 10)); base.alpha_composite(t, (int(xy[0]), int(xy[1])))

# ---- video 1: the hotel -------------------------------------------------------------------------------------------------
b = paper().convert('RGBA')
ph = ImageOps.autocontrast(ImageOps.grayscale(Image.open('/home/claude/repack/src_hotel.jpg').crop((140, 120, 1180, 505))), cutoff=1).point(lambda v: int(255 * (v / 255) ** 0.72)).convert('RGB')
head(b, '1926: MISSING 11 DAYS', 22)
taped(b, ph, (400, 330, 1860, 870), -1.5, 'The hotel, photographed in 2008')
marker_ellipse(b, 1310, 560, 170, 140, w=16, seed=4)
redbox(b, 'FOUND HERE', (300, 215), 150)
marker_arrow(b, (930, 430), (1135, 520), w=16)
finish(b, 'v1', 500)

# ---- video 2: the lake --------------------------------------------------------------------------------------------------
b = paper().convert('RGBA')
ph = Image.open('/home/claude/repack/src_lake.jpg').crop((34, 120, 1130, 716)).convert('RGB')
head(b, '1957: HE DROWNED HERE', 22)
taped(b, ph, (430, 300, 1850, 1010), 1.5, None)
marker_ellipse(b, 1250, 640, 230, 130, w=16, seed=7)
redbox(b, '1965: HE WAS ON TV', (250, 200), 118)
finish(b, 'v2', 500)

# ---- video 3: the map ---------------------------------------------------------------------------------------------------
b = paper().convert('RGBA')
mp = Image.open('/home/claude/repack/src_map.jpg').convert('RGB')                      # 12.2 m a pixel; the house is at the centre (600, 384)
crop = mp.crop((0, 44, 1200, 724))                                                     # 1200 x 680; house at (600, 340)
head(b, '9 MONTHS AFTER JONBENET', 22)
taped(b, crop, (500, 290, 1840, 1049), -1.2, 'Map: OpenStreetMap contributors')
s = 1340 / 1200; hx, hy = 500 + 600 * s, 290 + 340 * s; r = 264 * s
marker_ellipse(b, hx, hy, r, r, w=18, seed=9)
d = ImageDraw.Draw(b)
for q in (-1, 1): d.line([(hx - 30, hy - 30 * q), (hx + 30, hy + 30 * q)], fill=RED + (255,), width=20)
letter(b, "her house", (hx + 70, hy - 130), 70, INK, 5)
marker_arrow(b, (hx + 130, hy - 52), (hx + 40, hy - 18), w=10)
redbox(b, '2 MILES AWAY', (250, 200), 130)
finish(b, 'v3', 500)

# ---- sheet: new beside current, big and at feed size ---------------------------------------------------------------------
cur = [CH + '001-eleven-days/thumbnails/thumb-13-cliff-edge-1920x1080.jpg', CH + '002-two-lives/thumbnails/thumb-5-snorkel-1920x1080.jpg',
       CH + '003-boulder/thumbnails/thumb-16-connected-sneak-1920x1080.jpg']
sheet = Image.new('RGB', (960 + 30 + 320 + 20 + 320, 3 * 560), 'white'); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(F, 26)
for i in range(3):
    n = Image.open(f'/home/claude/repack/v{i+1}.jpg'); c = Image.open(cur[i]).convert('RGB'); y = i * 560
    sheet.paste(n.resize((960, 540)), (0, y)); sheet.paste(n.resize((320, 180)), (990, y + 40)); sheet.paste(c.resize((320, 180)), (1330, y + 40))
    d.text((990, y + 6), 'new, at feed size', font=f, fill=(60, 60, 60)); d.text((1330, y + 6), 'current', font=f, fill=(60, 60, 60))
sheet.save('/home/claude/repack/sheet.jpg', quality=88)
print('ok')
