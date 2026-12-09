"""Sketch-style test: first 23 s of the Moon opening. One long sheet of yellow-grey paper; grey pencil drawings draw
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
CW = W * 4 + 60
END = 24.8


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


class Sketch:
    """a pencil drawing that draws itself: outlines first, left to right piece by piece, shading just behind"""
    def __init__(self, name, x, y, w, t0, t1, col=GRAPH):
        g = Image.open(HERE + name + '.png').convert('L')
        h = round(g.height * w / g.width)
        g = np.array(g.resize((w, h), Image.LANCZOS)).astype(np.float32)
        ink = np.clip((255 - g) / 255 * 1.9, 0, 1) ** 0.8
        ink[ink < 0.06] = 0
        self.ink, self.x, self.y, self.w, self.h, self.t0, self.t1, self.col = ink, x, y, w, h, t0, t1, col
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
        p = (t - self.t0) / (self.t1 - self.t0)
        if p <= 0: return None
        if p >= 1.08: return self.ink
        return np.clip((p * 1.06 - self.T) / 0.035, 0, 1) * self.ink

    def tip(self, t):
        p = (t - self.t0) / (self.t1 - self.t0)
        if not 0 < p < 0.82 / 1.06: return None
        i = min(79, int(p * 1.06 / 0.82 * 79))
        for j in range(i, -1, -1):
            if self.tips[j] is not None: return (self.x + self.tips[j][0], self.y + self.tips[j][1])
        return None


class Text:
    """handwritten label that is written on left to right"""
    def __init__(self, s, x, y, size, t0, dur=None, col=GRAPH):
        f = HAND(size); tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
        w = int(tmp.textlength(s, font=f)) + 20; h = int(size * 1.5)
        im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((8, size * 0.15), s, font=f, fill=255)
        self.ink = np.array(im).astype(np.float32) / 255 * 0.92
        self.x, self.y, self.w, self.h, self.t0, self.col = x, y, w, h, t0, col
        self.t1 = t0 + (dur or max(0.5, len(s) * 0.055))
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

        Sketch('helmet', D + 420, 120, 1120, T['helmet'] - 0.25, T['helmet'] + 1.9),
    ]
    cuts = [(3.3, 3.95, A, B), (T['cabin'] - 0.75, T['cabin'] - 0.15, B, Cx), (T['helmet'] - 0.85, T['helmet'] - 0.3, Cx, D)]
    return E, cuts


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
        if tip: pencil(im, tip[0], tip[1], t)
        return im
    if times:
        sheet = Image.new('RGB', (480 * 4, 270 * math.ceil(len(times) / 4)))
        for i, t in enumerate(times): sheet.paste(frame(t).resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
        sheet.save('/tmp/sketch.png'); return
    tmp = HERE + '_v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20',
                          '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = int(END * FPS)
    for i in range(n):
        a = np.array(frame(i / FPS)).astype(np.float32)
        if i > n - 18: a *= (n - i) / 18
        p.stdin.write(a.astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    # pencil scratch: soft filtered noise while anything is being drawn
    sr = 44100; tt = np.arange(int(END * sr)) / sr; env = np.zeros_like(tt)
    for e in E:
        m = (tt > e.t0) & (tt < e.t1); env[m] = np.maximum(env[m], 0.5 + 0.5 * np.abs(np.sin(tt[m] * (23 if isinstance(e, Sketch) else 31))))
    noise = np.random.default_rng(1).normal(0, 1, len(tt)); noise = np.convolve(noise, np.ones(6) / 6, 'same') - np.convolve(noise, np.ones(60) / 60, 'same')
    scr = (noise * ndimage.uniform_filter1d(env, 800) * 0.05 * 32767).astype(np.int16)
    with wave.open(HERE + '_scratch.wav', 'wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(scr.tobytes())
    out = HERE + 'Moon sketch test.mp4'
    vo_end = tw('And within') - 0.1
    filt = (f"[1:a]atrim=0:{vo_end:.2f},afade=t=out:st={vo_end - 0.08:.2f}:d=0.08,adelay=0|0[vo];[2:a]volume=0.14,afade=t=in:d=1.5,afade=t=out:st={END - 2.5:.2f}:d=2.5[m];"
            f"[3:a]volume=1.0[s];[vo][m][s]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + '../audio/vo.mp3', '-i', HERE + '../audio/music.mp3', '-i', HERE + '_scratch.wav', '-filter_complex', filt,
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', out], check=True)
    os.remove(tmp); os.remove(HERE + '_scratch.wav'); print('wrote', out)


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
