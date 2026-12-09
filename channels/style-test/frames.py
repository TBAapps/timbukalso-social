"""Style-test frames for the three channels. Illustrations come from the image model; everything that makes them OURS
(type, frame devices, colour bars, paper grain, plate numbers, ledgers) is built here in code, so the look can't be
reproduced by prompting alone."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
FONTS = HERE + '../fonts/'
OUT = HERE + 'out/'
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080


def F(name, size, wght=None):
    f = ImageFont.truetype(FONTS + name, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


def load(name, w=W, h=H, focus=(0.5, 0.5)):
    im = Image.open(HERE + 'raw/' + name + '.png').convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * focus[0]); y = int((im.height - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def grain(im, amount=10, seed=7):
    rng = np.random.default_rng(seed)
    a = np.array(im).astype(np.float32)
    n = rng.normal(0, amount, a.shape[:2])[..., None]
    n = np.array(Image.fromarray(np.clip(n[..., 0] + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[..., None] - 128
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def text_c(d, xy, s, font, fill, anchor='mm', spacing=0, stroke=0, stroke_fill=None):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def tracked(d, xy, s, font, fill, track=0.12, anchor='l'):
    """letter-spaced caps"""
    x, y = xy
    widths = [d.textlength(c, font=font) for c in s]
    total = sum(widths) + track * font.size * (len(s) - 1)
    if anchor == 'm': x -= total / 2
    if anchor == 'r': x -= total
    for c, w in zip(s, widths):
        d.text((x, y), c, font=font, fill=fill, anchor='ls')
        x += w + track * font.size
    return total


def misregister(layer, dx=4, dy=2):
    """second-block print offset: shift a coloured layer slightly, like a woodcut printed from two blocks"""
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0)); out.alpha_composite(layer, (dx, dy)); return out


# ----------------------------------------------------------------- STOICISM: carved woodcut + oxblood block
INK = (24, 18, 14); OX = (122, 28, 30); PAPER = (232, 216, 188)


def stoic_thumb():
    base = load('stoic-a', focus=(0.5, 0.5))
    pap = tuple(int(v) for v in np.median(np.array(base)[200:900, 40:360].reshape(-1, 3), 0))
    im = Image.new('RGB', (W, H), pap)
    rng = np.random.default_rng(5)
    fib = rng.normal(0, 1, (H // 4, W // 4)); fib = np.array(Image.fromarray(((fib * 18) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) - 128
    im = Image.fromarray((np.array(im).astype(np.float32) + fib[..., None] * 0.35).clip(0, 255).astype(np.uint8))
    im.paste(base.crop((560, 0, W, H)), (560 + 300, 0)) if False else im.paste(base.crop((520, 0, W - 300, H)), (820, 0))
    im = im.convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((70, 300, 92, 760), fill=OX + (255,))               # the oxblood rule: our signature mark
    f1 = F('Cinzel.ttf', 112, 800); f2 = F('Cinzel.ttf', 54, 600)
    for i, ln in enumerate(['THE SLAVE', 'THEY COULD', 'NOT BREAK']):
        text_c(d, (126, 380 + i * 128), ln, f1, INK if i != 2 else OX, anchor='lm')
    tracked(d, (130, 820), 'EPICTETUS  ·  c. 50–135 AD', F('Cinzel.ttf', 34, 600), INK, 0.18)
    im.alpha_composite(misregister(lay, 0, 0))
    grain(im.convert('RGB'), 7).save(OUT + 'stoic-1-thumbnail.png')


def stoic_quote():
    rng = np.random.default_rng(11)
    a = np.full((H, W, 3), PAPER, np.float32)
    fib = rng.normal(0, 1, (H // 4, W // 4)); fib = np.array(Image.fromarray(((fib * 18) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) - 128
    a += fib[..., None] * 0.35
    bg = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    # carved frame: double rule
    d.rectangle((140, 140, W - 140, H - 140), outline=INK, width=6); d.rectangle((160, 160, W - 160, H - 160), outline=INK, width=2)
    blk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(blk).rectangle((W / 2 - 60, 210, W / 2 + 60, 222), fill=OX + (255,))
    bg.alpha_composite(misregister(blk, 3, 2))
    fq = F('Cormorant.ttf', 82, 600)
    lines = ['“Men are disturbed not by things,', 'but by the views which', 'they take of things.”']
    for i, ln in enumerate(lines):
        text_c(d, (W / 2, 420 + i * 108), ln, fq, INK)
    tracked(d, (W / 2, 820), 'EPICTETUS, ENCHIRIDION 5', F('Cinzel.ttf', 36, 700), OX, 0.2, anchor='m')
    tracked(d, (W / 2, 870), 'TRANS. ELIZABETH CARTER, 1758', F('Cinzel.ttf', 24, 500), INK, 0.2, anchor='m')
    grain(bg.convert('RGB'), 8).save(OUT + 'stoic-2-quote.png')


def stoic_chapter():
    im = load('stoic-b', focus=(0.85, 0.4))
    im = im.resize((round(W * 1.35), round(H * 1.35)), Image.LANCZOS).crop((520, 160, 520 + W, 160 + H))   # push in on the leg + crutch
    im = Image.blend(im, Image.new('RGB', im.size, PAPER), 0.25).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 760, W, 940), fill=OX + (235,))
    text_c(d, (120, 850), 'II', F('Cinzel.ttf', 110, 800), PAPER, anchor='lm')
    d.line((260, 790, 260, 910), fill=PAPER, width=3)
    tracked(d, (300, 875), 'THE LEG', F('Cinzel.ttf', 84, 700), PAPER, 0.16)
    im.alpha_composite(misregister(lay, 0, 0))
    grain(im.convert('RGB'), 7).save(OUT + 'stoic-3-chapter.png')


# ----------------------------------------------------------------- SMALL HISTORIES: naturalist specimen plates
SEPIA = (70, 52, 36); CREAM = (244, 236, 218); TEAL = (46, 112, 112)


def hist_thumb():
    im = load('hist-b').convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, W, 230), fill=CREAM + (245,)); d.line((0, 230, W, 230), fill=SEPIA, width=3)
    tracked(d, (W / 2, 62), 'PLATE  No. 001', F('IMFellEnglish.ttf', 40), SEPIA, 0.25, anchor='m')
    text_c(d, (W / 2, 150), 'Why Turquoise Became Sacred', F('IMFellEnglish-Italic.ttf', 112), SEPIA)
    im.alpha_composite(lay)
    grain(im.convert('RGB'), 5).save(OUT + 'hist-1-thumbnail.png')


def hist_figure():
    im = load('hist-a').convert('RGBA')
    im = im.resize((round(W * 1.6), round(H * 1.6)), Image.LANCZOS).crop((620, 260, 620 + W, 260 + H))   # zoom on the stone
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # specimen label card
    d.rectangle((1240, 760, 1840, 980), fill=CREAM + (250,), outline=SEPIA, width=3)
    d.rectangle((1252, 772, 1828, 968), outline=SEPIA, width=1)
    text_c(d, (1540, 820), 'Fig. 1', F('IMFellEnglish-Italic.ttf', 44), SEPIA)
    text_c(d, (1540, 880), 'Turquoise, in its matrix', F('IMFellEnglish.ttf', 46), SEPIA)
    tracked(d, (1540, 940), 'NATURAL SIZE', F('IMFellEnglish.ttf', 24), TEAL, 0.3, anchor='m')
    im.alpha_composite(lay)
    grain(im.convert('RGB'), 5).save(OUT + 'hist-2-figure.png')


def hist_chapter():
    bg = Image.new('RGB', (W, H), CREAM).convert('RGBA'); d = ImageDraw.Draw(bg)
    inset = load('hist-b', 2752, 1536).crop((330, 200, 1050, 760)).resize((620, 482), Image.LANCZOS)
    m = Image.new('L', inset.size, 0); ImageDraw.Draw(m).ellipse((0, 0, inset.width, inset.height), fill=255)
    bg.paste(inset, (W // 2 - 310, 150), m)
    d.ellipse((W // 2 - 314, 146, W // 2 + 314, 636), outline=SEPIA, width=3)
    tracked(d, (W / 2, 730), 'CHAPTER THE FIRST', F('IMFellEnglish.ttf', 38), TEAL, 0.3, anchor='m')
    text_c(d, (W / 2, 810), 'The Sky Stone of the Desert', F('IMFellEnglish-Italic.ttf', 88), SEPIA)
    d.line((W / 2 - 240, 880, W / 2 + 240, 880), fill=SEPIA, width=2)
    grain(bg.convert('RGB'), 6).save(OUT + 'hist-3-chapter.png')


# ----------------------------------------------------------------- TRADES: 3-ink shop manual + job ticket
KRAFT = (196, 160, 116); CHAR = (40, 38, 36); ORANGE = (240, 108, 30); OFF = (244, 236, 220)


def stamp(d, xy, s, font, fill, rot_img=None):
    pass


def trade_thumb():
    src = load('trade-b', focus=(0.5, 0.5))
    im = src.crop((0, 0, 260, 260)).resize((W, H), Image.BICUBIC)
    v = src.crop((200, 0, W - 80, H)).resize((round((W - 280) * 0.74), round(H * 0.74)), Image.LANCZOS)
    m = Image.new('L', v.size, 0); ImageDraw.Draw(m).rectangle((60, 60, v.width - 60, v.height - 60), fill=255); m = m.filter(ImageFilter.GaussianBlur(30))
    im.paste(v, (W - v.width + 40, H - v.height + 20), m); im = im.convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F('ArchivoBlack.ttf', 104)
    for i, (ln, col) in enumerate([('HOW A 3-TRUCK', CHAR), ('PLUMBER', CHAR), ('MAKES MONEY', ORANGE)]):
        d.text((70, 120 + i * 132), ln, font=f, fill=col, stroke_width=0)
    # the "receipt": our recurring numbers device
    d.rectangle((70, 560, 560, 650), fill=OFF + (255,)); d.rectangle((70, 560, 560, 650), outline=CHAR, width=4)
    d.text((95, 578), 'THE REAL MATH', font=F('CourierPrime.ttf', 52), fill=CHAR)
    lay = lay.rotate(0)
    im.alpha_composite(lay)
    grain(im.convert('RGB'), 9).save(OUT + 'trade-1-thumbnail.png')


def trade_ticket():
    bg = load('trade-a').convert('RGBA')
    bg = Image.blend(bg, Image.new('RGBA', (W, H), KRAFT + (255,)), 0.55)
    tk = Image.new('RGBA', (760, 900), OFF + (255,)); d = ImageDraw.Draw(tk)
    d.rectangle((0, 0, 759, 899), outline=CHAR, width=6); d.rectangle((0, 0, 760, 110), fill=CHAR)
    d.text((380, 58), 'JOB TICKET  #001', font=F('ArchivoBlack.ttf', 52), fill=OFF, anchor='mm')
    fm = F('CourierPrime.ttf', 40)
    rows = [('One water heater swap', ''), ('Price to customer', '$2,400'), ('Heater + parts', '-$1,050'), ('Tech, 5 hrs loaded', '-$275'),
            ('Truck + fuel', '-$90'), ('Overhead share', '-$310')]
    y = 170
    for a, b in rows:
        d.text((40, y), a, font=fm, fill=CHAR); d.text((720, y), b, font=fm, fill=CHAR, anchor='ra'); y += 78
    d.line((40, y + 10, 720, y + 10), fill=CHAR, width=4)
    d.text((40, y + 40), 'WHAT’S LEFT', font=F('ArchivoBlack.ttf', 50), fill=CHAR)
    d.text((720, y + 40), '$675', font=F('ArchivoBlack.ttf', 64), fill=ORANGE, anchor='ra')
    d.text((380, 860), 'EXAMPLE NUMBERS FOR THE STYLE TEST', font=F('CourierPrime.ttf', 22), fill=CHAR, anchor='mm')
    tk = tk.rotate(-3, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', tk.size, (0, 0, 0, 0)); sh.putalpha(tk.split()[3].point(lambda v: int(v * 0.35)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (1060, 110)); bg.alpha_composite(tk, (1040, 90))
    grain(bg.convert('RGB'), 9).save(OUT + 'trade-2-ticket.png')


def trade_chapter():
    bg = Image.new('RGB', (W, H), KRAFT).convert('RGBA'); d = ImageDraw.Draw(bg)
    rng = np.random.default_rng(3)
    for _ in range(900):                                   # ink speckle
        x, y = rng.integers(0, W), rng.integers(0, H); r = rng.uniform(0.5, 2.2)
        d.ellipse((x - r, y - r, x + r, y + r), fill=CHAR + (int(rng.uniform(40, 120)),))
    d.rectangle((0, 380, W, 700), fill=CHAR)
    d.text((140, 540), '02', font=F('ArchivoBlack.ttf', 260), fill=ORANGE, anchor='lm')
    d.text((620, 490), 'PRICING', font=F('ArchivoBlack.ttf', 150), fill=OFF, anchor='lm')
    d.text((628, 610), 'why the cheapest plumber in town goes broke', font=F('CourierPrime.ttf', 46), fill=OFF, anchor='lm')
    # hazard stripe
    for x in range(-200, W + 200, 80):
        d.polygon([(x, 700), (x + 40, 700), (x + 80, 740), (x + 40, 740)], fill=ORANGE)
    d.rectangle((0, 740, W, 748), fill=CHAR)
    grain(bg.convert('RGB'), 10).save(OUT + 'trade-3-chapter.png')


if __name__ == '__main__':
    for fn in (stoic_thumb, stoic_quote, stoic_chapter, hist_thumb, hist_figure, hist_chapter, trade_thumb, trade_ticket, trade_chapter):
        fn(); print(fn.__name__)
    names = ['stoic-1-thumbnail', 'stoic-2-quote', 'stoic-3-chapter', 'hist-1-thumbnail', 'hist-2-figure', 'hist-3-chapter',
             'trade-1-thumbnail', 'trade-2-ticket', 'trade-3-chapter']
    sheet = Image.new('RGB', (3 * 960 + 40, 3 * 540 + 40), (30, 30, 30))
    for i, n in enumerate(names):
        sheet.paste(Image.open(OUT + n + '.png').resize((960, 540), Image.LANCZOS), (10 + (i % 3) * 970, 10 + (i // 3) * 550))
    sheet.save(OUT + 'style-test-sheet.png')
