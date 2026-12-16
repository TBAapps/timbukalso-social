"""Pritters guessing-game shorts (Nick's formats, Dec 2 2026).

  python3 render.py which --pritter Shrimpington --choices Peartle,Shrimpington,Gillzard --out out.mp4 [--intro cast.mp4]
  python3 render.py tiles --pritter Thuddie --choices Thuddie,Plotter,Belboggan --out out.mp4

"which": silhouette bobbing in the pond, A/B/C choices, 5-second countdown, reveal.
"tiles": the picture on a 3x3 grid of face-down tiles that flip up one at a time, then the reveal.
Video only (1080x1920, 30 fps); add_audio.py mixes music and sound effects on top.
"""
import argparse, math, subprocess, json, random
import os
PRITTERS_DIR = os.environ.get('PRITTERS_DIR', '/home/claude/pritters-v2')
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

from sil import load_clean

W, H, FPS = 1080, 1920, 30
ROOT = PRITTERS_DIR + '/assets/pritters/'
FONT = HERE + '/fonts/Fredoka_700Bold.ttf'
BODY = HERE + '/fonts/Nunito_800ExtraBold.ttf'
BALOO = HERE + '/fonts/Baloo2_800ExtraBold.ttf'  # Nick, Dec 3: the color-in's text (rounder, open letter holes)
# Safe area (Nick, Dec 2): TikTok and YouTube Shorts cover the top ~220 px (search bar), the right ~180 px from
# y ~860 down (like/comment/share buttons) and everything below ~1480 (caption, sound, buttons). Nothing important
# may sit outside SAFE_TOP..SAFE_BOTTOM, and below y 860 nothing may pass SAFE_RIGHT.
SAFE_TOP, SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT = 230, 1470, 60, 900
GOLD, INK, CREAM, GREEN = (255, 196, 77), (47, 74, 56), (255, 244, 200), (60, 197, 106)

def font(size, f=FONT):
    return ImageFont.truetype(f, size)

