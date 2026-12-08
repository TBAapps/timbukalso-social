"""Proof segment (~13 s): every shot goes through the same finishing system (finish.py), so all the pieces mesh.

S1 hook close-up    the salute, he notices the cheese dust, the lick                   (rig, 86 f)
S2 arena wide       his plate pops up, he keeps licking, "Welcome to the Hungry Games!"  (60 f)
S3 reverse          from inside the horn: he sees the snacks, eyes pop, licks his lips   (seated rig, 64 f)
S4 medium           his stomach GROWLS, it rattles him                                   (48 f)
S5 arena wide       the growl rings out like the gong: every rival drops into a sprint crouch (54 f)

Cohesion rules applied to every frame: one ink weight per shot for every character (re-inked after scaling),
locked palettes, one sun (upper left) with contact + cast shadows, flattened/hazed backgrounds, one grade,
drawings and code motion on 2s (smears/impacts on 1s)."""
import math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE); sys.path.insert(0, HERE + '..')
import finish as fx
from finish import on2
from plotter_rig import deform, crumbs
import seated_rig as sr
import s01_rig
import cut_v4 as cv

W, H, FPS = 1080, 1920, 24
C = HERE + 'cache/'
CEL = C + 'cels/'
A = HERE + '../audio/'
OUT = HERE + '../tests/test7-proof-segment.mp4'
RC = fx.ReinkCache()


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def finish_frame(img):
    return fx.grade(img)


# ------------------------------------------------------------------ S1
def shot1():
    s01_rig.SCALER = lambda page, k: fx.reink(page, k, line_px=8)
    frames, events = s01_rig.render()
    return [finish_frame(f) for f in frames], [(n, f, v) for n, f, v in events if n != 'CUT_SWELL'], \
        next(f for n, f, _ in events if n == 'CUT_SWELL')


# ------------------------------------------------------------------ arena (S2, S5)
ZOOM = 1.2
LINE_WIDE = 3.5
# rival, plate centre (bg px), plate width, width of the character relative to the plate, breathing phase, hop delay
RIVALS = [('snaipple', (777, 1073), 256, 0.70, 0.0, 1),
          ('croaket', (255, 1305), 280, 0.90, 0.3, 0),
          ('mossquack', (1250, 1305), 280, 0.62, 0.6, 2),
          ('thuddie', (323, 1711), 290, 0.72, 0.15, 1),
          ('capybarga', (1234, 1711), 290, 1.05, 0.45, 0)]
PLOTTER_PLATE = (777, 1914, 400)
HOP = [0, -10, -16, -14, -6, 0, 0]
HOP_SQ = [(1.0, 1.0), (0.97, 1.05), (0.98, 1.03), (1.0, 1.0), (1.02, 0.97), (1.04, 0.95), (1.0, 1.0)]


