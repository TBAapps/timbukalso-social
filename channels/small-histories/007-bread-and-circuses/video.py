"""History Smalls 007 (three true stories behind The Hunger Games), full video, sketch style. Same engine as 001/002.
Pages are built from shots.py (one line per page), not laid out by hand.
Usage:  python3 video.py check             list pages with their lengths; flags bad cues, long/short pages, missing drawings
        python3 video.py sheet [t ...]     contact sheet of frames (default: the end of every page)
        python3 video.py render            full render (parallel) + audio"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '../001-moon-smell/sketch'); sys.path.insert(0, HERE)
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, wavy, ease, W, H, FPS, GRAPH, RUST
from narration import SECTIONS
from shots import SHOTS
K.HERE = HERE + 'sketch/'
GAP = 0.7
TITLE = 2.6          # how long a story's title card is on screen, in the pause before the story
PAUSE = {'open1': 1.4, 'open2': 1.4, 'open3': 1.4, 'open4': 1.4, 'cta': 3.2, 'a3': 3.2, 'b5': 3.2, 'c4': 3.2}   # pause after these chunks (Nick, Dec 10: previews ran together)

# ---- narration timing: clip offsets on the global clock
CLIPS = [k for k, _ in SECTIONS]
def _load(k):
    raw = json.load(open(HERE + f'audio/full/{k}.json'))
    return {'text': ''.join(c for s in raw for c in s['characters']), 'starts': [t for s in raw for t in s['character_start_times_seconds']]}
SEC = {k: _load(k) for k in CLIPS}
DUR = {k: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', HERE + f'audio/full/{k}.mp3'])) for k in CLIPS}
OFF = {}; _t = 0.0
for k in CLIPS:
    OFF[k] = _t; _t += DUR[k] + PAUSE.get(k, GAP)
VOEND = OFF[CLIPS[-1]] + DUR[CLIPS[-1]]
ENDPAGE = VOEND + 3.0                    # silent end card (room for YouTube end-screen tiles on the right)
END = ENDPAGE + 12.0
POS = {k: 0 for k in CLIPS}; BAD = []


def q(k, phrase):
    """time of a phrase; searched forward from the last cue found in that chunk, so cues stay in order"""
    t = SEC[k]['text']; i = t.find(phrase, POS[k])
    if i < 0:
        BAD.append((k, phrase)); i = POS[k]
    POS[k] = i
    return OFF[k] + SEC[k]['starts'][min(i, len(SEC[k]['starts']) - 1)]


# ---- page builder
PAGES = []          # (start_time, [elements])


class Page:
    def __init__(self, t):
        self.t, self.i, self.E = t, len(PAGES), []
        self.x0 = self.i * W
        PAGES.append(self)

    def sk(self, name, x, w, t=None, y=None, dy=0, col=GRAPH):
        s = Sketch(name, self.x0 + x, 0, w, self.t - 0.1 if t is None else t, 0, col)     # default: already there as the page arrives
        s.y = (H - s.h) // 2 + dy if y is None else y
        self.E.append(s); return s

    def fit(self, s, t, x, y, size, col, maxw, dur=0.6):
        while True:
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if e.w <= maxw or size <= 36: break
            size -= 2
        self.E.append(e); return e

    def line(self, pts, t, dur=0.35, col=RUST, width=7, seed=0, arrow=False):
        self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i * 7, arrow))

    def under(self, e, t, col=RUST, pad=0):
        self.line([(e.x - self.x0 + 8, e.y + e.h - 6 + pad), (e.x - self.x0 + e.w - 12, e.y + e.h - 14 + pad)], t, 0.35, col)


def wrap(s, n):
    if len(s) <= n: return [s]
    words = s.split(); best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if best is None or max(len(a), len(b)) < max(len(best[0]), len(best[1])): best = (a, b)
    return list(best) if best else [s]


def build(load=True):
    """one page per shot: drawing on one side (sides alternate), handwritten labels on the other, each label timed to its cue"""
    for n, (k, cue, img, labels) in enumerate(SHOTS):
        if k == 'title':                                   # title card: two big centred lines
            p = Page(OFF[cue] - TITLE); p.k, p.cue, p.img = 'title', cue, None
            for j, lab in enumerate(labels):
                rust = lab.startswith('r:'); e = p.fit(lab[2:] if rust else lab, p.t + 0.3 + 0.25 * j, 0, 330 + 190 * j, 150 if j == 0 else 110, RUST if rust else GRAPH, 1600, dur=0.4)
                e.x = p.x0 + (W - e.w) // 2
            continue
        t = 0.0 if n == 0 else q(k, cue) - 0.25
        p = Page(t); p.k, p.cue, p.img = k, cue, img
        left = n % 2 == 0
        if img and load and os.path.exists(K.HERE + img + '.png'):
            if img == 'thumb': p.sk('thumb', 240, 420); 
            else: p.sk(img, 60 if left else 880, 980)
        if img: tx, maxw = (1110, 740) if left else (90, 740)
        else: tx, maxw = 260, 1400
        rows = []
        for j, lab in enumerate(labels):
            text, _, c = lab.partition('@'); rust = text.startswith('r:'); text = text[2:] if rust else text
            tt = (q(k, c) + 0.05) if c else p.t + 0.35 + 0.1 * j
            big = j == 0 and len(text) <= 22
            for li, part_ in enumerate(wrap(text, 24 if img else 44)):
                rows.append((part_, tt + 0.15 * li, (98 if big else 68) if img else (124 if big else 80), RUST if rust else GRAPH))
        hts = [int(sz * 1.55) for _, _, sz, _ in rows]; y = max(70, (H - sum(hts)) // 2 - 20)
        for (s, tt, sz, col), hh in zip(rows, hts):
            p.fit(s, tt, tx, y, sz, col, maxw); y += hh
    p = Page(ENDPAGE); p.k = p.cue = p.img = 'end'
    if load:
        p.sk('thumb', 110, 330, y=250); p.sk('bell', 520, 330, y=250)
    e = p.fit('History Smalls', ENDPAGE + 0.2, 120, 70, 100, GRAPH, 900); p.under(e, ENDPAGE + 0.9, pad=8)
    p.fit('Like', ENDPAGE + 0.6, 200, 600, 84, RUST, 400, dur=0.4)
    p.fit('Subscribe', ENDPAGE + 1.0, 520, 600, 84, RUST, 500, dur=0.5)
    p.fit('for more little-known history', ENDPAGE + 1.8, 130, 760, 54, GRAPH, 900)
    p.fit('watch next', ENDPAGE + 2.6, 1260, 150, 58, GRAPH, 600)
    p.line([(1050, 250), (1810, 250), (1810, 680), (1050, 680), (1050, 250)], ENDPAGE + 2.8, 0.9, GRAPH, 5)


def check():
    build(load=False)
    for a, b in zip(PAGES, PAGES[1:]):
        d = b.t - a.t; flag = 'LONG' if d > 15.5 else 'SHORT' if d < 3.0 and a.k != 'title' else ''
        if flag: print(f'{flag:5s} {d:5.1f}s  {a.k}  {a.cue}')
    for p in PAGES:
        for e in p.E:
            if isinstance(e, Text) and (e.x - p.x0 + e.w > W - 30 or e.y + e.h > H - 20): print('OFFPAGE', p.k, p.cue)
    print('BAD CUES', BAD)
    need = sorted({s[2] for s in SHOTS if s[2]} | {'bell'}); miss = [n for n in need if not os.path.exists(K.HERE + n + '.png')]
    print(len(PAGES), 'pages', len(need), 'drawings', 'missing', len(miss), miss if len(miss) < 12 else '', 'END', round(END, 1))


def paper_tile():
    rng = np.random.default_rng(4); TW = W * 3
    def noise(div, amp):
        f = 360; n = (rng.normal(0, 1, (H // div, (TW + f) // div + 1)) * amp + 128).clip(0, 255).astype(np.uint8)
        a = np.array(Image.fromarray(n).resize((TW + f, H), Image.BICUBIC)).astype(np.float32) - 128
        w = np.linspace(0, 1, f, dtype=np.float32)[None, :]
        a[:, :f] = a[:, :f] * w + a[:, TW:TW + f] * (1 - w)          # the sheet wraps round with no seam
        return a[:, :TW]
    p = np.tile(K.PAPER, (H, TW, 1)) + noise(3, 20)[..., None] * 0.22 + noise(60, 60)[..., None] * 0.05 * np.array([1, 1, 1.5])
    return p


class Renderer:
    def __init__(self):
        build()
        self.P = paper_tile(); self.TW = self.P.shape[1]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = (1 - 0.10 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.6, 0, 1) ** 1.5)[..., None]
        self.cuts = []
        for p in PAGES[1:]:                           # leave a page only once its last mark has had a moment (up to 0.5 s late)
            last = max(e.t1 for e in PAGES[p.i - 1].E)
            c = max(p.t, min(last + 0.9, p.t + 0.5)); self.cuts.append((c - 0.55, c))
        self.spans = [(0, self.cuts[0][0])] + [(self.cuts[i][1], self.cuts[i + 1][0]) for i in range(len(self.cuts) - 1)] + [(self.cuts[-1][1], END)]

    def cam(self, t):
        x = 0.0
        for i, (a, b) in enumerate(self.cuts):
            if t >= a: x = (i + ease((t - a) / (b - a))) * W
        return x

    def frame(self, t):
        cx = int(self.cam(t)); i0 = cx // W
        idx = (np.arange(cx, cx + W) % self.TW)
        f = self.P[:, idx].copy()
        for pg in PAGES[i0:i0 + 2]:
            for e in pg.E:
                if e.x + e.w <= cx or e.x >= cx + W: continue
                a = e.alpha(t)
                if a is None: continue
                x0, x1 = max(e.x, cx), min(e.x + e.w, cx + W); y0, y1 = max(e.y, 0), min(e.y + e.h, H)
                if x1 <= x0 or y1 <= y0: continue
                aa = a[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x, None]
                reg = f[y0:y1, x0 - cx:x1 - cx]
                f[y0:y1, x0 - cx:x1 - cx] = reg * (1 - aa) + e.col * aa
        im = Image.fromarray(np.clip(f * self.vig, 0, 255).astype(np.uint8))
        z = 1.0
        for a, b in self.spans:
            if a <= t < b: z = 1 + min(0.04, 0.004 * (b - a)) * (t - a) / (b - a)
        if z > 1.001:
            w2, h2 = W / z, H / z
            im = im.resize((W, H), Image.BICUBIC, box=((W - w2) / 2, (H - h2) / 2, (W + w2) / 2, (H + h2) / 2))
        return im


def sheet(times, out='/tmp/sheet.png', cols=4):
    R = Renderer()
    if not times: times = [min(b, END - 0.3) - 0.2 for a, b in R.spans]
    S = Image.new('RGB', (480 * cols, 270 * math.ceil(len(times) / cols)))
    for i, t in enumerate(times): S.paste(R.frame(t).resize((480, 270), Image.LANCZOS), ((i % cols) * 480, (i // cols) * 270))
    S.save(out); print(len(times), 'frames', 'END', round(END, 1), 'pages', len(PAGES))


def part(i, n, out):
    R = Renderer(); N = int(END * FPS); f0, f1 = N * i // n, N * (i + 1) // n
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '24',
                          '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(f0, f1):
        a = np.array(R.frame(k / FPS))
        if k < 12: a = (a * (k / 12)).astype(np.uint8)
        if k > N - 30: a = (a * ((N - k) / 30)).astype(np.uint8)
        p.stdin.write(a.tobytes())
    p.stdin.close(); p.wait()


def audio(out):
    ins = []; filt = []; n = len(CLIPS)
    for i, k in enumerate(CLIPS):
        ins += ['-i', HERE + f'audio/full/{k}.mp3']; filt.append(f'[{i}:a]adelay={int(OFF[k] * 1000)}|{int(OFF[k] * 1000)}[v{i}]')
    ins += ['-stream_loop', '5', '-i', HERE + 'audio/full/music.mp3']
    filt.append(f'[{n}:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=2,afade=t=out:st={END - 5:.2f}:d=5[m]')
    filt.append(''.join(f'[v{i}]' for i in range(n)) + f'[m]amix=inputs={n + 1}:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(filt), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)


def render(n=2):
    parts = [HERE + f'_part{i}.mp4' for i in range(n)]
    ps = [subprocess.Popen([sys.executable, __file__, 'part', str(i), str(n), parts[i]]) for i in range(n)]
    for p in ps: p.wait()
    open(HERE + '_list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    audio(HERE + '_a.m4a')
    out = HERE + 'Hunger Games full v2.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '_list.txt', '-i', HERE + '_a.m4a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
    for p in parts + [HERE + '_list.txt', HERE + '_a.m4a']: os.remove(p)
    print('wrote', out, round(END, 1), 's')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sheet': sheet([float(x) for x in sys.argv[2:]])
    elif cmd == 'part': part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'render': render()
    elif cmd == 'check': check()
