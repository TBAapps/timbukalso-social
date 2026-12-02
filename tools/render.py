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
GOLD, INK, CREAM, GREEN = (255, 196, 77), (47, 74, 56), (255, 244, 200), (60, 197, 106)

def font(size, f=FONT):
    return ImageFont.truetype(f, size)

def ease_out(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def ease_back(t):
    t = max(0, min(1, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def background():
    bg = Image.open(ROOT + 'environment/PondBackground.jpg').convert('RGB')
    k = 2.03  # water sits around y 1000-1500 on screen
    bg = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS)
    left = (bg.width - W) // 2; top = bg.height - H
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

def title(frame, lines, alpha=1.0, y=150):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    size = min(fit_size(l, 960, 122) for l in lines)
    for i, l in enumerate(lines):
        text_center(d, W / 2, y + i * (size + 14), l, size)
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

def guess_prompt(frame, t_in, t, out=0.0):
    """Cream pill: 'Guess its name in the comments!' with a bouncing arrow (Nick, Dec 2: no answer choices, no name)."""
    if out >= 1 or t_in <= 0:
        return
    p = ease_back(min(1, t_in))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y0, h = 1300 + (1 - p) * 260, 230
    x0, x1 = 90, 990
    d.rounded_rectangle((x0 + 5, y0 + 10, x1 + 5, y0 + h + 10), 60, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 60, fill=CREAM, outline=INK, width=7)
    text_center(d, W / 2, y0 + 30, 'Know its name? Comment it!', fit_size('Know its name? Comment it!', 840, 66), fill=INK, stroke=CREAM, sw=0)
    text_center(d, W / 2, y0 + 122, 'Or what would YOU name it?', fit_size('Or what would YOU name it?', 840, 66), fill=(230, 110, 40), stroke=CREAM, sw=0)
    by = y0 + h + 26 + 14 * abs(math.sin(t * 5))
    d.polygon([(W / 2 - 40, by), (W / 2 + 40, by), (W / 2, by + 46)], fill=GOLD, outline=INK, width=5)
    keep = p * (1 - out)
    if keep < 1:
        layer.putalpha(layer.getchannel('A').point(lambda a, k=keep: int(a * max(0, min(1, k)))))
    frame.alpha_composite(layer)

def countdown(frame, n, frac):
    """Gold timer bubble on the right of the picture; frac is 0..1 through this second."""
    cx, cy, r = 880, 560, 78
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

CTA = ['FOLLOW FOR A NEW', 'PRITTER EVERY DAY!']  # end-of-video call to action (Nick, Dec 2)
YESTERDAY_LABEL = "Yesterday's Pritter was"
YESTERDAY = None  # set from --yesterday: last video's Pritter, revealed at the very end (never at the start)

def end_card(frame, a):
    logo = Image.open(ROOT + 'logo-title.png').convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = 1290
    if YESTERDAY:
        x0, x1, h = 90, 990, 200
        d.rounded_rectangle((x0 + 5, top + 10, x1 + 5, top + h + 10), 50, fill=(0, 0, 0, 90))
        d.rounded_rectangle((x0, top, x1, top + h), 50, fill=CREAM, outline=INK, width=7)
        thumb = fit_art(load_clean(YESTERDAY), 170)
        layer.alpha_composite(thumb, (x0 + 30 + (170 - thumb.width) // 2, top + 15 + (170 - thumb.height) // 2))
        d.text((x0 + 230, top + 30), YESTERDAY_LABEL, font=font(46, BODY), fill=INK)
        size = fit_size(YESTERDAY.upper() + '!', x1 - x0 - 260, 80)
        d.text((x0 + 230, top + 88), YESTERDAY.upper() + '!', font=font(size), fill=GOLD, stroke_width=6, stroke_fill=INK)
        top += h + 30
        lw = 440
    else:
        lw = 560
    logo = logo.resize((lw, round(lw * logo.height / logo.width)), Image.LANCZOS)
    layer.alpha_composite(logo, ((W - logo.width) // 2, top))
    text_center(d, W / 2, top + logo.height + 12, 'Play free on the App Store', 46, fill=(255, 255, 255), stroke=INK, sw=6, f=BODY)
    layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    frame.alpha_composite(layer)

# ---------------------------------------------------------------- formats

def render_which(name, names, writer, ask=5):
    """Silhouette in the pond: 0.6s rise, `ask` s countdown, reveal ~3.4s."""
    bg = background()
    art = fit_art(load_clean(name), 600)
    sil = silhouette_of(art)
    halo = glow(900, (190, 235, 255), 120)
    T_RISE, T_ASK = 0.6, ask
    T_REVEAL = T_RISE + T_ASK
    total = T_REVEAL + 4.0
    feet = 1160
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        rise = ease_back(t / T_RISE)
        bob = math.sin(t * 2.6) * 22  # floating
        tilt = math.sin(t * 5.2) * 7 + math.sin(t * 1.3) * 3  # wiggling
        rv = (t - T_REVEAL) / 0.35 if t >= T_REVEAL else 0  # 0..1 colour fill
        if t >= T_REVEAL:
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
            rw, rh = 260 + ph * 260, 40 + ph * 36
            a = int(150 * (1 - ph))
            rip = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rip)
            rd.ellipse((W / 2 - rw, feet + 6 - rh, W / 2 + rw, feet + 6 + rh), outline=(255, 255, 255, a), width=6)
            frame.alpha_composite(rip)
        e = ease_out((t - T_REVEAL - 1.6) / 0.5) if t > T_REVEAL + 1.6 else 0
        if e < 1:
            title(frame, ['WHICH PRITTER', 'IS THAT?'], 1 - e)
        if e > 0:
            title(frame, CTA, e)
        if t < T_REVEAL:
            n = T_ASK - int(t - T_RISE) if t >= T_RISE else T_ASK
            frac = (t - T_RISE) % 1 if t >= T_RISE else 0
            countdown(frame, max(1, n), frac)
        guess_prompt(frame, (t - 0.2) / 0.5, t, max(0, (t - T_REVEAL - 1.6) / 0.35))
        if t > T_REVEAL + 1.6:
            end_card(frame, ease_out((t - T_REVEAL - 1.6) / 0.5))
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
    G, CELL, GAP = 3, 256, 10
    side = G * CELL + (G - 1) * GAP
    x0, y0 = (W - side) // 2, 472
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
    total = T_REVEAL + 4.0
    FLIP = 0.34
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle((x0 - 18, y0 - 18, x0 + side + 18, y0 + side + 18), 40, fill=(10, 30, 40, 150))
        frame.alpha_composite(pan)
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
            frame.alpha_composite(img, (tx + (CELL - img.width) // 2, ty))
        if t >= T_REVEAL:
            # colour pops over the whole grid with a bounce
            k = (t - T_REVEAL)
            pop = 1 + 0.08 * math.sin(math.pi * min(1, k / 0.45))
            cp = colour_pic.resize((round(side * pop), round(side * pop)), Image.LANCZOS)
            m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, side - 1, side - 1), 30, fill=255)
            m = m.resize(cp.size); cp.putalpha(m)
            frame.alpha_composite(glow(side + 300, (255, 240, 190), 130), (x0 - 150 - (cp.width - side) // 2, y0 - 150 - (cp.height - side) // 2))
            frame.alpha_composite(cp, (x0 - (cp.width - side) // 2, y0 - (cp.height - side) // 2))
            if k < 0.18:
                frame.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(210 * (1 - k / 0.18)))))
        e = ease_out((t - T_REVEAL - 1.8) / 0.5) if t > T_REVEAL + 1.8 else 0
        if e < 1:
            title(frame, ['CAN YOU NAME', 'THIS PRITTER?'], 1 - e, y=150)
        if e > 0:
            title(frame, CTA, e, y=150)
        guess_prompt(frame, (t - 0.2) / 0.5, t, max(0, (t - T_REVEAL - 1.8) / 0.35))
        if t > T_REVEAL + 1.8:
            end_card(frame, ease_out((t - T_REVEAL - 1.8) / 0.5))
        writer(frame)
    return {'reveal': T_REVEAL, 'flips': sorted(flips.values()), 'total': total}

TIER_COLORS = {'S': (255, 95, 95), 'A': (255, 160, 70), 'B': (255, 214, 80), 'C': (140, 215, 110), 'D': (110, 190, 235)}

def render_tier(topic, ranks, writer, show_names=True):
    """Weekly tier list (Nick, Dec 2): each Pritter pops up big, then drops into its row. Ends on 'Do you agree?'."""
    bg = background()
    rows = list(ranks.keys())
    items = [(r, n) for r in rows for n in ranks[r]]
    bx0, bx1, by0 = 60, 1020, 470
    RH, GAPR, LAB = 172, 12, 150
    SLOT = 150
    art = {n: fit_art(load_clean(n), 300) for _, n in items}
    small = {n: fit_art(load_clean(n), SLOT - 16) for _, n in items}
    T0, PER = 0.9, 1.35
    T_DONE = T0 + len(items) * PER
    total = T_DONE + 2.4 + 3.0
    slot_pos = {}
    for r in rows:
        for k, n in enumerate(ranks[r]):
            ri = rows.index(r)
            slot_pos[n] = (bx0 + LAB + 14 + k * (SLOT + 8), by0 + ri * (RH + GAPR) + (RH - SLOT) // 2)
    for f in range(int(total * FPS)):
        t = f / FPS
        frame = bg.copy()
        e = ease_out((t - T_DONE - 2.4) / 0.5) if t > T_DONE + 2.4 else 0
        if e < 1:
            title(frame, ['RANKING PRITTERS', topic.upper()], 1 - e, y=140)
        if e > 0:
            title(frame, CTA, e, y=140)
        board = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(board)
        for ri, r in enumerate(rows):
            y = by0 + ri * (RH + GAPR)
            bd.rounded_rectangle((bx0, y, bx1, y + RH), 24, fill=(14, 34, 44, 205), outline=CREAM, width=4)
            bd.rounded_rectangle((bx0, y, bx0 + LAB, y + RH), 24, fill=TIER_COLORS.get(r, GOLD), outline=CREAM, width=4)
            fo = font(96); w = bd.textlength(r, font=fo)
            bd.text((bx0 + (LAB - w) / 2, y + RH / 2 - 66), r, font=fo, fill=(255, 255, 255), stroke_width=7, stroke_fill=INK)
        # cream tiles behind the Pritters already placed, so dark ones still read
        for k, (r, n) in enumerate(items):
            if t >= T0 + k * PER + 1.1:
                sx, sy = slot_pos[n]
                bd.rounded_rectangle((sx, sy, sx + SLOT, sy + SLOT), 20, fill=CREAM + (255,))
        frame.alpha_composite(board)
        for k, (r, n) in enumerate(items):
            st = T0 + k * PER
            if t < st:
                continue
            p = t - st
            sx, sy = slot_pos[n]
            if p < 0.75:  # big in the middle
                pop = ease_back(p / 0.35)
                a = art[n]
                sc = max(0.05, pop)
                img = a.resize((max(1, round(a.width * sc)), max(1, round(a.height * sc))), Image.LANCZOS)
                dim = Image.new('RGBA', (W, H), (0, 0, 0, int(110 * min(1, p / 0.2))))
                frame.alpha_composite(dim)
                frame.alpha_composite(glow(560, (255, 245, 200), 140), ((W - 560) // 2, 860 - 280))
                frame.alpha_composite(img, ((W - img.width) // 2, 860 - img.height // 2))
                if show_names:
                    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    text_center(ld, W / 2, 1040, n.upper(), fit_size(n.upper(), 900, 84), fill=(255, 255, 255))
                    frame.alpha_composite(lay)
            else:  # fly into its slot
                q = ease_out((p - 0.75) / 0.35)
                a = small[n]
                cx0, cy0 = W / 2, 860
                cx1, cy1 = sx + SLOT / 2, sy + SLOT / 2
                scale0 = 300 / max(a.width, a.height) * (max(a.width, a.height) / (SLOT - 16))
                sc = scale0 + (1 - scale0) * q
                img = a.resize((max(1, round(a.width * sc)), max(1, round(a.height * sc))), Image.LANCZOS)
                cx, cy = cx0 + (cx1 - cx0) * q, cy0 + (cy1 - cy0) * q
                if q >= 1:
                    bump = 1 + 0.15 * math.sin(math.pi * min(1, (p - 1.1) / 0.25)) if p < 1.35 else 1
                    img = a.resize((max(1, round(a.width * bump)), max(1, round(a.height * bump))), Image.LANCZOS)
                frame.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))
        # prompt under the board
        if t > T_DONE - 0.2:
            k2 = ease_back((t - T_DONE + 0.2) / 0.5)
            out = max(0, (t - T_DONE - 2.4) / 0.35)
            if out < 1:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                y0 = 1300 + (1 - k2) * 200
                d.rounded_rectangle((95, y0 + 10, 995, y0 + 210), 56, fill=(0, 0, 0, 90))
                d.rounded_rectangle((90, y0, 990, y0 + 200), 56, fill=CREAM, outline=INK, width=7)
                text_center(d, W / 2, y0 + 24, 'Do you agree?', 74, fill=INK, stroke=CREAM, sw=0)
                text_center(d, W / 2, y0 + 108, 'Comment your ranking!', 66, fill=(230, 110, 40), stroke=CREAM, sw=0)
                lay.putalpha(lay.getchannel('A').point(lambda v, kk=min(1, k2) * (1 - out): int(v * max(0, kk))))
                frame.alpha_composite(lay)
        if t > T_DONE + 2.4:
            end_card(frame, ease_out((t - T_DONE - 2.4) / 0.5))
        writer(frame)
    return {'drops': [T0 + k * PER + 1.1 for k in range(len(items))], 'pops': [T0 + k * PER for k in range(len(items))], 'done': T_DONE, 'total': total}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['which', 'tiles', 'tier'])
    ap.add_argument('--pritter', default='')
    ap.add_argument('--topic', help='tier: what the list ranks, e.g. "by cuteness"')
    ap.add_argument('--ranks', help='tier: "S:Peartle,Mistwisp;A:Thuddie;B:Gupgulp;C:Squecho"')
    ap.add_argument('--no-names', action='store_true')
    ap.add_argument('--yesterday-label', help="end-card label, default \"Yesterday's Pritter was\"")
    ap.add_argument('--choices', default='')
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
