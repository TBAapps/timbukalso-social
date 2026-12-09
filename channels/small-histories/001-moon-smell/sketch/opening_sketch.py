"""Sketch-style opening (full 89 s) of the Moon video. One long sheet of yellow-grey paper; grey pencil drawings draw
themselves on as the narrator reaches them; one rust pencil for emphasis; the camera slides along the sheet."""
import json, math, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
FONTS = HERE + '../../../fonts/'
W, H, FPS = 1920, 1080, 30
PAPER = np.array([231, 225, 205], np.float32)        # yellowish-greyish off-white
GRAPH = np.array([62, 62, 66], np.float32)           # graphite
RUST = np.array([168, 74, 40], np.float32)           # the one coloured pencil
C = json.load(open(HERE + '../audio/chars.json')); TXT, ST = C['text'], C['starts']
tw = lambda s: ST[TXT.index(s)]
HAND = lambda s: ImageFont.truetype(FONTS + 'ArchitectsDaughter.ttf', s)
NST = 10
CW = W * NST + 60
END = 89.0


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


class Sketch:
    """a pencil drawing that draws itself: outlines first, left to right piece by piece, shading just behind"""
    def __init__(self, name, x, y, w, t0, t1, col=GRAPH):
        g = Image.open(HERE + name + '.png').convert('L')
        h = round(g.height * w / g.width)
        g = np.array(g.resize((w, h), Image.LANCZOS)).astype(np.float32)
        g = np.clip(g / np.percentile(g, 80) * 255, 0, 255)          # paper of the scan becomes pure white
        ink = np.clip((255 - g) / 255 * 1.9 - 0.05, 0, 1) ** 0.8
        ink[ink < 0.08] = 0
        e = 40; fx = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / e, 0, 1); fy = np.clip(np.minimum(np.arange(h), h - 1 - np.arange(h)) / e, 0, 1)
        ink *= fy[:, None] * fx[None, :]
        self.ink, self.x, self.y, self.w, self.h, self.col = ink, x, y, w, h, col
        self.t0 = t0 - 0.4; self.t1 = self.t0 + 0.9                 # finished by the time the narrator says the word
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); self.ramp = xx / w * 0.75 + yy / h * 0.25
        return
        mask = ink > 0.1
        blobs, n = ndimage.label(cv2.dilate(mask.astype(np.uint8), np.ones((21, 21), np.uint8)))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        T = np.ones((h, w), np.float32)
        if n:
            idx = np.arange(1, n + 1)
            cx = ndimage.mean(xx, blobs, idx); cy = ndimage.mean(yy, blobs, idx); area = ndimage.sum(mask, blobs, idx)
            order = np.argsort(cx + 0.35 * cy)
            wts = np.sqrt(np.maximum(area[order], 1)); edges = np.concatenate([[0], np.cumsum(wts) / wts.sum()])
            for k, bi in enumerate(order):
                sl = ndimage.find_objects((blobs == bi + 1).astype(np.uint8))[0]
                sub = blobs[sl] == bi + 1
                u = (xx[sl] - sl[1].start) / max(1, sl[1].stop - sl[1].start) * 0.8 + (yy[sl] - sl[0].start) / max(1, sl[0].stop - sl[0].start) * 0.2
                T[sl][sub] = edges[k] + (edges[k + 1] - edges[k]) * u[sub]
        dark = ink > 0.42
        self.T = np.where(dark, T * 0.82, T * 0.82 + 0.18)
        self.tips = []
        for q in np.linspace(0, 0.82, 80):
            m = dark & (np.abs(T * 0.82 - q) < 0.012)
            ys, xs = np.nonzero(m)
            self.tips.append((xs.mean(), ys.mean()) if len(xs) else None)

    def alpha(self, t):
        # the whole drawing is there at once as a faint first pass, then the pencil "goes over it" in under a second
        p = (t - self.t0) / (self.t1 - self.t0)
        if p <= 0: return None
        if p >= 1.2: return self.ink
        ghost = 0.32 * ease(p * 3.5)
        return self.ink * (ghost + (1 - ghost) * np.clip((p * 1.2 - self.ramp) / 0.2, 0, 1))

    def tip(self, t): return None


