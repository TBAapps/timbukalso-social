"""The Hungry Games, cut v4 (Dec 7 2026). v4 (Nick: "none of the characters match their actual pritter art"):
every Plotter drawing redrawn from his game art (plotter2/), rivals from their game art (rivals/fidelity/).

cut v3 (Dec 7 2026). v3 (Nick): no scary take, cut to the arena mid-lick, flat arena with
every plate the same distance from the horn, real Pritters as rivals (Croaket, Thuddie, Mossquack, Snaipple, Capybarga).

cut v2: shot 1 reworked to 90s TV-cartoon motion, plus shots 2-4.

Rules (Nick, Dec 7: "excellent hand drawn animation, not the usual AI video"):
- 24 fps, every drawing held at least 2 frames (on 2s), timing uneven: fast moves, long holds.
- Every pose is a separate drawing. Motion = anticipation -> smear -> overshoot -> settle, squash and stretch,
  extreme takes, impact frames, camera shakes. No interpolation, no smooth digital zooms.
- Line boil: each held drawing gets one of 3 slight hand-redraw wobbles, switched every 2 frames.

Shots
 1  Hook: three-finger salute, extreme take, cheese-dust lick (close-up, title on frame 1).
 2  Wide from behind Plotter: his dinner plate shoots up into the arena (stretch, overshoot, squash landing).
    Harry: "Welcome to the Hungry Games!" Board counts 10 -> 9.
 3  Reverse from the horn: Plotter stares at the snacks, eye take, licks his lips, drools. Countdown beeps.
 4  Same angle, closer: his stomach rumbles (belly bulges left/right on 2s, camera shakes), giant growl.
"""
import os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
sys.path.insert(0, '/home/claude/timbukalso-social/tools')
import rig

R = os.path.dirname(os.path.abspath(__file__)) + '/'
S1 = S2 = S4 = R + 'plotter2/'
A, FONTS = R + 'audio/', '/home/claude/timbukalso-social/tools/fonts/'
W, H, FPS = 1080, 1920, 24
OUT = R + 'tests/test4-cut-v4.mp4'
INK = (40, 24, 10)

