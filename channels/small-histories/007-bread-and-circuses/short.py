"""Vertical Shorts (1080x1920) cut from the 007 long video. Uses the long video's narration and its shot list; no new voice.
python3 short.py <reaping|vines|panem> [times...]   (times = contact sheet to /tmp/short.png instead of a render)"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '../001-moon-smell/sketch'); sys.path.insert(0, HERE)
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, ease, GRAPH, RUST
from shots import SHOTS as ALL
K.HERE = HERE + 'sketch/'
W, H, FPS = 1080, 1920, 30
# name: (voice chunk, first phrase or None, phrase where it stops or None for the end of the chunk, top label, output file)
SHORTS = {'reaping': ('a1', 'Every nine years', None, 'the myth behind the reaping', 'Hunger Games short 1 reaping.mp4', 'ship_black'),
          'vines': ('b2', None, 'Slaves run from', 'the real rebel behind Katniss', 'Hunger Games short 2 vines.mp4', 'spartacus'),
          'panem': ('c3', 'A few generations earlier', 'It was never the name', 'where the name Panem comes from', 'Hunger Games short 3 panem.mp4', 'two_words')}
NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in SHORTS else 'reaping'
SEC, START, STOP, TOP, OUT, FALLBACK = SHORTS[NAME]      # FALLBACK: drawing for pages that have none
_raw = json.load(open(HERE + f'audio/full/{SEC}.json'))
S = {'text': ''.join(c for s in _raw for c in s['characters']), 'starts': [t for s in _raw for t in s['character_start_times_seconds']]}
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', HERE + f'audio/full/{SEC}.mp3']))
I0 = S['text'].index(START) if START else 0
I1 = S['text'].index(STOP) if STOP else len(S['text'])
T0 = max(0.0, S['starts'][I0] - 0.15)
VO_END = (S['starts'][I1] - 0.3 if STOP else DUR) - T0
END = VO_END + 3.6
PAGES = []


class Page:
    def __init__(self, t): self.t, self.i, self.E = t, len(PAGES), []; self.x0 = self.i * W; PAGES.append(self)
    def sk(self, name, x, y, w, t=None, col=GRAPH): s = Sketch(name, self.x0 + x, y, w, self.t - 0.1 if t is None else t, 0, col); self.E.append(s); return s
    def tx(self, s, t, x, y, size, col=GRAPH, dur=0.5):
        while True:
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if x + e.w <= 960 or size <= 34: break          # keep clear of the Shorts buttons on the right
            size -= 2
        self.E.append(e); return e
    def line(self, pts, t, dur=0.4, col=RUST, width=8, seed=0): self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i))
    def under(self, e, t): self.line([(e.x - self.x0 + 8, e.y + e.h - 4), (e.x - self.x0 + e.w - 12, e.y + e.h - 12)], t)


def wrap(s, n=24):
    if len(s) <= n: return [s]
    w = s.split(); best = None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        if best is None or max(len(a), len(b)) < max(len(best[0]), len(best[1])): best = (a, b)
    return list(best)


def build():
    """the long video's pages that fall inside this Short, re-laid out tall: drawing on top, labels underneath"""
    pos = 0; first = True
    for k, cue, img, labels in ALL:
        if k != SEC: continue
        i = S['text'].find(cue, pos)
        if i < 0: continue
        pos = i; nxt = [S['text'].find(c2, i + 1) for k2, c2, _, _ in ALL if k2 == SEC and S['text'].find(c2, i + 1) > i]
        if (min(nxt) if nxt else len(S['text'])) <= I0 or i >= I1: continue
        p = Page(0.0 if first else S['starts'][i] - T0 - 0.25)
        p.sk(img or FALLBACK, 40, 300, 1000)
        if first: p.tx(TOP, 0.2, 110, 110, 70, RUST)
        y = 1130; lp = i
        for j, lab in enumerate(labels):
            text, _, c = lab.partition('@'); rust = text.startswith('r:'); text = text[2:] if rust else text
            li = S['text'].find(c, lp) if c else i
            if li < 0 or li >= I1 or li < I0: continue          # only labels the narrator actually says inside this Short
            lp = li; tt = max(p.t + 0.3, S['starts'][li] - T0 + 0.05)
            big = len(text) <= 16
            for n, part in enumerate(wrap(text, 20)):
                p.tx(part, tt + 0.15 * n, 110, y, 124 if big else 90, RUST if rust else GRAPH); y += 170 if big else 126
        first = False
    p = Page(VO_END + 0.3); p.sk('thumb', 330, 330, 420)
    p.tx('the full story', VO_END + 0.5, 110, 880, 116); p.tx('is on our channel', VO_END + 0.9, 110, 1030, 100, RUST)
    e = p.tx('History Smalls', VO_END + 1.5, 110, 1260, 124); p.under(e, VO_END + 2.2)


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
    tmp = HERE + f'_s_{NAME}.mp4'; N = int(END * FPS)
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(N):
        a = frame(k / FPS)
        if k > N - 12: a = (a * ((N - k) / 12)).astype(np.uint8)
        pr.stdin.write(a.tobytes())
    pr.stdin.close(); pr.wait()
    out = HERE + OUT
    filt = (f'[1:a]atrim={T0:.2f}:{T0 + VO_END:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={VO_END - 0.1:.2f}:d=0.1[v];[2:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=1,afade=t=out:st={END - 1.5:.2f}:d=1.5[m];'
            '[v][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + f'audio/full/{SEC}.mp3', '-i', HERE + 'audio/full/music.mp3', '-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print('wrote', out, round(END, 1))


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:] if x not in SHORTS] or None)
