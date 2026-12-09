"""Vertical Short (1080x1920) cut from the purple video's opening. Uses the long video's narration; no new voice."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '../001-moon-smell/sketch')
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, ease, GRAPH
K.HERE = HERE + 'sketch/'
PU = np.array([112, 24, 84], np.float32); WASH = np.array([132, 44, 122], np.float32); RUST = PU
W, H, FPS = 1080, 1920, 30
S = json.load(open(HERE + 'audio/full/s1.json'))
q = lambda ph: S['starts'][S['text'].index(ph)]
VO_END = q('Nouira runs') - 0.3
END = VO_END + 4.0
PAGES = []


class Page:
    def __init__(self, t): self.t, self.i, self.E = t, len(PAGES), []; self.x0 = self.i * W; PAGES.append(self)
    def sk(self, name, x, y, w, t=None, col=GRAPH): s = Sketch(name, self.x0 + x, y, w, self.t - 0.1 if t is None else t, 0, col); self.E.append(s); return s
    def skw(self, name, x, y, w, wt): s = self.sk(name, x, y, w); self.E.insert(self.E.index(s), Sketch(name + '-pu', s.x, s.y, w, wt, 0, WASH)); return s
    def tx(self, s, t, x, y, size, col=GRAPH, dur=0.5):
        while True:
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if x + e.w <= 960 or size <= 34: break          # keep clear of the Shorts buttons on the right
            size -= 2
        self.E.append(e); return e
    def line(self, pts, t, dur=0.4, col=RUST, width=8, seed=0): self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i))
    def under(self, e, t): self.line([(e.x - self.x0 + 8, e.y + e.h - 4), (e.x - self.x0 + e.w - 12, e.y + e.h - 12)], t)


def build():
    R = PU
    p = Page(0); p.sk('beach', 0, 230, 1080, t=0.4)
    e = p.tx('August 2007', 0.2, 110, 1100, 120); p.under(e, 1.4); p.tx('a beach in Tunisia', q('A beach in'), 120, 1290, 72, R)
    p = Page(q('A man named')); p.sk('manback', 240, 120, 600)
    p.tx('Mohamed Ghassen Nouira', q('Mohamed'), 110, 760, 64)
    p.sk('murex', 140, 900, 800, t=q('he sees a dead'))
    p.tx('about the size of his thumb', q('about the size'), 110, 1560, 58, R)
    p = Page(q('And it is leaking')); p.sk('murex', 40, 200, 1000)
    p.sk('stain', 360, 800, 420, t=q('A dark, reddish'), col=PU)
    p.tx('a dark, reddish purple', q('A dark, reddish') + 0.2, 110, 1260, 72, R)
    p.tx('He stops.', q('He stops'), 110, 1400, 110); p.tx('he knows that color', q('Because he knows'), 110, 1580, 68)
    p = Page(q('Not from a beach')); p.sk('classroom', 40, 220, 1000)
    p.tx('not from a beach', q('Not from a beach') + 0.1, 110, 1060, 68)
    p.tx('a history lesson', q('From a history'), 110, 1190, 100, R); p.tx('when he was a boy', q('when he was'), 110, 1360, 68)
    p = Page(q('For three thousand')); p.skw('scales', 40, 330, 1000, q('A pound of it'))
    p.tx('3,000 years', q('For three thousand') + 0.1, 110, 90, 136)
    p.tx('the most expensive', q('the most expensive'), 110, 1150, 72, R); p.tx('color on Earth', q('color on Earth'), 110, 1250, 72, R)
    p.tx('1 pound of dye', q('A pound of it'), 110, 1430, 76, R); p.tx('= 3 pounds of gold', q('three pounds'), 110, 1550, 76)
    p = Page(q('In the end, only')); p.skw('emperor', 140, 110, 800, q('was allowed'))
    p.tx('only one man', q('only one man'), 110, 960, 124)
    p.tx('in the whole Roman world', q('in the whole'), 110, 1140, 62); p.tx('was allowed to wear it', q('was allowed'), 110, 1250, 70, R)
    p = Page(q('And then the craft')); p.sk('workshop', 30, 200, 1020)
    p.tx('the craft died', q('And then the craft') + 0.2, 110, 1040, 120, R)
    p.tx('the people who knew', q('The people who knew'), 110, 1240, 66); p.tx('were gone', q('were gone'), 110, 1340, 66)
    p.tx('no instructions', q('they had left no'), 110, 1500, 96, R)
    p = Page(VO_END + 0.3); p.sk('stain', 290, 260, 500, col=PU)
    p.tx('So how do you', VO_END + 0.5, 110, 840, 110); p.tx('get it back?', VO_END + 0.9, 110, 990, 110, R)
    p.tx('the full story is on our channel', VO_END + 1.5, 110, 1220, 54)
    e = p.tx('History Smalls', VO_END + 1.9, 110, 1330, 120); p.under(e, VO_END + 2.6)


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
    out = HERE + 'Purple short v2.mp4'
    filt = (f'[1:a]atrim=0:{VO_END:.2f},afade=t=out:st={VO_END - 0.1:.2f}:d=0.1[v];[2:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=1,afade=t=out:st={END - 1.5:.2f}:d=1.5[m];'
            '[v][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + 'audio/full/s1.mp3', '-i', HERE + 'audio/full/music.mp3', '-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print('wrote', out, round(END, 1))


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