class Arena:
    def __init__(self):
        base = Image.open(C + 'bg-a2-flat.png').convert('RGB')
        self.s = s = max(W / base.width, H / base.height) * ZOOM
        big = base.resize((round(base.width * s), round(base.height * s)), Image.LANCZOS)
        self.x0 = x0 = min(max(0, round(big.width * 0.5 - W / 2)), big.width - W)
        self.y0 = y0 = min(round(300 * s) + 80, big.height - H)
        raw = big.crop((x0, y0, x0 + W, y0 + H))
        # two stray dark leaves painted in the bottom grass (under the Shorts UI): replace that strip with grass
        # mirrored from just above it
        ra = np.array(raw)
        src = ra[1600 - 320:1600][::-1].astype(np.float32)
        ra[1600:1920] = np.clip(src * 0.95, 0, 255).astype(np.uint8)
        ra[1590:1610] = cv2.GaussianBlur(ra[1580:1620], (0, 0), 4)[10:30]
        raw = Image.fromarray(ra)
        self.bg = {}
        for n in (10, 9):
            b = raw.copy(); cv.board_digits(b, s, x0, y0, n)
            self.bg[n] = fx.bg_treat(b, haze_to=0.45)
        tf = lambda x, y: (x * s - x0, y * s - y0)
        self.tf = tf
        self.rivals = []
        for name, (px, py), pw, rel, ph, hd in RIVALS:
            idle = Image.open(CEL + f'{name}-idle.png'); ready = Image.open(CEL + f'{name}-ready.png')
            sc = pw * s * rel / idle.width
            cels = {k: fx.sun_tint(RC.get(f'{name}-{k}', c, sc, line_px=LINE_WIDE)) for k, c in (('idle', idle), ('ready', ready))}
            fxp, fyp = tf(px, py)
            self.rivals.append(dict(name=name, cels=cels, x=fxp, y=fyp + pw * s * 0.06, pw=pw * s, ph=ph, hd=hd))
        self.pc = {}
        for n in ('b2-stretch', 'b3-squash', 'b4-lick1', 'b5-lick2'):
            c = Image.open(CEL + f'plotter-{n}.png')
            sc = PLOTTER_PLATE[2] * s / c.width
            self.pc[n] = fx.sun_tint(RC.get('p-' + n, c, sc, line_px=LINE_WIDE))
        self.CX, self.RY = tf(PLOTTER_PLATE[0], PLOTTER_PLATE[1])
        self.PW = PLOTTER_PLATE[2] * s

    def rival_layer(self, fr, f, pose_of):
        """pose_of(rival) -> (cel key, dy, sx, sy, jitter)"""
        for r in self.rivals:
            key, dy, sx, sy, jx = pose_of(r)
            cel = r['cels'][key]
            if sx != 1 or sy != 1:
                pad = Image.new('RGBA', (cel.width + 40, cel.height + 40), (0, 0, 0, 0)); pad.alpha_composite(cel, (20, 40))
                cel = deform(pad, sx, sy, 0)
                cel = cel.crop((0, 0, cel.width, cel.height - 0))
                off = 0
            else:
                off = 0
            w = cel.width
            fr.alpha_composite(fx.ground_shadows((W, H), (r['x'], r['y']), w * 0.8, cel.height, strength=0.8))
            fr.alpha_composite(cel, (round(r['x'] - w / 2 + jx), round(r['y'] - cel.height + dy + (20 if cel.height != r['cels'][key].height else 0))))

    def plotter_layer(self, fr, name, up=0.0, sx=1.0, sy=1.0, tilt=0.0, extra=None):
        cel = self.pc[name]
        if sx != 1 or sy != 1 or tilt:
            pad = Image.new('RGBA', (cel.width + 40, cel.height + 40), (0, 0, 0, 0)); pad.alpha_composite(cel, (20, 40))
            cel = deform(pad, sx, sy, tilt); bot = 0
        else:
            bot = 0
        if extra is not None:
            cel = cel.copy(); extra(cel)
        bottom = self.RY + self.PW * 0.11
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if up >= 0:
            lay.alpha_composite(fx.ground_shadows((W, H), (self.CX, bottom - 4), self.PW * 0.95, self.PW * 0.6, strength=0.9))
        lay.alpha_composite(cel, (round(self.CX - cel.width / 2), round(bottom - up - cel.height)))
        if up < 0:
            ImageDraw.Draw(lay).rectangle((0, round(self.RY + self.PW * 0.05), W, H), fill=(0, 0, 0, 0))
        fr.alpha_composite(lay)