class Text:
    """handwritten label that is written on left to right"""
    def __init__(self, s, x, y, size, t0, dur=None, col=GRAPH):
        f = HAND(size); tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
        w = int(tmp.textlength(s, font=f)) + 20; h = int(size * 1.5)
        im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((8, size * 0.15), s, font=f, fill=255)
        self.ink = np.array(im).astype(np.float32) / 255 * 0.92
        self.x, self.y, self.w, self.h, self.t0, self.col = x, y, w, h, t0, col
        self.t1 = t0 + min(0.6, dur or max(0.4, len(s) * 0.04))
        self.ramp = np.linspace(0, 1, w, dtype=np.float32)[None, :]

    def alpha(self, t):
        p = (t - self.t0) / (self.t1 - self.t0)
        if p <= 0: return None
        if p >= 1.05: return self.ink
        return np.clip((p * 1.04 - self.ramp) / 0.03, 0, 1) * self.ink

    def tip(self, t):
        p = (t - self.t0) / (self.t1 - self.t0)
        return (self.x + self.w * p, self.y + self.h * 0.6) if 0 < p < 1 else None


class Stroke:
    """a rust-pencil mark (underline, arrow, circle, wavy line) drawn along its path"""
    def __init__(self, pts, t0, dur=0.5, width=7, col=RUST, seed=0, arrow=False):
        rng = np.random.default_rng(seed)
        pts = np.array(pts, np.float32)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        s = np.linspace(0, d[-1], max(40, int(d[-1] / 6)))
        self.p = np.stack([np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])], 1) + rng.normal(0, 1.1, (len(s), 2))
        self.t0, self.t1, self.width, self.col, self.arrow = t0, t0 + dur, width, col, arrow
        self.x, self.y = int(self.p[:, 0].min()) - 40, int(self.p[:, 1].min()) - 40
        self.w, self.h = int(np.ptp(self.p[:, 0])) + 80, int(np.ptp(self.p[:, 1])) + 80

    def alpha(self, t):
        p = (t - self.t0) / (self.t1 - self.t0)
        if p <= 0: return None
        n = max(2, int(len(self.p) * min(1, p)))
        im = Image.new('L', (self.w, self.h), 0); d = ImageDraw.Draw(im)
        q = [(x - self.x, y - self.y) for x, y in self.p[:n]]
        d.line(q, fill=235, width=self.width, joint='curve')
        if self.arrow and p >= 1:
            (x1, y1), (x0, y0) = q[-1], q[-6]; a = math.atan2(y1 - y0, x1 - x0)
            for da in (2.6, -2.6): d.line([(x1, y1), (x1 + 34 * math.cos(a + da), y1 + 34 * math.sin(a + da))], fill=235, width=self.width)
        return np.array(im.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255

    def tip(self, t):
        p = (t - self.t0) / (self.t1 - self.t0)
        return tuple(self.p[min(len(self.p) - 1, int(len(self.p) * p))]) if 0 < p < 1 else None


def circle(cx, cy, r, n=48, turns=1.08):
    return [(cx + r * math.cos(a) * (1 + 0.03 * math.sin(3 * a)), cy + r * 0.92 * math.sin(a)) for a in np.linspace(-2.4, -2.4 + 2 * math.pi * turns, n)]


def wavy(x0, y0, length, amp=10, waves=3):
    return [(x0 + s, y0 + amp * math.sin(s / length * waves * 2 * math.pi)) for s in np.linspace(0, length, 40)]


def build():
    A, B, Cx, D = 0, W, 2 * W, 3 * W
    T = dict(valley=tw('Two men'), littrow=tw('Taurus'), schmitt=tw('One of them'), geo=tw('geologist'), cabin=tw('Seven hours'), closet=tw('lander the size'),
             hatch=tw('He seals'), air=tw('The cabin fills'), helmet=tw('He takes off'))
    E = [
        Sketch('moon', A + 300, 230, 620, 0.1, 2.6),
        Text('December 11, 1972', A + 1000, 400, 104, 0.25, 2.1),
        Stroke([(A + 1010, 560), (A + 1790, 548)], 2.6, 0.5),
        Text('Apollo 17', A + 1010, 590, 60, 2.7, 0.5, RUST),

        Sketch('valley', B + 40, 150, 1260, T['valley'] - 0.2, T['littrow'] + 0.4),
        Stroke(circle(B + 40 + 0.537 * 1260, 150 + 0.615 * 703, 74), T['littrow'], 0.55, seed=2),
        Stroke([(B + 560, 920), (B + 640, 860), (B + 700, 660)], T['littrow'] + 0.5, 0.4, seed=3, arrow=True),
        Text('Taurus-Littrow valley', B + 130, 900, 72, T['littrow'] + 0.3),
        Sketch('geologist', B + 1370, 250, 470, T['schmitt'] - 0.1, T['geo'] + 0.9),
        Text('Jack Schmitt', B + 1340, 130, 84, T['schmitt'] + 0.6, 0.8),
        Text('geologist', B + 1470, 900, 72, T['geo'], 0.6, RUST),
        Stroke([(B + 1470, 995), (B + 1790, 988)], T['geo'] + 0.6, 0.3, seed=4),

        Sketch('lm', Cx + 150, 130, 800, T['cabin'] - 0.1, T['closet'] + 0.2),
        Text('7 hours later', Cx + 990, 110, 76, T['cabin'], 0.8),
        Sketch('closet', Cx + 1330, 300, 440, T['closet'], T['hatch'] - 0.2),
        Stroke(wavy(Cx + 1090, 560, 130, 12, 2), T['closet'] + 0.9, 0.3, seed=5), Stroke(wavy(Cx + 1090, 610, 130, 12, 2), T['closet'] + 1.2, 0.3, seed=6),
        Text('about the size of a closet', Cx + 1000, 930, 62, T['closet'] + 0.6, 1.2),
        Stroke(circle(Cx + 150 + 0.47 * 800, 130 + 0.47 * 800, 84), T['hatch'], 0.5, seed=7),
        Text('hatch sealed', Cx + 60, 60, 64, T['hatch'] + 0.3, 0.7, RUST),
        Stroke(wavy(Cx + 800, 250, 150, 10, 3), T['air'], 0.35, seed=8), Stroke(wavy(Cx + 800, 300, 150, 10, 3), T['air'] + 0.3, 0.35, seed=9),
        Stroke(wavy(Cx + 800, 350, 150, 10, 3), T['air'] + 0.6, 0.35, seed=10),
        Text('air', Cx + 965, 255, 70, T['air'] + 0.5, 0.4, RUST),

        Sketch('helmet-a', D + 400, 60, 1180, T['helmet'] - 0.25, T['helmet'] + 1.9),
    ]
    S = lambda i: i * W
    D, Eh, F, G, Hq, I, J = S(3), S(4), S(5), S(6), S(7), S(8), S(9)
    q = dict(nose=tw('And within'), voice=tw('His voice'), hou=tw('Down in Houston'), hears=tw('hears it'), hay=tw('Jack Schmitt has hay'), onmoon=tw('On the Moon.'),
             suit=tw('Something he carried'), powder=tw('A fine grey'), smell=tw('And it has a smell'), first=tw("He isn't the first"), crews=tw('The crews before'),
             word=tw('the same word'), sniff=tw('Schmitt sniffs'), quote=tw('Smells like gunpowder'), boys=tw('just like the boys'), gun=tw('Gunpowder. In'),
             noair=tw('no air,'), nofire=tw('no fire,'), burned=tw('where nothing'), strange=tw('And here is'), today=tw('Today,'), hundreds=tw('hundreds of pounds'),
             vault=tw('sit in a vault'), open=tw('Open a container'), nothing=tw('it smells like nothing'), q1=tw('So what did'), q2=tw('Where did the smell'), q3=tw('And what was'), q3b=tw('to the men who'))
    E += [
        Text('nose swells shut', D + 50, 290, 66, q['nose'] + 1.0, 0.6, RUST),
        Stroke([(D + 590, 345), (D + 760, 330), (D + 905, 325)], q['nose'] + 1.5, 0.35, seed=11, arrow=True),
        Text('voice goes thick', D + 50, 410, 66, q['voice'] + 0.2, 0.6),

        Sketch('houston', Eh + 90, 190, 1000, q['hou'], 0),
        Text('Houston', Eh + 1160, 170, 84, q['hou'] + 0.3, 0.5),
        Text('Mission Control', Eh + 1160, 285, 58, q['hou'] + 0.8, 0.6),
        Stroke(wavy(Eh + 620, 150, 170, 10, 3), q['hears'], 0.3, seed=12), Stroke(wavy(Eh + 620, 110, 170, 10, 3), q['hears'] + 0.25, 0.3, seed=13),
        Text('hay fever', Eh + 1150, 470, 124, q['hay'] + 0.9, 0.6),
        Text('on the Moon', Eh + 1160, 660, 92, q['onmoon'], 0.6, RUST),
        Stroke([(Eh + 1165, 800), (Eh + 1760, 790)], q['onmoon'] + 0.6, 0.35, seed=14),

        Sketch('boots', F + 60, 190, 940, q['suit'], 0),
        Text('carried in on his suit', F + 190, 915, 60, q['suit'] + 0.5, 0.6),
        Sketch('powder', F + 1040, 250, 800, q['powder'], 0),
        Text('a fine grey powder', F + 1130, 760, 66, q['powder'] + 0.3, 0.6),
        Stroke(vwavy(F + 1370, 440, 170), q['smell'], 0.35, seed=15), Stroke(vwavy(F + 1450, 430, 190), q['smell'] + 0.2, 0.35, seed=16),
        Stroke(vwavy(F + 1530, 440, 170), q['smell'] + 0.4, 0.35, seed=17),
        Text('it has a smell', F + 1220, 150, 72, q['smell'] + 0.5, 0.5, RUST),

        Sketch('crews', G + 100, 160, 1020, q['first'], 0),
        Text('the crews before him', G + 1160, 300, 62, q['crews'], 0.6),
        Text('the same word', G + 1160, 470, 88, q['word'] - 0.2, 0.6, RUST),
        Stroke([(G + 1165, 600), (G + 1790, 590)], q['word'] + 0.5, 0.35, seed=18),

        Text('Schmitt, on the radio:', Hq + 180, 200, 56, q['quote'] - 0.35, 0.4),
        Text('"Smells like gunpowder,', Hq + 160, 310, 96, q['quote'], 0.6),
        Text('just like the boys said."', Hq + 170, 470, 78, q['boys'], 0.6),
        Sketch('gunpowder', Hq + 1330, 500, 500, q['gun'], 0),
        Stroke([(Hq + 680, 455), (Hq + 1220, 446)], q['gun'] + 0.1, 0.35, seed=19),
        Text('no air', Hq + 180, 640, 66, q['noair'], 0.4), Text('no fire', Hq + 480, 640, 66, q['nofire'], 0.4),
        Text('nothing has ever burned', Hq + 180, 760, 66, q['burned'], 0.6, RUST),

        Text('the strange part', I + 120, 100, 76, q['strange'] + 0.6, 0.6, RUST),
        Sketch('vault', I + 80, 235, 960, q['today'], 0),
        Text('hundreds of pounds', I + 1110, 200, 64, q['hundreds'], 0.6),
        Text('in a vault in Houston', I + 1110, 290, 56, q['vault'], 0.6),
        Sketch('container', I + 1150, 400, 600, q['open'], 0),
        Text('smells like nothing', I + 1170, 850, 70, q['nothing'], 0.6, RUST),

        Sketch('moon', J + 170, 250, 580, q['q1'], 0),
        Text('What did those men smell?', J + 850, 270, 70, q['q1'] + 0.2, 0.6),
        Text('Where did the smell go?', J + 850, 430, 70, q['q2'], 0.6),
        Text('What was that powder doing', J + 850, 590, 70, q['q3'], 0.6, RUST),
        Text('to the men who breathed it?', J + 850, 690, 70, q['q3b'] - 0.2, 0.6, RUST),
    ]
    cuts = [(3.3, 3.95, A, B), (T['cabin'] - 0.75, T['cabin'] - 0.15, B, Cx), (T['helmet'] - 0.85, T['helmet'] - 0.3, Cx, D)]
    prev = D
    for key, x in (('hou', Eh), ('suit', F), ('first', G), ('quote', Hq), ('strange', I), ('q1', J)):
        cuts.append((q[key] - 0.75, q[key] - 0.15, prev, x)); prev = x
    return E, cuts


def vwavy(x0, y0, length, amp=12, waves=2.5):
    return [(x0 + amp * math.sin(s / length * waves * 2 * math.pi), y0 - s) for s in np.linspace(0, length, 40)]


def paper():
    rng = np.random.default_rng(4)
    p = np.tile(PAPER, (H, CW, 1))
    fib = np.array(Image.fromarray((rng.normal(0, 1, (H // 3, CW // 3)) * 20 + 128).clip(0, 255).astype(np.uint8)).resize((CW, H), Image.BICUBIC)).astype(np.float32) - 128
    blot = np.array(Image.fromarray((rng.normal(0, 1, (H // 60, CW // 60)) * 60 + 128).clip(0, 255).astype(np.uint8)).resize((CW, H), Image.BICUBIC)).astype(np.float32) - 128
    return p + fib[..., None] * 0.22 + blot[..., None] * 0.05 * np.array([1, 1, 1.5])


def pencil(fr, tip, col, t):
    x, y = tip[0] + 1.5 * math.sin(t * 40), tip[1] + 1.5 * math.cos(t * 33)
    d = ImageDraw.Draw(fr, 'RGBA'); a = math.radians(-52); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    P = lambda s, o: (x + ux * s + px * o, y + uy * s + py * o)
    d.polygon([P(0, 0), P(34, -11), P(34, 11)], fill=(214, 186, 140, 255)); d.polygon([P(0, 0), P(12, -4), P(12, 4)], fill=tuple(int(v) for v in col) + (255,))
    d.polygon([P(34, -11), P(250, -11), P(250, 11), P(34, 11)], fill=(88, 92, 96, 255) if col is GRAPH else (150, 70, 44, 255))
    d.line([P(34, -4), P(250, -4)], fill=(120, 124, 128, 255) if col is GRAPH else (178, 96, 66, 255), width=4)
    d.polygon([P(250, -11), P(268, -11), P(268, 11), P(250, 11)], fill=(190, 190, 186, 255)); d.polygon([P(268, -11), P(290, -10), P(290, 10), P(268, 11)], fill=(206, 130, 120, 255))


def render(times=None):
    E, cuts = build(); PP = paper()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.10 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.6, 0, 1) ** 1.5)[..., None]

    stations = [(0, cuts[0][0])] + [(cuts[i][1], cuts[i + 1][0]) for i in range(len(cuts) - 1)] + [(cuts[-1][1], END)]

    def cam(t):
        x = 0
        for a, b, x0, x1 in cuts:
            if t >= a: x = x0 + (x1 - x0) * ease((t - a) / (b - a))
        return x + 14 * ease(t / END)                       # the sheet never quite sits still

    def frame(t):
        cx = int(cam(t)); f = PP[:, cx:cx + W].copy(); tip = None
        for e in E:
            if e.x + e.w < cx or e.x > cx + W: continue
            a = e.alpha(t)
            if a is None: continue
            x0, x1 = max(e.x, cx), min(e.x + e.w, cx + W); y0, y1 = max(e.y, 0), min(e.y + e.h, H)
            aa = a[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x, None]
            reg = f[y0:y1, x0 - cx:x1 - cx]
            f[y0:y1, x0 - cx:x1 - cx] = reg * (1 - aa) + e.col * aa
            tp = e.tip(t)
            if tp: tip = ((tp[0] - cx, tp[1]), e.col)
        im = Image.fromarray(np.clip(f * vig, 0, 255).astype(np.uint8))
        z = 1.0
        for a, b in stations:
            if a <= t < b: z = 1 + min(0.06, 0.006 * (b - a)) * (t - a) / (b - a)     # slow push-in while we look at each drawing
        if z > 1.001:
            w2, h2 = W / z, H / z
            im = im.resize((W, H), Image.BICUBIC, box=((W - w2) / 2, (H - h2) / 2, (W + w2) / 2, (H + h2) / 2))
        return im
    if times:
        sheet = Image.new('RGB', (480 * 4, 270 * math.ceil(len(times) / 4)))
        for i, t in enumerate(times): sheet.paste(frame(t).resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
        sheet.save('/tmp/sketch.png'); return
    tmp = HERE + '_v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '23',
                          '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = int(END * FPS)
    for i in range(n):
        a = np.array(frame(i / FPS)).astype(np.float32)
        if i > n - 18: a *= (n - i) / 18
        p.stdin.write(a.astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    out = HERE + 'Moon opening sketch v1.mp4'
    filt = (f"[1:a]anull[vo];[2:a]volume=0.14,afade=t=in:d=1.5,afade=t=out:st={END - 2.5:.2f}:d=2.5[m];"
            f"[vo][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + '../audio/vo.mp3', '-i', HERE + '../audio/music.mp3', '-filter_complex', filt,
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', out], check=True)
    os.remove(tmp); print('wrote', out)


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