# ---------------------------------------------------------------- helpers
def cutout(path, flip=False, anchor_bottom=False):
    rgb = np.array(Image.open(path).convert('RGB'))
    a = rig.cutout_alpha(rgb)
    lab, n = ndimage.label(a > 0.5)
    if n > 1:                                   # keep the character plus anything touching it (crumbs, sparkles ok)
        sz = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i in range(n) if sz[i] > 400])
        a = a * ndimage.binary_dilation(keep, iterations=3)
    if anchor_bottom:                           # a squashed drawing that ends above the page bottom: sit it down
        rows = np.where(a.max(1) > 0.5)[0]
        gap = rgb.shape[0] - 1 - rows.max()
        if gap > 8:
            rgb = np.roll(rgb, gap, 0); a = np.roll(a, gap, 0); a[:gap] = 0
    im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), 'RGBA')
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def boil_fields(seed=7, amp=1.7):
    """3 smooth displacement fields (frame size): a hand-redraw wobble of ~1.7 px."""
    rng = np.random.default_rng(seed); out = []
    for _ in range(3):
        f = []
        for _ in range(2):
            n = rng.normal(0, 1, (H // 40 + 2, W // 40 + 2)).astype(np.float32)
            n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
            f.append(n / (np.abs(n).max() + 1e-6) * amp)
        gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        out.append((gx + f[0], gy + f[1]))
    return out


BOIL = boil_fields()


def boil(layer, f):
    mx, my = BOIL[(f // 2) % 3]
    arr = np.array(layer)
    return Image.fromarray(cv2.remap(arr, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT), 'RGBA')


def place(cel, scale, cx, bottom):
    """Character layer: cel scaled, its page centered on x=cx with the page bottom at y=bottom."""
    c = cel.resize((round(cel.width * scale), round(cel.height * scale)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(c, (round(cx - c.width / 2), round(bottom - c.height)), ) if True else None
    return layer


def place_safe(cel, scale, cx, bottom):
    c = cel.resize((round(cel.width * scale), round(cel.height * scale)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x, y = round(cx - c.width / 2), round(bottom - c.height)
    cx0, cy0 = max(0, -x), max(0, -y)
    c = c.crop((cx0, cy0, min(c.width, W - x), min(c.height, H - y)))
    layer.alpha_composite(c, (max(0, x), max(0, y)))
    return layer


def bg_fit(path, zoom=1.0, fx=0.5, fy=0.5):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0 = min(max(0, round(im.width * fx - W / 2)), im.width - W)
    y0 = min(max(0, round(im.height * fy - H / 2)), im.height - H)
    return im.crop((x0, y0, x0 + W, y0 + H)), s, x0, y0


def shake(img, dx, dy):
    if not dx and not dy: return img
    out = Image.new('RGB', img.size, (0, 0, 0)); out.paste(img, (dx, dy))
    if dx > 0: out.paste(img.crop((0, 0, dx, H)), (0, dy))
    return img.transform(img.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.NEAREST)


def ctext(d, y, s, size, fill, sw, maxw=800, font='Baloo2_800ExtraBold.ttf'):
    fo = ImageFont.truetype(FONTS + font, size)
    while d.textlength(s, font=fo) > maxw:
        size -= 2; fo = ImageFont.truetype(FONTS + font, size)
    w = d.textlength(s, font=fo)
    d.text((480 - w / 2, y), s, font=fo, fill=fill, stroke_width=sw, stroke_fill=INK)   # centred on the safe area (x 60..900)


def title_layer(scale=1.0):
    t = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    ctext(d, 0, 'PRITTERS:', 78, (255, 244, 210), 9)
    ctext(d, 80, 'THE HUNGRY GAMES', 118, (255, 196, 60), 12)
    return t if scale == 1 else t.resize((round(W * scale), round(300 * scale)), Image.LANCZOS)


def caption_layer(text, pop=1.0):
    t = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    words = text.split(); lines = [' '.join(words[:len(words) // 2 + 1]), ' '.join(words[len(words) // 2 + 1:])]
    for i, ln in enumerate(lines):
        ctext(d, i * 84, ln, 76, (255, 255, 255), 10, maxw=800)
    return t if pop == 1 else t.resize((round(W * pop), round(200 * pop)), Image.LANCZOS)


# ---------------------------------------------------------------- shot 1: the hook
def bg_solemn():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W * 0.52) / W) ** 2 + ((y - H * 0.42) / H * 0.9) ** 2)
    glow = np.clip(1 - d * 1.9, 0, 1) ** 1.6
    base = np.array([18, 22, 40], np.float32); hi = np.array([96, 86, 120], np.float32)
    img = base + (hi - base) * glow[..., None]
    img += np.random.default_rng(3).normal(0, 3.0, img.shape[:2])[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d2 = ImageDraw.Draw(im, 'RGBA')
    d2.polygon([(W * 0.36, 0), (W * 0.64, 0), (W * 0.86, H), (W * 0.18, H)], fill=(255, 240, 200, 14))
    return im.filter(ImageFilter.GaussianBlur(1))


def bg_cheesy():
    im = Image.new('RGB', (W, H), (255, 170, 40)); d = ImageDraw.Draw(im)
    cx, cy, n = W / 2, H * 0.47, 18
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 0.5) / n
        d.polygon([(cx, cy), (cx + 3000 * np.cos(a0), cy + 3000 * np.sin(a0)),
                   (cx + 3000 * np.cos(a1), cy + 3000 * np.sin(a1))], fill=(255, 196, 70))
    return im


def shot1(frames, events):
    K, DY = 0.72, 230
    names = ['h1-ready', 'h0-dip', 'h2s-smear', 'h3o-over', 'h3-salute', 'h4-notice',
             'l1-squash', 'h5-lick1', 'l2-stretch', 'h6-lick2']
    cels = {n: place_safe(cutout(S1 + n + '.png', anchor_bottom=n in ('h0-dip', 'l1-squash')),
                          K, W / 2 - 90, DY + 2752 * K) for n in names}
    # (drawing, frames, flags)  -- on 2s, uneven timing
    sheet = [('h1-ready', 8), ('h0-dip', 6), ('h2s-smear', 2), ('h3o-over', 4), ('h3-salute', 22),
             ('h4-notice', 12),
             ('IMPACT', 2),
             ('l1-squash', 4), ('h5-lick1', 3), ('l2-stretch', 5), ('h6-lick2', 3)]   # cut to the arena mid-lick
    solemn, cheesy = bg_solemn(), bg_cheesy()
    f0 = len(frames); t = 0; cheese = False
    events.append(('s_salute_swell.mp3', f0, None, 1.0))
    for name, n in sheet:
        if name == 'h2s-smear': events.append(('s_whoosh.mp3', f0 + t, None, 0.8))
        if name == 'h4x-take': events.append(('s_pop.mp3', f0 + t, None, 1.0))
        if name == 'IMPACT':
            cheese = True
            events.append(('s_scratch.mp3', f0 + t - 1, None, 1.0))
            events.append(('CUT_SWELL', f0 + t, None, 0))
            for k in range(n):                      # impact frames: flat white, then cheese-orange silhouette
                fr = Image.new('RGB', (W, H), (255, 252, 235) if k == 0 else (255, 196, 70))
                if k == 1:
                    sil = cels['l1-squash'].split()[3]
                    fr.paste((120, 60, 10), mask=sil)
                frames.append(fr); t += 1
            continue
        if name in ('h5-lick1', 'h6-lick2'): events.append(('s_pop.mp3', f0 + t, None, 0.5))
        if name == 'g1-stretch': events.append(('s_whoosh.mp3', f0 + t, None, 0.6))
        for k in range(n):
            f = f0 + t
            fr = (cheesy if cheese else solemn).copy().convert('RGBA')
            fr.alpha_composite(boil(cels[name], f))
            tl = title_layer(1.25 if t == 0 else 1.1 if t == 1 else 1.0)
            fr.alpha_composite(tl, ((W - tl.width) // 2, 236 - (tl.height - 300) // 2))
            img = fr.convert('RGB')
            if name == 'h4x-take' and k < 4: img = shake(img, (-14, 14, -8, 8)[k], (6, -6, 4, -4)[k])
            if name == 'g1-stretch' and k < 2: img = shake(img, 0, -10 if k == 0 else 6)
            frames.append(img); t += 1


# ---------------------------------------------------------------- shot 2: plate rises into the arena
def board_digits(img, s, x0, y0, n):
    """Repaint the scoreboard screen (bg-a2 px 538..1004 x 386..615) with the count n, in its own red LED style."""
    d = ImageDraw.Draw(img)
    bx0, by0, bx1, by1 = [round(v * s) for v in (560, 400, 984, 600)]
    bx0 -= x0; bx1 -= x0; by0 -= y0; by1 -= y0
    d.rectangle((bx0, by0, bx1, by1), fill=(28, 26, 30))
    fo = ImageFont.truetype(FONTS + 'VT323_400Regular.ttf', round((by1 - by0) * 1.15))
    txt = str(n); w = d.textlength(txt, font=fo)
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.text(((bx0 + bx1 - w) / 2, by0 - (by1 - by0) * 0.12), txt, font=fo, fill=(255, 60, 40, 255))
    gb = glow.filter(ImageFilter.GaussianBlur(5)); img.paste(gb, (0, 0), gb)
    d.text(((bx0 + bx1 - w) / 2, by0 - (by1 - by0) * 0.12), txt, font=fo, fill=(255, 92, 66))


def arena_plate():
    """bg-a2 with the painted hatch at the bottom replaced by meadow grass (cloned from the left)."""
    im = Image.open(R + 'set/bg-a2-wide.png').convert('RGB')
    patch = im.crop((0, 2250, 560, 2600))
    m = Image.new('L', patch.size, 0); ImageDraw.Draw(m).rounded_rectangle((30, 20, 530, 330), 60, fill=255)
    im.paste(patch, (488, 2250), m.filter(ImageFilter.GaussianBlur(18)))
    return im


# rivals on the ring, every plate the same distance from the horn (bg-a2 px): who, view, flip, plate centre, plate width
RIVALS = [('snaipple-front', False, (777, 1073), 256),    # behind the horn, facing it (toward camera)
          ('croaket-side', True, (255, 1305), 280),       # left, turned right toward the horn
          ('mossquack-side', False, (1250, 1305), 280),   # right, facing left toward the horn
          ('thuddie-back34', True, (323, 1711), 290),     # front-left, 3/4 back facing the horn
          ('capybarga-back34', False, (1234, 1711), 290)] # front-right, 3/4 back facing the horn
PLOTTER_PLATE = (777, 1914, 400)                         # the front of the ring: centre x, y and plate width


def rival_cel(name, flip):
    rgb = np.array(Image.open(R + f'rivals/fidelity/{name}.png').convert('RGB'))
    a = rig.cutout_alpha(rgb)
    lab, n = ndimage.label(a > 0.5)
    if n > 1:                                              # keep the figure, drop slivers of the next pose
        sz = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)); a = a * (lab == np.argmax(sz) + 1)
    im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), 'RGBA').crop(Image.fromarray((a * 255).astype(np.uint8)).getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def shot2(frames, events):
    ZOOM = 1.4                                             # frame the ring: board at the top, Plotter's plate at the bottom
    base = arena_plate()
    s = max(W / base.width, H / base.height) * ZOOM
    big = base.resize((round(base.width * s), round(base.height * s)), Image.LANCZOS)
    x0 = min(max(0, round(big.width * 0.5 - W / 2)), big.width - W)
    y0 = min(round(300 * s), big.height - H)
    bg = big.crop((x0, y0, x0 + W, y0 + H))
    tf = lambda x, y: (x * s - x0, y * s - y0)
    # rival layer (each sits on its plate, held drawing with boil)
    rivals = []
    for name, flip, (px, py), pw in RIVALS:
        c = rival_cel(name, flip)
        sc = pw * 0.78 * s / c.width
        fx, fy = tf(px, py)
        rivals.append((c, sc, fx, fy + pw * s * 0.10))
    # Plotter on his plate (b-series, flipped so he faces the horn)
    cels = {n: cutout(S2 + n + '.png') for n in ('b2-stretch', 'b3-squash', 'b4-lick1', 'b5-lick2')}
    pbox = cels['b3-squash'].getbbox(); plate_px = (pbox[2] - pbox[0])
    SC = PLOTTER_PLATE[2] * s / plate_px
    CX, RY = tf(PLOTTER_PLATE[0], PLOTTER_PLATE[1])
    # page bottom so the plate centre sits on the ring: plate centre in the page is ~85% down
    FLOOR = RY + 2048 * SC * 0.15
    GROUND = RY + PLOTTER_PLATE[2] * s * 0.16              # nothing of the rising plate shows below this line
    # (drawing, frames, rise offset px above rest; negative = below ground)
    sheet = [('b2-stretch', 2, -260), ('b2-stretch', 2, -90), ('b4-lick1', 2, 40),   # shoots up, overshoots
             ('b3-squash', 4, 0),                                                       # lands: squash + shake
             ('b4-lick1', 4, 0), ('b5-lick2', 3, 0), ('b4-lick1', 5, 0), ('b5-lick2', 3, 0),
             ('b4-lick1', 6, 0), ('b5-lick2', 4, 0), ('b4-lick1', 8, 0), ('b5-lick2', 4, 0), ('b4-lick1', 10, 0)]
    f0 = len(frames); t = 0
    events.append(('s_arena_amb.mp3', f0, None, 0.45))
    events.append(('s_plate_rise.mp3', f0, None, 1.0))
    events.append(('harry-welcome.wav', f0 + 12, None, 1.15))
    cap_on = f0 + 12
    for name, n, up in sheet:
        if name in ('b4-lick1',) and up == 0 and t > 10: events.append(('s_pop.mp3', f0 + t, None, 0.35))
        for k in range(n):
            f = f0 + t
            fr = bg.copy(); board_digits(fr, s, x0, y0, 10 if t < 44 else 9)
            if t == 44: events.append(('BEEP', f, None, 0.5))
            fr = fr.convert('RGBA')
            rl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            for c, sc, fx, fy in rivals:
                rl.alpha_composite(place_safe(c, sc, fx, fy))
            fr.alpha_composite(boil(rl, f + 1))
            if up < 0:                                       # the lift hole while the plate comes up
                d = ImageDraw.Draw(fr); hw = PLOTTER_PLATE[2] * s * 0.52
                d.ellipse((CX - hw, RY - hw * 0.22, CX + hw, RY + hw * 0.30), fill=(30, 26, 22, 255))
            pl = place_safe(cels[name], SC, CX, FLOOR - up)
            if up < 0:                                       # rising out of the ground: hide what is still below
                ImageDraw.Draw(pl).rectangle((0, round(GROUND), W, H), fill=(0, 0, 0, 0))
            fr.alpha_composite(boil(pl, f))
            if f >= cap_on:
                c = caption_layer('WELCOME TO THE HUNGRY GAMES!', 1.15 if f - cap_on < 2 else 1.0)
                fr.alpha_composite(c, ((W - c.width) // 2, 400 - (c.height - 200) // 2))
            img = fr.convert('RGB')
            if name == 'b3-squash' and k < 4: img = shake(img, 0, (14, -10, 6, -3)[k])
            frames.append(img); t += 1


# ---------------------------------------------------------------- shot 3 + 4: reverse from the horn
REF_BOX = None


def reverse_frame(cel, f, zoom=1.0, fy=0.62):
    """Plotter seated on the plate in the reverse bg. Every key is placed with k0's box so they stay registered."""
    global REF_BOX
    if REF_BOX is None:
        c0 = cutout(S1 + 'k0-stare.png'); bb = c0.getbbox()
        a = np.array(c0)
        ink = (a[..., 3] > 200) & (a[..., :3].astype(int).sum(2) < 200)   # dark outline only, not the soft drawn shadow
        rows = np.where(ink.any(1))[0]
        REF_BOX = (bb[0], bb[1], bb[2], int(rows.max()))
    bg, s, x0, y0 = bg_fit(R + 'set/bg-c2-reverse.png', zoom=zoom, fy=fy)
    px, py = 768 * s - x0, 1676 * s - y0                   # plate centre in bg-c (page px 768, 1676)
    bw = REF_BOX[2] - REF_BOX[0]
    sc = (1352 - 184) * s * 0.62 / bw                      # body = 62% of the plate width
    cx_page = (REF_BOX[0] + REF_BOX[2]) / 2
    feet = REF_BOX[3]
    cel = cel.copy(); ImageDraw.Draw(cel).rectangle((0, feet + 6, cel.width, cel.height), fill=(0, 0, 0, 0))  # drop the drawn shadow
    c = cel.resize((round(cel.width * sc), round(cel.height * sc)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    seat_y = py - 0.02 * (1853 - 1500) * s                 # his bottom sits on the plate, just behind its centre
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))            # contact shadow where he touches the plate
    hw = bw * sc * 0.42
    ImageDraw.Draw(sh).ellipse((px - hw, seat_y - hw * 0.14, px + hw, seat_y + hw * 0.16), fill=(60, 50, 40, 90))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    layer.alpha_composite(c, (round(px - cx_page * sc), round(seat_y - feet * sc)))
    fr = bg.convert('RGBA'); fr.alpha_composite(boil(layer, f))
    return fr


def shot3(frames, events):
    keys = {i: cutout(S1 + n + '.png') for i, n in enumerate(['k0-stare', 'k1-surprise', 'k2-lick', 'k3-lick', 'k4-drool'])}
    sheet = [(0, 14), (1, 2), (1, 10), (2, 4), (3, 3), (2, 4), (3, 3), (4, 22)]   # stare, take, lick lick, drool grin
    f0 = len(frames); t = 0
    for sec in range(0, 3):                                  # countdown beeps each second: 8, 7, 6
        events.append(('BEEP', f0 + sec * 24, None, 0.5))
    for i, n in sheet:
        if i == 1 and n == 2: events.append(('s_pop.mp3', f0 + t, None, 0.9))
        for k in range(n):
            f = f0 + t
            img = reverse_frame(keys[i], f).convert('RGB')
            if i == 1 and n == 2: img = shake(img, -10 if k == 0 else 10, 0)
            frames.append(img); t += 1


def shot4(frames, events):
    cels = {'r1': cutout(S4 + 'r1-left.png'), 'r2': cutout(S4 + 'r2-right.png'), 'k0': cutout(S4 + 'k0-stare.png')}
    f0 = len(frames); t = 0
    events.append(('s_big_rumble.mp3', f0 + 2, None, 1.3))
    sheet = [('k0', 2)] + [('r1', 2), ('r2', 2)] * 6 + [('r2', 10)]
    sh = [(14, 4), (-14, -4), (10, 6), (-10, -2), (12, 0), (-12, 4)]
    for name, n in sheet:
        for k in range(n):
            f = f0 + t
            img = reverse_frame(cels[name], f, zoom=1.3, fy=0.55).convert('RGB')
            if name != 'k0' and t < 26:
                dx, dy = sh[(t // 2) % len(sh)]; img = shake(img, dx, dy)
            frames.append(img); t += 1


# ---------------------------------------------------------------- render + mix
def beep(path):
    sr = 44100; tt = np.arange(int(sr * 0.14)) / sr
    y = 0.35 * np.sign(np.sin(2 * np.pi * 880 * tt)) * np.exp(-tt * 18)
    import wave
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype(np.int16).tobytes())


def main():
    frames, events = [], []
    for shot in (shot1, shot2, shot3, shot4):
        n0 = len(frames); shot(frames, events)
        print(f'{shot.__name__}: {len(frames) - n0} frames ({(len(frames) - n0) / FPS:.2f}s)')
    tmp = R + 'tests/_v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in frames: ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()

    beep('/tmp/beep.wav')
    cut_swell = next(f for name, f, _, _ in events if name == 'CUT_SWELL')
    inputs, parts, labels = [], [], []
    for name, f, _, vol in events:
        if name == 'CUT_SWELL': continue
        src = '/tmp/beep.wav' if name == 'BEEP' else A + name
        i = len(inputs) // 2; inputs += ["-i", src]
        ms = int(f / FPS * 1000)
        chain = f'[{i + 1}:a]'
        if name == 's_salute_swell.mp3':
            end = cut_swell / FPS
            chain += f'atrim=0:{end:.3f},afade=t=out:st={end - 0.05:.3f}:d=0.05,'
        chain += f'adelay={ms}|{ms},volume={vol}[e{i}]'
        parts.append(chain); labels.append(f'[e{i}]')
    filt = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + inputs +
                   ['-filter_complex', filt, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', '-shortest', OUT], check=True)
    os.remove(tmp)
    print('wrote', OUT, f'{len(frames)} frames, {len(frames) / FPS:.2f}s')


if __name__ == '__main__':
    main()
