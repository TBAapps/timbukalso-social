"""Vertical Short (1080x1920) cut from the Moon video's opening. Uses the long video's narration; no new voice."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + 'sketch')
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, ease, GRAPH, RUST
W, H, FPS = 1080, 1920, 30
S = json.load(open(HERE + 'audio/full/s1.json'))
q = lambda ph: S['starts'][S['text'].index(ph)]
VO_END = q('A few minutes later') - 0.3
END = VO_END + 4.6
PAGES = []


class Page:
    def __init__(self, t): self.t, self.i, self.E = t, len(PAGES), []; self.x0 = self.i * W; PAGES.append(self)
    def sk(self, name, x, y, w, t=None): s = Sketch(name, self.x0 + x, y, w, self.t - 0.1 if t is None else t, 0); self.E.append(s); return s
    def tx(self, s, t, x, y, size, col=GRAPH, dur=0.5):
        while True:
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if x + e.w <= 960 or size <= 34: break          # keep clear of the Shorts buttons on the right
            size -= 2
        self.E.append(e); return e
    def line(self, pts, t, dur=0.4, col=RUST, width=8, seed=0): self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i))
    def under(self, e, t): self.line([(e.x - self.x0 + 8, e.y + e.h - 4), (e.x - self.x0 + e.w - 12, e.y + e.h - 12)], t)


def build():
    R = RUST
    p = Page(0); p.sk('moon', 170, 230, 740, t=0.5)
    e = p.tx('December 11, 1972', 0.25, 110, 1060, 96); p.under(e, 1.3); p.tx('Apollo 17', 1.6, 120, 1230, 76, R)
    p = Page(q('Two men')); p.sk('valley', 0, 250, 1080)
    p.line(circle(0.507 * 1080, 250 + 0.589 * 603, 82), q('Taurus'), 0.5)
    p.tx('Taurus-Littrow valley', q('Taurus') + 0.3, 110, 900, 80)
    p.sk('geologist', 70, 1060, 330, t=q('One of them') + 0.3)
    p.tx('Jack Schmitt', q('Jack Schmitt'), 430, 1180, 84); p.tx('geologist', q('geologist'), 440, 1310, 80, R)
    p = Page(q('Seven hours')); p.sk('lm', 120, 230, 840)
    p.tx('7 hours later', q('Seven hours') + 0.1, 110, 90, 84)
    p.tx('a lander the size of a closet', q('lander the size'), 110, 1100, 62)
    p.line(circle(120 + 0.47 * 840, 230 + 0.47 * 840, 88), q('He seals'), 0.5)
    p.tx('hatch sealed', q('He seals') + 0.3, 110, 1230, 80, R)
    p.tx('the cabin fills with air', q('The cabin fills'), 110, 1370, 66)
    p = Page(q('He takes off')); p.sk('helmet-a', 20, 200, 1040)
    p.tx('the smell', q('And the smell'), 110, 1020, 150, R); p.tx('hits him.', q('hits him'), 120, 1220, 124, R)
    p.tx('nobody ever mistakes it', q('A smell nobody'), 120, 1430, 60)
    p = Page(q('"Smells like')); p.sk('radio', 230, 780, 640)
    p.tx('Jack Schmitt, on the radio:', q('"Smells like') - 0.3, 110, 150, 54, dur=0.4)
    p.tx('"Smells like', q('"Smells like'), 100, 250, 116); e = p.tx('gunpowder,', q('"Smells like') + 0.5, 100, 400, 140, R)
    p.tx('just like the boys said."', q('just like the boys'), 110, 610, 70)
    p.tx('no guns', q('no guns'), 110, 1290, 72, dur=0.4); p.tx('no fireworks', q('no fireworks'), 470, 1290, 72, dur=0.4)
    p.tx('nothing has ever been burned', q('and nothing has ever'), 110, 1420, 60, R)
    p = Page(VO_END + 0.3); p.sk('moon', 290, 180, 500)
    p.tx('So what were', VO_END + 0.5, 110, 760, 120); p.tx('they smelling?', VO_END + 0.9, 110, 920, 120, R)
    p.tx('the full story is on our channel', VO_END + 1.7, 110, 1180, 54)
    e = p.tx('History Smalls', VO_END + 2.2, 110, 1290, 120); p.under(e, VO_END + 2.9)


def render(times=None):
    build(); rng = np.random.default_rng(4); CW = W * len(PAGES) + 40
    n = np.array(Image.fromarray((rng.normal(0, 1, (H // 3, CW // 3)) * 20 + 128).clip(0, 255).astype(np.uint8)).resize((CW, H), Image.BICUBIC)).astype(np.float32) - 128
    P = np.tile(K.PAPER, (H, CW, 1)) + n[..., None] * 0.22
    cuts = []
    for p in PAGES[1:]:
        last = max(e.t1 for e in PAGES[p.i - 1].E); c = max(p.t, min(last + 0.8, p.t + 0.4)); cuts.append((c - 0.45, c))
    def frame(t):
        x = 0.0
        for i, (a, b) in enumerate(cuts):
            if t >= a: x = (i + ease((t - a) / (b - a))) * W
        cx = int(x); f = P[:, cx:cx + W].copy()
        for pg in PAGES[cx // W: cx // W + 2]:
            for e in pg.E:
                if e.x + e.w <= cx or e.x >= cx + W: continue
                a = e.alpha(t)
                if a is None: continue
                x0, x1 = max(e.x, cx), min(e.x + e.w, cx + W); y0, y1 = max(e.y, 0), min(e.y + e.h, H)
                if x1 <= x0 or y1 <= y0: continue
                aa = a[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x, None]
                f[y0:y1, x0 - cx:x1 - cx] = f[y0:y1, x0 - cx:x1 - cx] * (1 - aa) + e.col * aa
        return np.clip(f, 0, 255).astype(np.uint8)
    if times:
        s = Image.new('RGB', (270 * len(times), 480))
        for i, t in enumerate(times): s.paste(Image.fromarray(frame(t)).resize((270, 480), Image.LANCZOS), (i * 270, 0))
        s.save('/tmp/short.png'); print('END', round(END, 1), [round(p.t, 1) for p in PAGES]); return
    tmp = HERE + '_s.mp4'; N = int(END * FPS)
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(N):
        a = frame(k / FPS)
        if k > N - 12: a = (a * ((N - k) / 12)).astype(np.uint8)
        pr.stdin.write(a.tobytes())
    pr.stdin.close(); pr.wait()
    out = HERE + 'Moon short v1.mp4'
    filt = (f'[1:a]atrim=0:{VO_END:.2f},afade=t=out:st={VO_END - 0.1:.2f}:d=0.1[v];[2:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=1,afade=t=out:st={END - 1.5:.2f}:d=1.5[m];'
            '[v][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + 'audio/full/s1.mp3', '-i', HERE + 'audio/full/music.mp3', '-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print('wrote', out, round(END, 1))


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