def ease_out(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def ease_back(t):
    t = max(0, min(1, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def background():
    bg = Image.open(ROOT + 'environment/PondBackground.jpg').convert('RGB')
    # Nick, Dec 3: show the whole scene, not zoomed in. The art is 768x1344, almost exactly 9:16, so scale it just
    # enough to cover the frame. The water then sits around y 1250-1620.
    k = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS)
    left = (bg.width - W) // 2; top = (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H))
    bg = ImageEnhance.Brightness(bg).enhance(0.72)
    return bg.convert('RGBA')

def text_center(d, cx, y, s, size, fill=GOLD, stroke=INK, sw=10, f=FONT):
    fo = font(size, f)
    w = d.textlength(s, font=fo)
    d.text((cx - w / 2, y), s, font=fo, fill=fill, stroke_width=sw, stroke_fill=stroke)

def fit_size(s, max_w, size, f=FONT):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while d.textlength(s, font=font(size, f)) > max_w and size > 30:
        size -= 4
    return size

def title(frame, lines, alpha=1.0, y=SAFE_TOP, max_size=92, f=FONT, sw=9, gap=12):  # Nick, Dec 3: a little smaller
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    size = min(fit_size(l, 940, max_size, f) for l in lines)
    for i, l in enumerate(lines):
        text_center(d, W / 2, y + i * (size + gap), l, size, sw=sw, f=f)
    if alpha < 1:
        layer.putalpha(layer.getchannel('A').point(lambda a: int(a * alpha)))
    frame.alpha_composite(layer)

CH_TOP, CH_H, CH_GAP, CH_X0, CH_X1 = 1290, 104, 22, 110, 870  # right rail of TikTok/Shorts starts ~x 930

def choices(frame, names, t_in, answer=None, reveal=0.0, out=0.0):
    """Three pills; t_in 0..1 slide-in; reveal 0..1 highlights the answer; out 0..1 fades them away for the end card."""
    if out >= 1:
        return
    d = ImageDraw.Draw(frame)
    for i, n in enumerate(names):
        p = ease_back(t_in * 3 - i * 0.6) if t_in < 1 else 1
        if p <= 0:
            continue
        x_off = (1 - p) * -900
        y = CH_TOP + i * (CH_H + CH_GAP)
        right = n == answer
        fill, edge, txt, badge = CREAM, INK, INK, GOLD
        if reveal > 0 and right:
            fill, edge, txt, badge = GREEN, (20, 90, 45), (255, 255, 255), (255, 255, 255)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        x0, x1 = CH_X0 + x_off, CH_X1 + x_off
        grow = 10 * math.sin(math.pi * min(1, reveal * 2)) if right and reveal > 0 else 0
        ld.rounded_rectangle((x0 + 4 - grow, y + 8 - grow, x1 + 4 + grow, y + CH_H + 8 + grow), 52, fill=(0, 0, 0, 90))
        ld.rounded_rectangle((x0 - grow, y - grow, x1 + grow, y + CH_H + grow), 52, fill=fill, outline=edge, width=6)
        cx, cy, r = x0 + 56, y + CH_H / 2, 36
        ld.ellipse((cx - r, cy - r, cx + r, cy + r), fill=badge, outline=edge, width=5)
        letter = 'ABC'[i]
        fo = font(46)
        if reveal > 0 and right:
            letter, fo = '✓', font(48, BODY)
            ld.line((cx - 16, cy + 2, cx - 4, cy + 14, cx + 18, cy - 12), fill=GREEN, width=9, joint='curve')
        else:
            lw = ld.textlength(letter, font=fo); ld.text((cx - lw / 2, cy - 30), letter, font=fo, fill=INK)
        size = fit_size(n, x1 - x0 - 140, 58)
        ld.text((x0 + 118, cy - size * 0.62), n, font=font(size), fill=txt)
        keep = (1 - 0.6 * min(1, reveal * 2)) if reveal > 0 and not right else 1
        keep *= 1 - out
        if keep < 1:
            layer.putalpha(layer.getchannel('A').point(lambda a, k=keep: int(a * k)))
        frame.alpha_composite(layer)

def guess_prompt(frame, t_in, t, out=0.0, top=None):
    """Cream pill: 'Guess its name in the comments!' with a bouncing arrow (Nick, Dec 2: no answer choices, no name)."""
    if out >= 1 or t_in <= 0:
        return
    p = ease_back(min(1, t_in))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    h = 200
    y0 = SAFE_BOTTOM - h + (1 - p) * 260 if top is None else top - (1 - p) * 60
    x0, x1 = (SAFE_LEFT, 830) if top is None else (SAFE_LEFT + 40, W - SAFE_LEFT - 40)
    d.rounded_rectangle((x0 + 5, y0 + 10, x1 + 5, y0 + h + 10), 60, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 60, fill=CREAM, outline=INK, width=7)
    cx = (x0 + x1) / 2
    text_center(d, cx, y0 + 26, 'Know its name? Comment it!', fit_size('Know its name? Comment it!', x1 - x0 - 70, 62), fill=INK, stroke=CREAM, sw=0)
    text_center(d, cx, y0 + 108, 'Or what would YOU name it?', fit_size('Or what would YOU name it?', x1 - x0 - 70, 62), fill=(230, 110, 40), stroke=CREAM, sw=0)
    if top is None:  # arrow points right at the comment button
        bx = x1 + 12 + 10 * abs(math.sin(t * 5)); my = y0 + h / 2 - 20
        d.polygon([(bx, my - 34), (bx, my + 34), (bx + 40, my)], fill=GOLD, outline=INK, width=5)
    keep = p * (1 - out)
    if keep < 1:
        layer.putalpha(layer.getchannel('A').point(lambda a, k=keep: int(a * max(0, min(1, k)))))
    frame.alpha_composite(layer)

def countdown(frame, n, frac):
    """Gold timer bubble on the right of the picture; frac is 0..1 through this second."""
    cx, cy, r = 150, 790, 70
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    pop = 1 + 0.25 * (1 - ease_out(frac * 4))
    rr = r * pop
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=CREAM, outline=INK, width=7)
    d.arc((cx - rr + 12, cy - rr + 12, cx + rr - 12, cy + rr - 12), -90, -90 + 360 * (1 - frac), fill=GOLD, width=14)
    s = str(n); fo = font(int(92 * pop)); w = d.textlength(s, font=fo)
    d.text((cx - w / 2, cy - 64 * pop), s, font=fo, fill=INK)
    frame.alpha_composite(layer)

def fit_art(im, box):
    im = im.crop(im.getbbox())
    k = min(box / im.width, box / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

def silhouette_of(im):
    s = Image.new('RGBA', im.size, (14, 22, 30, 255)); s.putalpha(im.getchannel('A')); return s

def glow(size, color=(255, 255, 255), strength=150):
    g = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((size * 0.2, size * 0.2, size * 0.8, size * 0.8), fill=color + (strength,))
    return g.filter(ImageFilter.GaussianBlur(size * 0.12))

CTA = ['FOLLOW + SUBSCRIBE', 'FOR DAILY PRITTERS!']  # end-of-video call to action (Nick, Dec 2)
YESTERDAY_LABEL = "Yesterday's Pritter was"
YESTERDAY = None  # set from --yesterday: last video's Pritter, revealed at the very end (never at the start)

def end_card(frame, a, box=(560, SAFE_BOTTOM), yesterday=True):
    """Yesterday's answer + logo + 'Play free', centred inside box (top, bottom) so it stays in the safe area."""
    logo = Image.open(ROOT + 'logo-title.png').convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    show_y = YESTERDAY and yesterday
    lw = 480 if show_y else 560
    logo_h = round(lw * logo.height / logo.width)
    need = (200 + 50 if show_y else 0) + logo_h + 12 + 64
    if need > box[1] - box[0]:  # small box (tier list): shrink the logo to fit
        lw = round(lw * max(0.4, (box[1] - box[0] - need + logo_h) / logo_h)); logo_h = round(lw * logo.height / logo.width)
        need = (250 if show_y else 0) + logo_h + 76
    top = box[0] + (box[1] - box[0] - need) // 2
    if show_y:
        x0, x1, h = 110, 880, 200
        d.rounded_rectangle((x0 + 5, top + 10, x1 + 5, top + h + 10), 50, fill=(0, 0, 0, 90))
        d.rounded_rectangle((x0, top, x1, top + h), 50, fill=CREAM, outline=INK, width=7)
        thumb = fit_art(load_clean(YESTERDAY), 170)
        layer.alpha_composite(thumb, (x0 + 30 + (170 - thumb.width) // 2, top + 15 + (170 - thumb.height) // 2))
        d.text((x0 + 230, top + 30), YESTERDAY_LABEL, font=font(46, BODY), fill=INK)
        size = fit_size(YESTERDAY.upper() + '!', x1 - x0 - 260, 80)
        d.text((x0 + 230, top + 88), YESTERDAY.upper() + '!', font=font(size), fill=GOLD, stroke_width=6, stroke_fill=INK)
        top += h + 50
    logo = logo.resize((lw, round(lw * logo.height / logo.width)), Image.LANCZOS)
    layer.alpha_composite(logo, ((W - logo.width) // 2, top))
    text_center(d, W / 2, top + logo.height + 12, 'Play free on the App Store', 46, fill=(255, 255, 255), stroke=INK, sw=6, f=BODY)
    layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    frame.alpha_composite(layer)

# ---------------------------------------------------------------- formats

def render_which(name, names, writer, ask=5):
    """Silhouette in the pond: 0.6s rise, `ask` s countdown, reveal ~3.4s."""
    bg = background()
    art = fit_art(load_clean(name), 480)
    sil = silhouette_of(art)
    halo = glow(900, (190, 235, 255), 120)
    T_RISE, T_ASK = 0.6, ask
    T_REVEAL = T_RISE + T_ASK
    total = T_REVEAL + 8.0  # 2 s more on the reveal and 2 s more on the ending (Nick, Dec 2)
    feet = 1330  # on the water
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        rise = ease_back(t / T_RISE)
        bob = math.sin(t * 2.6) * 22  # floating
        tilt = math.sin(t * 5.2) * 7 + math.sin(t * 1.3) * 3  # wiggling
        rv = (t - T_REVEAL) / 0.35 if t >= T_REVEAL else 0  # 0..1 colour fill
        gone = ease_out((t - T_REVEAL - 3.6) / 0.4) if t > T_REVEAL + 3.6 else 0  # makes room for the end card
        if t >= T_REVEAL and gone < 1:
            frame.alpha_composite(halo, ((W - halo.width) // 2, feet - art.height // 2 - halo.height // 2))
        img = sil
        if rv > 0:
            img = Image.blend(sil, art, min(1, rv))
            pop = 1 + 0.12 * math.sin(math.pi * min(1, (t - T_REVEAL) / 0.5))
            img = img.resize((round(img.width * pop), round(img.height * pop)), Image.LANCZOS)
        sq = 1 + 0.05 * math.sin(t * 7.5)  # squash and stretch
        img = img.resize((max(1, round(img.width / sq)), max(1, round(img.height * sq))), Image.BICUBIC)
        img = img.rotate(tilt, resample=Image.BICUBIC, expand=True)
        x = (W - img.width) // 2
        y = int(feet - img.height + (1 - rise) * 500 + bob)
        if gone > 0:
            img.putalpha(img.getchannel('A').point(lambda v, k=1 - gone: int(v * k)))
        if gone < 1:
            frame.alpha_composite(img, (x, y))
        if t < 0.9:
            sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
            k = t / 0.9
            for j in range(14):
                ang = math.pi * (0.1 + 0.8 * j / 13)
                dist = 120 + 260 * k + (j % 3) * 40
                dx, dy = math.cos(ang) * dist, -math.sin(ang) * dist * 1.3 + 900 * k * k
                r = 18 * (1 - k) + 4
                sd.ellipse((W / 2 + dx - r, feet + dy - r, W / 2 + dx + r, feet + dy + r), fill=(235, 250, 255, int(230 * (1 - k))))
            frame.alpha_composite(sp)
        # ripples on the water around it
        d = ImageDraw.Draw(frame)
        for k in range(2):
            ph = (t * 0.7 + k * 0.5) % 1
            rw, rh = 230 + ph * 220, 36 + ph * 32
            a = int(150 * (1 - ph) * (1 - gone))
            rip = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rip)
            rd.ellipse((W / 2 - rw, feet + 6 - rh, W / 2 + rw, feet + 6 + rh), outline=(255, 255, 255, a), width=6)
            frame.alpha_composite(rip)
        e = ease_out((t - T_REVEAL - 3.6) / 0.5) if t > T_REVEAL + 3.6 else 0
        if e < 1:
            title(frame, ['WHICH PRITTER', 'IS THAT?'], 1 - e)
        if e > 0:
            title(frame, CTA, e)
        if t < T_REVEAL:
            n = T_ASK - int(t - T_RISE) if t >= T_RISE else T_ASK
            frac = (t - T_RISE) % 1 if t >= T_RISE else 0
            countdown(frame, max(1, n), frac)
        guess_prompt(frame, (t - 0.2) / 0.5, t, max(0, (t - T_REVEAL - 3.6) / 0.35), top=470)
        if t > T_REVEAL + 3.6:
            end_card(frame, ease_out((t - T_REVEAL - 3.6) / 0.5))
        if 0 <= t - T_REVEAL < 0.18:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - (t - T_REVEAL) / 0.18))))
            frame.alpha_composite(fl)
        writer(frame)
    return {'reveal': T_RISE + T_ASK, 'ticks': [T_RISE + i for i in range(T_ASK)], 'total': total}

def tile_back(size, seed):
    t = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, size - 1, size - 1), 26, fill=(36, 92, 120), outline=CREAM, width=8)
    d.rounded_rectangle((20, 20, size - 21, size - 21), 18, outline=(90, 170, 200), width=4)
    fo = font(int(size * 0.55)); w = d.textlength('?', font=fo)
    d.text(((size - w) / 2, size * 0.13), '?', font=fo, fill=GOLD, stroke_width=6, stroke_fill=INK)
    return t

def render_tiles(name, names, writer, order=None, per=0.9, grid_preview=None):
    bg = background()
    G, CELL, GAP = 3, 226, 10
    side = G * CELL + (G - 1) * GAP
    x0, y0 = (W - side) // 2, 505
    art = fit_art(load_clean(name), side - 40)
    pic = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    card = Image.new('RGBA', (side, side), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, side - 1, side - 1), 30, fill=CREAM)
    pic.alpha_composite(card); pic.alpha_composite(art, ((side - art.width) // 2, (side - art.height) // 2))
    sil_pic = Image.new('RGBA', (side, side), (0, 0, 0, 0)); sil_pic.alpha_composite(card)
    sil_pic.alpha_composite(silhouette_of(art), ((side - art.width) // 2, (side - art.height) // 2))
    colour_pic = pic
    pic = sil_pic
    tiles = [pic.crop((c * (CELL + GAP), r * (CELL + GAP), c * (CELL + GAP) + CELL, r * (CELL + GAP) + CELL)) for r in range(G) for c in range(G)]
    mask = Image.new('L', (CELL, CELL), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CELL - 1, CELL - 1), 26, fill=255)
    for i, tl in enumerate(tiles):
        a = Image.new('RGBA', (CELL, CELL), CREAM + (255,)); a.alpha_composite(tl)
        a.putalpha(mask); tiles[i] = a
    back = tile_back(CELL, 0)
    if grid_preview:
        prev = Image.new('RGBA', (side, side), (40, 40, 40, 255)); pd = ImageDraw.Draw(prev)
        for i, tl in enumerate(tiles):
            r, c = divmod(i, 3); prev.alpha_composite(tl, (c * (CELL + GAP), r * (CELL + GAP)))
            pd.text((c * (CELL + GAP) + 10, r * (CELL + GAP) + 4), str(i), font=font(60), fill=(220, 30, 30), stroke_width=4, stroke_fill='white')
        prev.convert('RGB').save(grid_preview); return None
    gap_tiles = []
    if order is not None:
        order = list(order)
        gap_tiles = [i for i in range(9) if i not in order]
    if order is None:
        alpha = art.getchannel('A')
        full = Image.new('L', (side, side), 0); full.paste(alpha, ((side - art.width) // 2, (side - art.height) // 2))
        edges = pic.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
        box = lambda i: ((i % 3) * (CELL + GAP), (i // 3) * (CELL + GAP), (i % 3) * (CELL + GAP) + CELL, (i // 3) * (CELL + GAP) + CELL)
        fill = [sum(1 for v in full.crop(box(i)).tobytes() if v > 128) / CELL ** 2 for i in range(9)]
        detail = [sum(1 for v in edges.crop(box(i)).tobytes() if v) for i in range(9)]
        gap_tiles = [i for i in range(9) if fill[i] < 0.12]
        order = sorted([i for i in range(9) if i not in gap_tiles], key=lambda i: detail[i])
    T0 = 0.8
    flips = {tile: T0 + k * 0.12 for k, tile in enumerate(gap_tiles)}
    T1 = T0 + (per if gap_tiles else 0)
    flips.update({tile: T1 + k * per for k, tile in enumerate(order)})  # the most telling tile (face) last
    T_FULL = T1 + (len(order) - 1) * per + 0.34  # whole silhouette showing
    T_REVEAL = T_FULL + 1.0  # then the colour pops
    total = T_REVEAL + 8.0  # 2 s more on the reveal and 2 s more on the ending (Nick, Dec 2)
    FLIP = 0.34
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        gone = ease_out((t - T_REVEAL - 3.8) / 0.4) if t > T_REVEAL + 3.8 else 0  # makes room for the end card
        grid = Image.new('RGBA', (W, H), (0, 0, 0, 0)) if gone > 0 else frame
        pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle((x0 - 14, y0 - 14, x0 + side + 14, y0 + side + 14), 36, fill=(10, 30, 40, 150))
        grid.alpha_composite(pan)
        for i in range(9):
            r, c = divmod(i, 3)
            tx, ty = x0 + c * (CELL + GAP), y0 + r * (CELL + GAP)
            ft = flips[i]
            p = (t - ft) / FLIP
            if p <= 0:
                img = back; sx = 1
            elif p >= 1:
                img = tiles[i]; sx = 1
            else:
                img = back if p < 0.5 else tiles[i]
                sx = abs(math.cos(p * math.pi))
            if sx < 0.02:
                continue
            if sx < 1:
                img = img.resize((max(1, round(CELL * sx)), CELL))
            grid.alpha_composite(img, (tx + (CELL - img.width) // 2, ty))
        if t >= T_REVEAL:
            # colour pops over the whole grid with a bounce
            k = (t - T_REVEAL)
            pop = 1 + 0.08 * math.sin(math.pi * min(1, k / 0.45))
            cp = colour_pic.resize((round(side * pop), round(side * pop)), Image.LANCZOS)
            m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, side - 1, side - 1), 30, fill=255)
            m = m.resize(cp.size); cp.putalpha(m)
            grid.alpha_composite(glow(side + 300, (255, 240, 190), 130), (x0 - 150 - (cp.width - side) // 2, y0 - 150 - (cp.height - side) // 2))
            grid.alpha_composite(cp, (x0 - (cp.width - side) // 2, y0 - (cp.height - side) // 2))
        if grid is not frame and gone < 1:
            grid.putalpha(grid.getchannel('A').point(lambda v, k=1 - gone: int(v * k)))
            frame.alpha_composite(grid)
        if t >= T_REVEAL:
            k = t - T_REVEAL
            if k < 0.18:
                frame.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(210 * (1 - k / 0.18)))))
        e = ease_out((t - T_REVEAL - 3.8) / 0.5) if t > T_REVEAL + 3.8 else 0
        if e < 1:
            title(frame, ['CAN YOU NAME', 'THIS PRITTER?'], 1 - e)
        if e > 0:
            title(frame, CTA, e)
        guess_prompt(frame, (t - 0.2) / 0.5, t, max(0, (t - T_REVEAL - 3.8) / 0.35))
        if t > T_REVEAL + 3.8:
            end_card(frame, ease_out((t - T_REVEAL - 3.8) / 0.5))
        writer(frame)
    return {'reveal': T_REVEAL, 'flips': sorted(flips.values()), 'total': total}

TIER_COLORS = {'S': (255, 95, 95), 'A': (255, 160, 70), 'B': (255, 214, 80), 'C': (140, 215, 110), 'D': (110, 190, 235)}

HARRY = {}
def harry(pose, h=400):
    key = (pose, h)
    if key not in HARRY:
        im = Image.open(ROOT + f'elder/harry-{pose}.png').convert('RGBA')
        im = im.crop(im.getbbox())
        HARRY[key] = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    return HARRY[key]

def wrap(d, text, fo, max_w):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        test = (cur + ' ' + w_).strip()
        if d.textlength(test, font=fo) <= max_w:
            cur = test
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

def speech(frame, text, t_in, x0=290, y1=SAFE_BOTTOM, x1=SAFE_RIGHT):
    """Elder Harry's speech bubble, in the game's style (cream, gold border, 'Elder Harry' name)."""
    if t_in <= 0:
        return
    p = ease_back(min(1, t_in))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fo = font(44, BODY)
    lines = wrap(d, text, fo, x1 - x0 - 56)
    h = 76 + 54 * len(lines)
    y0 = y1 - h
    d.rounded_rectangle((x0 + 5, y0 + 9, x1 + 5, y0 + h + 9), 34, fill=(0, 0, 0, 80))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 34, fill=CREAM, outline=GOLD, width=7)
    d.polygon([(x0 + 4, y0 + h - 70), (x0 - 40, y0 + h - 18), (x0 + 4, y0 + h - 30)], fill=CREAM)
    d.line([(x0 + 2, y0 + h - 72), (x0 - 40, y0 + h - 18), (x0 + 2, y0 + h - 28)], fill=GOLD, width=7)
    d.text((x0 + 28, y0 + 12), 'Elder Harry', font=font(38), fill=(184, 122, 0))
    for i, l in enumerate(lines):
        d.text((x0 + 28, y0 + 64 + i * 54), l, font=fo, fill=INK)
    if p < 1:
        lay = lay.resize((W, H))  # keep size; fade + slight rise instead of scaling text
        lay.putalpha(lay.getchannel('A').point(lambda v, k=min(1, t_in * 2): int(v * k)))
    frame.alpha_composite(lay, (0, round((1 - min(1, p)) * 30)))

TIER_LINES = {
    'S': ["{n}? S tier, no question!", "Oh, {n}! Straight to S!", "{n} goes right to the top. S!"],
    'A': ["{n}... that's an A for sure.", "A tier for {n}. So close!", "I'll give {n} an A."],
    'B': ["{n}? Hmm... a solid B.", "B tier for {n}.", "{n}, you're a B. Sorry, friend!"],
    'C': ["Sorry, {n}... C tier.", "{n} goes in C. Don't tell it I said that!", "C for {n}. I said what I said!"],
    'D': ["{n}... D. Oh dear.", "D tier for {n}. Sorry!"],
}
THINK_LINES = ["Hmm, now {n}...", "Ooh, look at {n}!", "Next up, {n}...", "And here's {n}...", "Let me think about {n}..."]
TIER_POSE = {'S': 'cheer', 'A': 'laugh', 'B': 'point', 'C': 'whisper', 'D': 'whisper'}

def reveal_order(items, rnd):
    """Jump around the board (Nick, Dec 2): never open with an S, never the same tier twice in a row, save an S for
    last. The opening tier and the whole order change every week (seeded by the topic), so no two weeks match."""
    starts = [r for r in ('B', 'A', 'C', 'D') if any(x == r for x, _ in items)]
    first = rnd.choice(starts) if starts else None
    for _ in range(4000):
        order = items[:]
        rnd.shuffle(order)
        if first and order[0][0] != first:
            continue
        if any(r == 'S' for r, _ in items) and order[-1][0] != 'S':
            continue
        if any(order[i][0] == order[i + 1][0] for i in range(len(order) - 1)):
            continue
        return order
    return items

def render_tier(topic, ranks, writer, show_names=True, lines=None):
    """Weekly tier list (Nick, Dec 2): Elder Harry narrates. Each Pritter pops up and wiggles for about 2 seconds while
    Harry thinks it over, then he calls the tier and it drops into its row. Ends on Harry asking 'Do you agree?'."""
    rnd = random.Random(topic)
    bg = background()
    rows = list(ranks.keys())
    items = reveal_order([(r, n) for r in rows for n in ranks[r]], rnd)
    bx0, bx1, by0 = SAFE_LEFT - 10, SAFE_RIGHT, 485
    RH, GAPR, LAB = (132, 8, 120) if len(rows) <= 5 else (110, 6, 110)
    SLOT = RH - 18
    def art_path(n):  # "Auroral Platypal" / "Underworld Skimeow" use that form's art (Nick, Dec 6)
        if n.startswith('Auroral '): return 'auroral/A_' + n[8:]
        if n.startswith('Underworld '): return 'underworld/UW_' + n[11:]
        if n.startswith('Christmas '): return 'Holidays/Christmas/game/' + n[10:].lower() + '-christmas'  # Nick, Dec 12
        return n
    art = {n: fit_art(load_clean(art_path(n)), 380) for _, n in items}
    small = {n: fit_art(load_clean(art_path(n)), SLOT - 16) for _, n in items}
    label = lambda n: (n[10:] if n.startswith('Christmas ') else n) if show_names else 'this one'  # plain names (Nick, Dec 12)
    pools = {}
    def pick(key, opts):  # no repeated line until every option has been used
        if not pools.get(key):
            pools[key] = opts[:]; rnd.shuffle(pools[key])
        return pools[key].pop()
    say_think = {n: pick('think', THINK_LINES).format(n=label(n)) for _, n in items}
    say_call = {n: pick(r, TIER_LINES.get(r, TIER_LINES['B'])).format(n=label(n)) for r, n in items}
    if lines:
        say_call.update(lines)
    T_INTRO = 2.2
    PER, WIG, FLY = 3.3, 2.1, 0.4
    T_DONE = T_INTRO + len(items) * PER
    T_ASK = T_DONE + 0.2
    T_END = T_ASK + 3.2
    total = T_END + 3.0
    slot_pos = {}
    filled = {r: 0 for r in rows}
    for r, n in items:  # slots fill left to right in the order Harry places them
        k = filled[r]; filled[r] += 1
        slot_pos[n] = (bx0 + LAB + 14 + k * (SLOT + 8), by0 + rows.index(r) * (RH + GAPR) + (RH - SLOT) // 2)
    cy_big = 800
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        e = ease_out((t - T_END) / 0.5) if t > T_END else 0
        if e < 1:
            title(frame, ['RANKING PRITTERS', topic.upper()], 1 - e)
        if e > 0:
            title(frame, CTA, e)
        board = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(board)
        for ri, r in enumerate(rows):
            y = by0 + ri * (RH + GAPR)
            bd.rounded_rectangle((bx0, y, bx1, y + RH), 24, fill=(14, 34, 44, 205), outline=CREAM, width=4)
            bd.rounded_rectangle((bx0, y, bx0 + LAB, y + RH), 24, fill=TIER_COLORS.get(r, GOLD), outline=CREAM, width=4)
            fo = font(round(RH * 0.6)); w = bd.textlength(r, font=fo)
            bd.text((bx0 + (LAB - w) / 2, y + RH / 2 - RH * 0.42), r, font=fo, fill=(255, 255, 255), stroke_width=7, stroke_fill=INK)
        for k, (r, n) in enumerate(items):
            if t >= T_INTRO + k * PER + WIG + FLY:
                sx, sy = slot_pos[n]
                bd.rounded_rectangle((sx, sy, sx + SLOT, sy + SLOT), 20, fill=CREAM + (255,))
        frame.alpha_composite(board)
        # Harry: which line and pose right now
        pose, line, line_t = 'wave', f"Let's rank Pritters {topic}!", t / 0.4
        cur = None
        for k, (r, n) in enumerate(items):
            st = T_INTRO + k * PER
            if t < st:
                continue
            p = t - st
            sx, sy = slot_pos[n]
            if p < PER:
                cur = (k, r, n, p)
            if p < WIG:  # big in the middle, wiggling while Harry thinks
                pop = ease_back(p / 0.35)
                wig = math.sin(p * 9) * 7 + math.sin(p * 2.3) * 3
                sq = 1 + 0.05 * math.sin(p * 11)
                a = art[n]
                sc = max(0.05, pop)
                img = a.resize((max(1, round(a.width * sc / sq)), max(1, round(a.height * sc * sq))), Image.BICUBIC)
                img = img.rotate(wig, resample=Image.BICUBIC, expand=True)
                frame.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(120 * min(1, p / 0.2)))))
                frame.alpha_composite(glow(640, (255, 245, 200), 140), ((W - 640) // 2, cy_big - 320))
                bob = math.sin(p * 4) * 16
                frame.alpha_composite(img, ((W - img.width) // 2, round(cy_big - img.height / 2 + bob)))
            else:  # fly into its slot
                q = ease_out((p - WIG) / FLY)
                a = small[n]
                start_sc = max(art[n].width, art[n].height) / max(a.width, a.height)
                sc = start_sc + (1 - start_sc) * q
                if q >= 1:
                    sc = 1 + 0.15 * math.sin(math.pi * min(1, (p - WIG - FLY) / 0.25)) if p < WIG + FLY + 0.25 else 1
                img = a.resize((max(1, round(a.width * sc)), max(1, round(a.height * sc))), Image.LANCZOS)
                cx = W / 2 + (sx + SLOT / 2 - W / 2) * q
                cy = cy_big + (sy + SLOT / 2 - cy_big) * q
                frame.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))
        if cur:
            k, r, n, p = cur
            if p < 1.15:
                pose, line, line_t = 'neutral', say_think[n], p / 0.3
            else:
                pose, line, line_t = TIER_POSE.get(r, 'point'), say_call[n], (p - 1.15) / 0.3
        if t >= T_ASK:
            pose, line, line_t = 'cheer', 'What did I get wrong? Tell me in the comments!', (t - T_ASK) / 0.3
        # Harry (bottom left) with a little hop when his pose changes
        hop = 0
        if cur and 1.15 <= cur[3] < 1.45:
            hop = -26 * math.sin(math.pi * (cur[3] - 1.15) / 0.3)
        out = ease_out((t - T_END) / 0.4) if t > T_END else 0
        if out < 1:
            hi = harry(pose, 330)
            breathe = math.sin(t * 2.2) * 4
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            layer.alpha_composite(hi, (30 - round(out * 400), round(SAFE_BOTTOM + 10 - hi.height + hop + breathe)))
            speech(layer, line, line_t)
            if out > 0:
                layer.putalpha(layer.getchannel('A').point(lambda v, k=1 - out: int(v * k)))
            frame.alpha_composite(layer)
        if t > T_END:
            board_bottom = by0 + len(rows) * (RH + GAPR)
            end_card(frame, ease_out((t - T_END - 0.2) / 0.5), box=(board_bottom + 20, SAFE_BOTTOM), yesterday=False)
        writer(frame)
    return {'pops': [T_INTRO + k * PER for k in range(len(items))], 'drops': [T_INTRO + k * PER + WIG + FLY for k in range(len(items))],
            'calls': [T_INTRO + k * PER + 1.15 for k in range(len(items))], 'done': T_ASK, 'total': total}


# ---------------------------------------------------------------- Dec 3 formats (Nick approved the plan)

def pill(frame, text, cy, size=56, fill=CREAM, ink=INK, alpha=1.0, max_w=760):
    """A rounded label centred at cy (Pritter names, form names, event tags)."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    size = fit_size(text, max_w, size)
    w = d.textlength(text, font=font(size)); h = size + 34
    x0, x1 = W / 2 - w / 2 - 36, W / 2 + w / 2 + 36
    d.rounded_rectangle((x0 + 4, cy - h / 2 + 8, x1 + 4, cy + h / 2 + 8), h / 2, fill=(0, 0, 0, 80))
    d.rounded_rectangle((x0, cy - h / 2, x1, cy + h / 2), h / 2, fill=fill, outline=INK, width=6)
    d.text((W / 2 - w / 2, cy - size * 0.62), text, font=font(size), fill=ink)
    if alpha < 1:
        lay.putalpha(lay.getchannel('A').point(lambda v, k=alpha: int(v * max(0, k))))
    frame.alpha_composite(lay)

def bottom_prompt(frame, line1, line2, t_in, t, out=0.0):
    """Cream prompt box at the foot of the safe area, arrow pointing at the comment button."""
    if out >= 1 or t_in <= 0:
        return
    p = ease_back(min(1, t_in))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    h = 200 if line2 else 120
    y0 = SAFE_BOTTOM - h + (1 - p) * 260
    x0, x1 = SAFE_LEFT, 830
    d.rounded_rectangle((x0 + 5, y0 + 10, x1 + 5, y0 + h + 10), 60, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 60, fill=CREAM, outline=INK, width=7)
    cx = (x0 + x1) / 2
    text_center(d, cx, y0 + 26, line1, fit_size(line1, x1 - x0 - 70, 62), fill=INK, stroke=CREAM, sw=0)
    if line2:
        text_center(d, cx, y0 + 108, line2, fit_size(line2, x1 - x0 - 70, 62), fill=(230, 110, 40), stroke=CREAM, sw=0)
    bx = x1 + 12 + 10 * abs(math.sin(t * 5)); my = y0 + h / 2 - 20
    d.polygon([(bx, my - 34), (bx, my + 34), (bx + 40, my)], fill=GOLD, outline=INK, width=5)
    keep = p * (1 - out)
    if keep < 1:
        layer.putalpha(layer.getchannel('A').point(lambda a, k=keep: int(a * max(0, min(1, k)))))
    frame.alpha_composite(layer)

def wiggle(img, t, amp=6, speed=5.2, sq_amt=0.04):
    sq = 1 + sq_amt * math.sin(t * speed * 1.4)
    img = img.resize((max(1, round(img.width / sq)), max(1, round(img.height * sq))), Image.BICUBIC)
    return img.rotate(math.sin(t * speed) * amp + math.sin(t * 1.3) * 2, resample=Image.BICUBIC, expand=True)

def render_versus(name, writer):
    """'Underworld or Auroral?': the base form, then its two secret forms side by side; comments pick one."""
    bg = background()
    base = fit_art(load_clean(name), 470)
    uw = fit_art(load_clean(f'underworld/UW_{name}'), 330)
    au = fit_art(load_clean(f'auroral/A_{name}'), 330)
    halo = glow(700, (255, 245, 210), 120)
    T_SPLIT, T_ASK, T_END = 2.6, 4.2, 11.0
    total = T_END + 3.6
    cw, ch, cy0 = 400, 520, 520  # card size and top
    cards = {'uw': (SAFE_LEFT + 10, (30, 18, 52), (196, 150, 255), 'UNDERWORLD', uw),
             'au': (SAFE_RIGHT - 10 - cw, (232, 246, 255), (70, 150, 200), 'AURORAL', au)}
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        e = ease_out((t - T_END) / 0.5) if t > T_END else 0
        if e < 1:
            title(frame, ['UNDERWORLD', 'OR AURORAL?'], 1 - e)
        if e > 0:
            title(frame, CTA, e)
        gone = ease_out((t - T_END) / 0.4) if t > T_END else 0
        if t < T_SPLIT + 0.4:
            k = ease_back(t / 0.5)
            out = ease_out((t - T_SPLIT) / 0.4) if t > T_SPLIT else 0
            if k > 0.05 and out < 1:
                frame.alpha_composite(halo, ((W - halo.width) // 2, 800 - halo.height // 2))
                img = wiggle(base, t)
                img = img.resize((max(1, round(img.width * k * (1 - 0.5 * out))), max(1, round(img.height * k * (1 - 0.5 * out)))), Image.BICUBIC)
                if out > 0:
                    img.putalpha(img.getchannel('A').point(lambda v, q=1 - out: int(v * q)))
                frame.alpha_composite(img, ((W - img.width) // 2, round(800 - img.height / 2)))
                pill(frame, name.upper(), 1120, alpha=(1 - out) * min(1, t / 0.4))
                if t > 0.9:
                    text_center(ImageDraw.Draw(frame), W / 2, 1190, 'has two secret forms...', 50, fill=(255, 255, 255), stroke=INK, sw=6, f=BODY)
        else:
            for i, key in enumerate(('uw', 'au')):
                x, fill, edge, label, art = cards[key]
                p = ease_back((t - T_SPLIT - 0.2 - i * 0.25) / 0.45)
                if p <= 0 or gone >= 1:
                    continue
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                yy = cy0 + (1 - p) * 700
                d.rounded_rectangle((x + 6, yy + 12, x + cw + 6, yy + ch + 12), 40, fill=(0, 0, 0, 100))
                d.rounded_rectangle((x, yy, x + cw, yy + ch), 40, fill=fill + (245,), outline=edge, width=8)
                lay.alpha_composite(glow(420, edge, 90), (round(x + cw / 2 - 210), round(yy + 60)))
                img = wiggle(art, t + i * 1.7, amp=5)
                lay.alpha_composite(img, (round(x + cw / 2 - img.width / 2), round(yy + 40 + 165 - img.height / 2)))
                fo = font(fit_size(label, cw - 40, 58)); lw = d.textlength(label, font=fo)
                d.text((x + cw / 2 - lw / 2, yy + ch - 100), label, font=fo, fill=edge if key == 'uw' else (30, 90, 130), stroke_width=4, stroke_fill=INK if key == 'uw' else CREAM)
                if gone > 0:
                    lay.putalpha(lay.getchannel('A').point(lambda v, q=1 - gone: int(v * q)))
                frame.alpha_composite(lay)
            if gone < 1:
                vs = Image.new('RGBA', (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vs)
                pv = ease_back((t - T_SPLIT - 0.8) / 0.4)
                if pv > 0:
                    r = 62 * pv; cx, cy = (SAFE_LEFT + SAFE_RIGHT) / 2, cy0 + ch / 2 - 40
                    vd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD, outline=INK, width=6)
                    fo = font(max(10, int(58 * pv))); vw = vd.textlength('VS', font=fo)
                    vd.text((cx - vw / 2, cy - 40 * pv), 'VS', font=fo, fill=INK)
                    if gone > 0:
                        vs.putalpha(vs.getchannel('A').point(lambda v, q=1 - gone: int(v * q)))
                    frame.alpha_composite(vs)
                pill(frame, name.upper(), cy0 + ch + 70, size=48, alpha=min(1, (t - T_SPLIT) / 0.4) * (1 - gone))
        bottom_prompt(frame, 'Which would you rather catch?', 'Comment UNDERWORLD or AURORAL!', (t - T_ASK) / 0.5, t, max(0, (t - T_END) / 0.35))
        if t > T_END:
            end_card(frame, ease_out((t - T_END - 0.2) / 0.5), yesterday=False)
        writer(frame)
    return {'pops': [0.05, T_SPLIT + 0.2, T_SPLIT + 0.45], 'reveal': T_SPLIT + 0.8, 'total': total}

def render_lore(name, writer, art_path=None, display=None, lines=None, heading=('DID YOU', 'KNOW?'), tag=None, ask=None):
    """Elder Harry's lore: a Pritter wiggles in the middle while Harry tells one true thing about it."""
    bg = background()
    art = fit_art(load_clean(art_path or name), 440)
    halo = glow(680, (255, 245, 210), 120)
    display = display or name
    lines = lines or []
    starts, t_cur = [], 1.0
    for ln in lines:  # reading time: about 15 characters a second, at least 3.2 s per line
        starts.append(t_cur); t_cur += max(3.2, len(ln) / 15 + 1.2)
    T_END = t_cur + 0.4
    total = T_END + 3.6
    cy = 720
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        e = ease_out((t - T_END) / 0.5) if t > T_END else 0
        if e < 1:
            title(frame, list(heading), 1 - e)
        if e > 0:
            title(frame, CTA, e)
        gone = ease_out((t - T_END) / 0.4) if t > T_END else 0
        if gone < 1:
            k = ease_back(t / 0.5)
            if k > 0.05:
                frame.alpha_composite(halo, ((W - halo.width) // 2, cy - halo.height // 2))
                img = wiggle(art, t)
                img = img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.BICUBIC)
                if gone > 0:
                    img.putalpha(img.getchannel('A').point(lambda v, q=1 - gone: int(v * q)))
                frame.alpha_composite(img, ((W - img.width) // 2, round(cy - img.height / 2 + math.sin(t * 2.6) * 12)))
            pill(frame, display.upper(), 975, size=54, alpha=min(1, t / 0.4) * (1 - gone))
            if tag:
                pill(frame, tag, 1060, size=36, fill=(255, 214, 120), alpha=min(1, max(0, (t - 0.3) / 0.4)) * (1 - gone))
        # Harry + bubble
        cur = None
        for i, st in enumerate(starts):
            if t >= st:
                cur = i
        out = ease_out((t - T_END) / 0.4) if t > T_END else 0
        if cur is not None and out < 1:
            pose = 'point' if cur == 0 else ('cheer' if cur == len(lines) - 1 and len(lines) > 1 else 'laugh')
            hi = harry(pose, 300)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            layer.alpha_composite(hi, (30 - round(out * 400), round(SAFE_BOTTOM + 10 - hi.height + math.sin(t * 2.2) * 4)))
            speech(layer, lines[cur], (t - starts[cur]) / 0.3, x0=270)
            if out > 0:
                layer.putalpha(layer.getchannel('A').point(lambda v, q=1 - out: int(v * q)))
            frame.alpha_composite(layer)
        if t > T_END:
            end_card(frame, ease_out((t - T_END - 0.2) / 0.5), yesterday=False)
        writer(frame)
    return {'pops': [0.05] + starts, 'total': total}

def brush_sprite(tip_color):
    """A small paintbrush, tip at the bottom-right corner of the image (handle up-left)."""
    L = 260
    im = Image.new('RGBA', (L + 40, L + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # draw pointing straight down, then rotate
    b = Image.new('RGBA', (60, L), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rounded_rectangle((18, 0, 42, L - 90), 12, fill=(196, 120, 60), outline=INK, width=4)
    bd.rectangle((14, L - 96, 46, L - 60), fill=(205, 210, 220), outline=INK, width=4)
    bd.polygon([(14, L - 62), (46, L - 62), (38, L - 18), (30, L - 2), (22, L - 18)], fill=tip_color, outline=INK)
    b = b.rotate(45, resample=Image.BICUBIC, expand=True)  # handle up-left, tip down-right
    return b

def render_color(name, writer, art_path=None, display=None, seconds=25.0, heading=None, lore=None, lore_at=12.0):
    """Color-in, the cozy satisfying one (Nick, Dec 3). A plain white page with a black-and-white Pritter and a small
    "relax and color" header; a brush colors it in one area at a time, inside the lines (about 30 s). When it's done,
    the pond scene pops in behind it, the name pops, then "Who should we color next? Comment a Pritter!", then the
    usual follow + logo ending. No game sound effects; room for Nick's voiceover (compose.py --voice)."""
    import numpy as np
    from scipy import ndimage
    pond = background()
    white = Image.new('RGBA', (W, H), (255, 253, 248, 255))
    side = 760
    art = fit_art(load_clean(art_path or name), side - 30)
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(art, ((side - art.width) // 2, (side - art.height) // 2))
    A = np.array(canvas).astype(np.int32)
    alpha = A[..., 3] > 128
    lum = (A[..., 0] * 299 + A[..., 1] * 587 + A[..., 2] * 114) // 1000
    lines = alpha & (lum < 85)
    solid_dark = ndimage.binary_opening(lines, iterations=3).sum() / max(alpha.sum(), 1)
    if solid_dark > 0.35 and not os.environ.get('COLOR_DARK_OK'):  # Nick, Dec 6: Sloopire came out a black blob
        raise SystemExit(f'{display or name} is {solid_dark:.0%} solid dark: the line art turns it into a black blob. '
                         'Pick a brighter Pritter (under 35%; good past ones are 12-30%).')
    edge = alpha & ~ndimage.binary_erosion(alpha, iterations=2)
    lines = ndimage.binary_dilation(lines | edge, iterations=1)
    fillable = alpha & ~lines
    lab, n = ndimage.label(fillable)
    sizes = ndimage.sum(np.ones_like(lab), lab, index=range(1, n + 1))
    big = [i + 1 for i, sz in enumerate(sizes) if sz >= 200]
    coms = ndimage.center_of_mass(np.ones_like(lab), lab, big)
    order = sorted(range(len(big)), key=lambda k: (0 if sizes[big[k] - 1] > 8000 else 1, coms[k][0]))
    regions = [big[k] for k in order]
    weights = [math.sqrt(sizes[r - 1]) for r in regions]
    tot = sum(weights) or 1
    T_HOOK = 1.3  # Nick, Dec 3: a big wiggling RELAX AND COLOR first, to stop the scroll
    T0, R = T_HOOK + 0.6, 30
    plan, t_cur = [], T0
    ang = math.radians(-32)  # diagonal hatching, like real coloring strokes
    ca, sa = math.cos(ang), math.sin(ang)
    for r, wgt in zip(regions, weights):
        reg = lab == r
        near = ndimage.binary_dilation(reg, iterations=6)  # the brush only travels over the area it's coloring
        ys, xs = np.nonzero(reg)
        us = xs * ca + ys * sa; vs = -xs * sa + ys * ca
        u0, u1, v0, v1 = us.min() - R, us.max() + R, vs.min(), vs.max()
        pts, flip, v = [], False, v0
        while v <= v1 + R * 0.5:
            row, u = [], u0
            while u <= u1:
                x = u * ca - v * sa; y = u * sa + v * ca
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < side and 0 <= yi < side and near[yi, xi]:
                    row.append((x, y))
                u += 7
            if row:
                pts += row[::-1] if flip else row
                flip = not flip
            v += R * 1.15
        if not pts:
            continue
        col = tuple(int(c) for c in np.median(A[reg][:, :3], axis=0))
        dur = seconds * wgt / tot
        plan.append((t_cur, t_cur + dur, r, pts, col)); t_cur += dur
    T_DONE = t_cur
    T_ASK = T_DONE + 2.2
    T_END = T_ASK + 3.6
    total = T_END + 2.8
    if lore is None:  # the Pritter's card lore (never names it, so the guess still works)
        try:
            lore = json.load(open(os.path.join(HERE, 'pritters.json')))[display or name]['lore']
        except Exception:
            lore = ''
    if lore:  # a few lore lines name the Pritter ("other Thuddies"); hide it so the guess still works
        import re
        nm = re.escape(display or name)
        lore = re.sub(rf'\b{nm}(e?s)?\b', '???', lore, flags=re.I)
    lore_at = min(lore_at, max(T0 + 2, T_DONE - 6))
    px0, py0 = (W - side) // 2, 465
    painted = np.zeros(lab.shape, bool)
    last_k = {}
    colour_arr = A.astype(np.uint8)
    line_layer = np.zeros((side, side, 4), np.uint8); line_layer[lines] = (30, 34, 40, 255)
    line_img = Image.fromarray(line_layer, 'RGBA')
    tip, tip_col = (0, 0), GOLD
    for f in range(int(total * FPS)):
        t = f / FPS
        # the page: white until it's colored, then the pond pops in behind
        bgk = ease_out((t - T_DONE - 0.2) / 0.6) if t > T_DONE + 0.2 else 0
        if bgk <= 0:
            frame = white.copy()
        else:
            sc = 1.08 - 0.08 * bgk
            pb = pond.resize((round(W * sc), round(H * sc)), Image.BICUBIC).crop((round((W * sc - W) / 2), round((H * sc - H) / 2), round((W * sc - W) / 2) + W, round((H * sc - H) / 2) + H))
            frame = Image.blend(white, pb, bgk)
        d = ImageDraw.Draw(frame)
        if t < T_HOOK + 0.35:  # the hook: big RELAX AND COLOR floating and wiggling on the white page
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            pk = ease_back(t / 0.35)
            out = ease_out((t - T_HOOK) / 0.35) if t > T_HOOK else 0
            for i_, word in enumerate(('RELAX AND', 'COLOR')):
                sz = max(10, round(170 * pk * (1 - 0.4 * out)))
                fo = font(sz, BALOO); w_ = ld.textlength(word, font=fo)
                cy_ = 860 + i_ * 190 + math.sin(t * 5 + i_) * 18
                word_img = Image.new('RGBA', (int(w_) + 60, sz + 80), (0, 0, 0, 0))
                ImageDraw.Draw(word_img).text((30, 20), word, font=fo, fill=GOLD, stroke_width=max(2, sz // 20), stroke_fill=INK)
                word_img = word_img.rotate(math.sin(t * 7 + i_ * 2) * 5, resample=Image.BICUBIC, expand=True)
                lay.alpha_composite(word_img, (round(W / 2 - word_img.width / 2), round(cy_ - word_img.height / 2)))
            if out > 0:
                lay.putalpha(lay.getchannel('A').point(lambda v, q=1 - out: int(v * q)))
            frame.alpha_composite(lay)
        # small header while coloring
        hk = 1 - (ease_out((t - T_DONE) / 0.4) if t > T_DONE else 0)
        if t < T_HOOK:
            hk = 0
        if hk > 0:
            title(frame, ['Relax And Color', 'With Pritters'], hk * min(1, (t - T_HOOK) / 0.4), max_size=86, f=BALOO, sw=4, gap=-8)  # Nick, Dec 3: fun title text
        e = ease_out((t - T_END) / 0.5) if t > T_END else 0
        if bgk > 0 and e < 1:
            title(frame, [(display or name).upper() + '!'], min(1, (t - T_DONE - 0.3) / 0.4) * (1 - e), f=BALOO, sw=7)
        if e > 0:
            title(frame, CTA, e, f=BALOO, sw=7, gap=-6)
        brush_on = False
        for st, en, r, pts, col in plan:
            if t < st:
                continue
            frac = min(1, (t - st) / max(0.01, en - st))
            upto = int(frac * (len(pts) - 1))
            prev = last_k.get(r, -1)
            if upto > prev:
                tmp = Image.new('L', (side, side), 0); td = ImageDraw.Draw(tmp)
                for (qx, qy) in pts[max(0, prev):upto + 1]:
                    td.ellipse((qx - R, qy - R, qx + R, qy + R), fill=255)
                painted |= (np.array(tmp) > 0) & (lab == r)
                last_k[r] = upto
            if frac < 1:
                tip, tip_col, brush_on = pts[upto], col, True
        if t >= T_DONE:
            painted |= fillable
        gone = ease_out((t - T_END) / 0.4) if t > T_END else 0
        if gone < 1:
            shown = np.zeros((side, side, 4), np.uint8)
            shown[painted] = colour_arr[painted]
            pic = Image.fromarray(shown, 'RGBA')
            if t >= T_DONE:
                k = min(1, (t - T_DONE) / 0.6)
                pic = Image.blend(pic, canvas, k)
            if t < T_DONE + 0.6:
                la = line_img
                if t >= T_DONE:
                    la = line_img.copy(); la.putalpha(la.getchannel('A').point(lambda v, q=1 - (t - T_DONE) / 0.6: int(v * max(0, q))))
                pic.alpha_composite(la)
            ox, oy = px0, py0
            if t < T_HOOK:
                pic = None
            elif t < T_HOOK + 0.5:
                k = max(0.05, ease_back((t - T_HOOK) / 0.5))
                pic = pic.resize((max(1, round(side * k)), max(1, round(side * k))), Image.BICUBIC)
                ox, oy = px0 + (side - pic.width) // 2, py0 + (side - pic.height) // 2
            if pic is None:
                pass
            elif t >= T_DONE:
                frame.alpha_composite(glow(side + 200, (255, 240, 190), int(120 * bgk)), (px0 - 100, py0 - 100))
                pop = 1 + 0.06 * math.sin(math.pi * min(1, (t - T_DONE - 0.2) / 0.5)) if t > T_DONE + 0.2 else 1
                bob = math.sin((t - T_DONE) * 2.4) * 10 * bgk
                if pop != 1:
                    pic = pic.resize((round(side * pop), round(side * pop)), Image.LANCZOS)
                ox, oy = px0 - (pic.width - side) // 2, round(py0 - (pic.height - side) // 2 + bob)
            if pic is not None and gone > 0:
                pic.putalpha(pic.getchannel('A').point(lambda v, q=1 - gone: int(v * q)))
            if pic is not None:
                frame.alpha_composite(pic, (ox, oy))
            if brush_on:
                br = brush_sprite(tip_col)
                bx = px0 + tip[0] + 4 * math.sin(t * 20); by = py0 + tip[1]
                frame.alpha_composite(br, (round(bx - br.width + 18), round(by - br.height + 14)))
        if lore and lore_at <= t < T_ASK + 0.4:  # a little lore in the space under the picture
            k = ease_out((t - lore_at) / 0.6) * (1 - ease_out((t - T_ASK + 0.1) / 0.4) if t > T_ASK - 0.1 else 1)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            fo = font(40, BODY)
            ls = wrap(ld, lore, fo, 760)[:4]
            h = 70 + 50 * len(ls)
            y0 = SAFE_BOTTOM - h + round((1 - k) * 30)
            ld.rounded_rectangle((SAFE_LEFT + 4, y0 + 8, 870 + 4, y0 + h + 8), 34, fill=(0, 0, 0, 40))
            ld.rounded_rectangle((SAFE_LEFT, y0, 870, y0 + h), 34, fill=(255, 248, 225), outline=GOLD, width=5)
            ld.text((SAFE_LEFT + 30, y0 + 14), 'Pritter lore', font=font(36), fill=(184, 122, 0))
            for i, l in enumerate(ls):
                ld.text((SAFE_LEFT + 30, y0 + 60 + i * 50), l, font=fo, fill=INK)
            lay.putalpha(lay.getchannel('A').point(lambda v, q=k: int(v * max(0, q))))
            frame.alpha_composite(lay)
        bottom_prompt(frame, 'Who should we color next?', 'Comment a Pritter!', (t - T_ASK) / 0.5, t, max(0, (t - T_END) / 0.35))
        if t > T_END:
            end_card(frame, ease_out((t - T_END - 0.2) / 0.5), yesterday=False)
        writer(frame)
    return {'pops': [T0], 'reveal': T_DONE, 'strokes': [p[0] for p in plan], 'total': total}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['which', 'tiles', 'tier', 'versus', 'lore', 'color'])
    ap.add_argument('--pritter', default='')
    ap.add_argument('--topic', help='tier: what the list ranks, e.g. "by cuteness"')
    ap.add_argument('--ranks', help='tier: "S:Peartle,Mistwisp;A:Thuddie;B:Gupgulp;C:Squecho"')
    ap.add_argument('--no-names', action='store_true')
    ap.add_argument('--yesterday-label', help="end-card label, default \"Yesterday's Pritter was\"")
    ap.add_argument('--choices', default='')
    ap.add_argument('--art', help="lore: art path under assets/pritters, e.g. Events/Launch/sareva")
    ap.add_argument('--display', help='lore: name on the label')
    ap.add_argument('--line', action='append', help="lore: one of Harry's lines (repeat for more)")
    ap.add_argument('--heading', help='lore: two title lines split by |, default "DID YOU|KNOW?"')
    ap.add_argument('--tag', help='lore: small gold tag under the name, e.g. "LAUNCH PARTY: UNTIL JAN 1"')
    ap.add_argument('--seconds', type=float, default=25.0, help='color: how long the coloring takes')
    ap.add_argument('--out', required=True)
    ap.add_argument('--order', help='tiles: flip order as digits, e.g. 51764 3 = face last; tiles left out flip first as near-empty')
    ap.add_argument('--grid', help='tiles: save a numbered preview of the 9 tiles to this PNG and stop')
    ap.add_argument('--yesterday', help="last video's Pritter, shown on the end card")
    ap.add_argument('--still', type=float, nargs='*', help='only save PNG frames at these times')
    a = ap.parse_args()
    names = [n for n in a.choices.split(',') if n]
    global YESTERDAY
    YESTERDAY = a.yesterday
    global YESTERDAY_LABEL
    if a.yesterday_label:
        YESTERDAY_LABEL = a.yesterday_label
    if a.mode == 'tiles' and a.grid:
        render_tiles(a.pritter, names, None, grid_preview=a.grid); return
    if a.still:
        want = {round(s * FPS): s for s in a.still}; n = [0]
        def writer(fr):
            if n[0] in want:
                fr.convert('RGB').save(f'{a.out}_{want[n[0]]:.1f}.png')
            n[0] += 1
    else:
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', a.out], stdin=subprocess.PIPE)
        def writer(fr):
            ff.stdin.write(fr.convert('RGB').tobytes())
    if a.mode == 'tier':
        ranks = {}
        for part in a.ranks.split(';'):
            r, ns = part.split(':'); ranks[r.strip()] = [n.strip() for n in ns.split(',') if n.strip()]
        info = render_tier(a.topic, ranks, writer, show_names=not a.no_names)
    elif a.mode == 'color':
        info = render_color(a.pritter, writer, art_path=a.art, display=a.display, seconds=a.seconds,
                            heading=None, lore=(a.line or [None])[0])
    elif a.mode == 'versus':
        info = render_versus(a.pritter, writer)
    elif a.mode == 'lore':
        info = render_lore(a.pritter, writer, art_path=a.art, display=a.display, lines=a.line or [],
                           heading=tuple(a.heading.split('|')) if a.heading else ('DID YOU', 'KNOW?'), tag=a.tag)
    elif a.mode == 'which':
        info = render_which(a.pritter, names, writer)
    else:
        info = render_tiles(a.pritter, names, writer, order=[int(c) for c in a.order] if a.order else None)
    if not a.still:
        ff.stdin.close(); ff.wait()
        json.dump(info, open(a.out + '.json', 'w'))
    print(json.dumps(info))

if __name__ == '__main__':
    main()