def shot2(ar):
    frames, events = [], [('s_arena_amb.mp3', 0, 0.45), ('s_plate_rise.mp3', 0, 1.0), ('harry-welcome.wav', 12, 1.15)]
    CLUNK = 6
    seq = [('b2-stretch', -260)] * 2 + [('b2-stretch', -90)] * 2 + [('b4-lick1', 40)] * 2 + [('b3-squash', 0)] * 4
    seq += [('b4-lick1', 0)] * (60 - len(seq))
    MOUTH = None
    for f, (name, up) in enumerate(seq):
        fr = ar.bg[10 if f < 46 else 9].convert('RGBA')
        if f == 46: events.append(('BEEP', f, 0.5))

        def pose_of(r, f=f):
            k = f - CLUNK - r['hd']
            hop = HOP[k] if 0 <= k < len(HOP) else 0
            hsx, hsy = HOP_SQ[k] if 0 <= k < len(HOP_SQ) else (1.0, 1.0)
            br = 1 + 0.012 * math.sin(2 * math.pi * (on2(f) / 34 + r['ph']))
            return 'idle', hop, hsx, hsy * br, 0
        ar.rival_layer(fr, f, pose_of)
        if up < 0:
            d = ImageDraw.Draw(fr); hw = ar.PW * 0.52
            d.ellipse((ar.CX - hw, ar.RY - hw * 0.22, ar.CX + hw, ar.RY + hw * 0.30), fill=(30, 26, 22, 255))
        sx = sy = 1.0; tilt = 0.0; extra = None
        if name == 'b4-lick1' and f >= 10:
            k = (f - 10) // 3
            sx, sy, tilt = [(1.0, 1.0, 0), (0.985, 1.025, -1.2), (1.0, 1.0, 0), (1.02, 0.975, 1.0)][k % 4]
            if (f - 10) % 14 < 9:
                t = ((f - 10) % 14) / 14 * 0.6; sd = (f - 10) // 14
                c0 = ar.pc['b4-lick1']
                mouth = (c0.width * 0.52, c0.height * 0.34)
                extra = lambda cel, t=t, sd=sd, m=mouth: cel.alpha_composite(crumbs(cel.size, t, m, seed=sd))
            if (f - 10) % 14 == 0: events.append(('s_pop.mp3', f, 0.35))
        ar.plotter_layer(fr, name, up, sx, sy, tilt, extra)
        if f >= 12:
            cap = cv.caption_layer('WELCOME TO THE HUNGRY GAMES!', 1.15 if f - 12 < 2 else 1.0)
            fr.alpha_composite(cap, ((W - cap.width) // 2, 400 - (cap.height - 200) // 2))
        img = fr.convert('RGB')
        if name == 'b3-squash' and 0 <= f - CLUNK < 4:
            img = cv.shake(img, 0, (14, -10, 6, -3)[f - CLUNK])
        frames.append(finish_frame(img))
    return frames, events


def shot5(ar):
    frames, events = [], [('s_arena_amb.mp3', 0, 0.35), ('GONG', 0, 0.55), ('s_whoosh.mp3', 9, 0.8)]
    N = 54
    for f in range(N):
        fr = ar.bg[9].convert('RGBA')

        def pose_of(r, f=f):
            k = f - 8 - r['hd']                          # staggered: each rival reacts a frame or two apart
            br = 1 + 0.012 * math.sin(2 * math.pi * (on2(f) / 34 + r['ph']))
            if k < 0:
                return 'idle', 0, 1, br, 0
            if k < 2:                                    # anticipation: sink
                return 'idle', 0, 1.03, 0.94, 0
            if k < 4:                                    # snap into the crouch, a touch stretched
                return 'ready', -6, 0.96, 1.06, 0
            if k < 6:
                return 'ready', 0, 1.02, 0.97, 0
            jit = (1 if (on2(f) // 2) % 2 else -1) * 1.5   # tense tremble on 2s
            return 'ready', 0, 1, 1, jit
        ar.rival_layer(fr, f, pose_of)
        for r in ar.rivals:
            k = f - 8 - r['hd']
            top = r['y'] - r['cels']['idle'].height
            if 2 <= k < 10:                              # cartoon '!' pop above each head
                fr.alpha_composite(bang((W, H), (r['x'], top - 26), 1.35 if k < 4 else 1.0))
            if 2 <= k < 8:                               # dust kicked up as they drop into the crouch
                fr.alpha_composite(dust((W, H), (r['x'], r['y']), r['pw'] * 0.5, (k - 2) / 6, r['ph']))
        ar.plotter_layer(fr, 'b3-squash', 0, 1.0, 1.0 + 0.008 * math.sin(on2(f) / 5), 0)
        img = fr.convert('RGB')
        z = 1 + 0.07 * ease(on2(max(0, f - 10)) / 40)      # push in on the standoff
        if z > 1:
            zi = img.resize((round(W * z), round(H * z)), Image.BICUBIC)
            ox, oy = (zi.width - W) // 2, round((zi.height - H) * 0.42)
            img = zi.crop((ox, oy, ox + W, oy + H))
        if f < 4:
            img = cv.shake(img, 0, (8, -6, 4, -2)[f])
        frames.append(finish_frame(img))
    return frames, events


def bang(size, pos, k=1.0):
    lay = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y = pos; h = 46 * k; w = 15 * k
    for col, grow in ((fx.INK + (255,), 5), ((255, 252, 240, 255), 0)):
        d.polygon([(x - w - grow, y - h - grow), (x + w + grow, y - h - grow), (x + w * 0.45 + grow * 0.5, y + grow * 0.6), (x - w * 0.45 - grow * 0.5, y + grow * 0.6)], fill=col)
        r = w * 0.7 + grow
        d.ellipse((x - r, y + h * 0.3 - r, x + r, y + h * 0.3 + r), fill=col)
    return lay


def dust(size, feet, wdt, t, seed):
    lay = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(int(seed * 100))
    a = int(230 * (1 - t))
    for side in (-1, 1):
        for i in range(3):
            cx = feet[0] + side * (wdt * 0.5 + wdt * 0.5 * t + i * 10)
            cy = feet[1] - 8 - i * 9 - 10 * t
            r = (10 + 6 * i) * (0.6 + 0.8 * t)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 226, 196, a), outline=fx.INK + (a,), width=3)
    return lay


# ------------------------------------------------------------------ reverse (S3, S4)
def reverse_bg():
    b = Image.open(C + 'bg-c2-flat.png').convert('RGB')
    s = W / b.width
    big = b.resize((W, round(b.height * s)), Image.LANCZOS)
    yo = (big.height - H) // 2
    return fx.bg_treat(big.crop((0, yo, W, yo + H)), haze_to=0.3, contrast=0.92, sat=0.9), s, yo


def seated_base():
    """seated cel without the drawn grey ground shadow (found on the source drawing, not the painted cel)"""
    base = sr.build()
    a = np.array(base)
    src = np.array(Image.open(sr.P2 + 'k0-stare.png').convert('RGB')).astype(int)
    grayish = (src.max(2) - src.min(2) < 16) & (src.min(2) > 110) & (src.max(2) < 242)
    grayish[:1500] = False
    grayish = cv2.dilate(grayish.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ink = src.max(2) < 90
    a[..., 3] = np.where(grayish & ~ink, 0, a[..., 3])
    lab, n = __import__('scipy').ndimage.label(a[..., 3] > 128)
    if n > 1:
        sz = __import__('scipy').ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        a[..., 3] = np.where(lab == np.argmax(sz) + 1, a[..., 3], 0)
    return Image.fromarray(a)


def shot3():
    braw = Image.open(C + 'bg-c2-flat.png').convert('RGB')
    braw = fx.bg_treat(braw, haze_to=0.3, contrast=0.92, sat=0.9)
    base = seated_base()
    bb = base.getbbox()
    PC = (768, 1676); PLW = 1352 - 184
    frames, events = [], [('s_arena_amb.mp3', 0, 0.3), ('s_pop.mp3', 12, 0.7), ('s_pop.mp3', 25, 0.35)]
    N = 64
    tongue = {25: (0.45, -1), 27: (0.85, -1), 29: (1, -0.55), 31: (1, 0), 33: (1, 0.55), 35: (1, 1), 37: (0.85, 1),
              39: (0.45, 1)}
    for f in range(N):
        g = on2(f)
        pose = dict(gaze=(0, 16), lid=0.12, mouth='smile'); sx = sy = 1.0
        if g < 12:
            if g == 8: pose['closed'] = True
            sy = 1 + 0.006 * math.sin(g / 4)
        elif g < 22:
            k = f - 12
            pose.update(gaze=(0, 18), lid=0.0, brow=16, mouth='o', o=0.9)
            sy, sx = {0: (1.04, 0.975), 1: (1.04, 0.975), 2: (1.015, 0.99), 3: (1.015, 0.99)}.get(k, (1.0, 1.0))
        elif g < 25:
            pose.update(gaze=(0, 16), lid=0.3, brow=4, mouth='smile')
            sy, sx = 0.985, 1.01
        elif g < 41:
            pose.update(gaze=(0, 16), lid=0.3, brow=4, mouth='lick', tongue=tongue.get(g, (1, 0)))
        else:
            pose.update(closed=True, mouth='smile', brow=6)
            sy = 1 + 0.01 * math.sin((g - 41) / 3)
        page = sr.seated(base, pose)
        if sx != 1 or sy != 1:
            page = deform(page, sx, sy, 0)
        Z = 1.3 + 0.07 * ease(f / (N - 1))               # medium shot, slow push in
        sb = W / braw.width * Z
        big = braw.resize((round(braw.width * sb), round(braw.height * sb)), Image.BICUBIC)
        ox = round(PC[0] * sb - W / 2); oy = min(round(PC[1] * sb - 1250), big.height - H)
        fr = big.crop((ox, oy, ox + W, oy + H)).convert('RGBA')
        pcx, pcy = PC[0] * sb - ox, PC[1] * sb - oy
        K0 = PLW * sb * 0.66 / (bb[2] - bb[0])
        cel = fx.reink(page, K0, line_px=7)
        bottom = pcy + 80 * sb
        fr.alpha_composite(fx.ground_shadows((W, H), (pcx, bottom - 30 * sb), (bb[2] - bb[0]) * K0 * 0.72, 200, cast=False, strength=1.0))
        fr.alpha_composite(cel, (round(pcx - (bb[0] + bb[2]) / 2 * K0), round(bottom - bb[3] * K0)))
        frames.append(finish_frame(fr.convert('RGB')))
    return frames, events


def rumble_lines(size, c, r, t, seed):
    lay = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(seed)
    for side in (-1, 1):
        for i in range(3):
            rr = r * (1.08 + 0.09 * i) + rng.uniform(-4, 4)
            a0 = (-28 + i * 6) if side > 0 else (168 - i * 6)
            box = [c[0] - rr, c[1] - rr * 0.9, c[0] + rr, c[1] + rr * 0.9]
            d.arc(box, a0 + rng.uniform(-4, 4), a0 + 40 + rng.uniform(-4, 4), fill=fx.INK + (255,), width=6)
    return lay


def shot4():
    bg, s, yo = reverse_bg()
    bg = bg.filter(ImageFilter.GaussianBlur(6))
    cels = {}
    for n in ('r1-left', 'r2-right'):
        c = Image.open(CEL + f'plotter-{n}.png')
        k = W * 0.95 / c.width
        cels[n] = fx.sun_tint(RC.get('p-' + n, c, k, line_px=7))
    frames, events = [], [('s_big_rumble.mp3', 0, 1.0), ('s_growl.mp3', 6, 0.9)]
    N = 48
    for f in range(N):
        g = on2(f)
        n = 'r1-left' if (g // 4) % 2 == 0 else 'r2-right'
        cel = cels[n]
        wob = [(1.03, 0.97), (0.98, 1.025), (1.02, 0.98), (0.985, 1.02)][(g // 2) % 4]
        pad = Image.new('RGBA', (cel.width + 60, cel.height + 60), (0, 0, 0, 0)); pad.alpha_composite(cel, (30, 60))
        cel2 = deform(pad, *wob, 0)
        fr = bg.copy().convert('RGBA')
        x = (W - cel2.width) // 2; y = H - cel2.height + 120
        fr.alpha_composite(fx.ground_shadows((W, H), (W / 2, H - 40), cel.width * 0.7, cel.height, cast=False))
        fr.alpha_composite(cel2, (x, y))
        belly = (W / 2, y + cel2.height * 0.6)
        if f >= 4:
            fr.alpha_composite(rumble_lines((W, H), belly, cel2.width * 0.42, f, g))
        img = fr.convert('RGB')
        amp = 14 if f < 20 else 9 if f < 36 else 4
        img = cv.shake(img, 0, amp * (1 if (g // 2) % 2 else -1))
        frames.append(finish_frame(img))
    return frames, events


# ------------------------------------------------------------------ assembly
def gong(path, dur=3.2, sr_=44100):
    t = np.arange(int(dur * sr_)) / sr_
    partials = [(98, 1.0, 1.4), (147.5, 0.7, 1.9), (211, 0.5, 1.2), (283, 0.4, 0.9), (391, 0.25, 0.7), (523, 0.15, 0.5)]
    y = sum(a * np.sin(2 * np.pi * fq * t * (1 + 0.004 * np.sin(2 * np.pi * 3 * t))) * np.exp(-t / d) for fq, a, d in partials)
    y *= np.minimum(1, t / 0.008)
    y = y / np.abs(y).max() * 0.8
    wavfile.write(path, sr_, (y * 32767).astype(np.int16))


def main():
    shots = []
    f1, e1, cut1 = shot1(); shots.append((f1, e1)); print('s1', len(f1))
    ar = Arena()
    f2, e2 = shot2(ar); shots.append((f2, e2)); print('s2', len(f2))
    f3, e3 = shot3(); shots.append((f3, e3)); print('s3', len(f3))
    f4, e4 = shot4(); shots.append((f4, e4)); print('s4', len(f4))
    f5, e5 = shot5(ar); shots.append((f5, e5)); print('s5', len(f5))
    frames, events, start = [], [], 0
    for fs, es in shots:
        for n, f, v in es:
            events.append((n, start + f, v, start, start + len(fs)))
        frames += fs; start += len(fs)
    cv.beep('/tmp/beep.wav'); gong('/tmp/gong.wav')
    tmp = HERE + '_proof.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in frames: ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    inputs, parts, labels = [], [], []
    for name, f, vol, s0, s1 in events:
        i = len(inputs) // 2
        inputs += ['-i', {'BEEP': '/tmp/beep.wav', 'GONG': '/tmp/gong.wav'}.get(name, A + name)]
        ms = int(f / FPS * 1000)
        ch = f'[{i + 1}:a]'
        if name in ('s_arena_amb.mp3', 's_salute_swell.mp3', 's_big_rumble.mp3'):
            e = (s1 - f) / FPS                         # beds stop at their shot's cut
            ch += f'atrim=0:{e:.3f},afade=t=out:st={max(0, e - 0.06):.3f}:d=0.06,'
        ch += f'adelay={ms}|{ms},volume={vol}[e{i}]'
        parts.append(ch); labels.append(f'[e{i}]')
    filt = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,apad[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + inputs + ['-filter_complex', filt, '-map', '0:v',
                    '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', OUT], check=True)
    os.remove(tmp)
    print('wrote', OUT, len(frames), len(frames) / FPS)


if __name__ == '__main__':
    if len(sys.argv) > 1:                              # quick stills: python3 proof.py s3 12 30
        which = sys.argv[1]; picks = [int(x) for x in sys.argv[2:]]
        fs, _ = {'s2': lambda: shot2(Arena()), 's3': shot3, 's4': shot4, 's5': lambda: shot5(Arena())}[which]()
        row = Image.new('RGB', (360 * len(picks), 640))
        for i, p in enumerate(picks):
            row.paste(fs[p].resize((360, 640)), (i * 360, 0))
        row.save(f'/tmp/{which}.png')
    else:
        main()
