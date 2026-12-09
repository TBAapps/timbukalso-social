"""History Smalls 002 (purple), full video, sketch style. Same engine as 001, plus one purple pencil for the dye. One long sheet of paper; a page ("station") per beat.
Usage:  python3 video.py sheet [t ...]     contact sheet of frames (default: the end of every page)
        python3 video.py render            full render (parallel) + audio
        python3 video.py part i n out.mp4  internal: render slice i of n"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '../001-moon-smell/sketch'); sys.path.insert(0, HERE)
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, wavy, ease, W, H, FPS, GRAPH, RUST
from narration import SECTIONS
K.HERE = HERE + 'sketch/'                 # this video's drawings
PURPLE = np.array([112, 24, 84], np.float32)   # the dye. Nick, Dec 9: in this video purple replaces rust everywhere
WASH = np.array([132, 44, 122], np.float32)    # purple colouring laid under the pencil lines
RUST = PURPLE
GAP = 1.5

# ---- narration timing: clip offsets on the global clock
CLIPS = ['s1', 's2', 's3', 's4', 's5', 'cta', 's6', 's7']
SEC = {k: json.load(open(HERE + f'audio/full/{k}.json')) for k in CLIPS}
DUR = {k: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', HERE + f'audio/full/{k}.mp3'])) for k in CLIPS}
OFF = {}; _t = 0.0
for k in CLIPS:
    OFF[k] = _t; _t += DUR[k] + (1.0 if k in ('s5', 'cta') else GAP)
S7END = OFF['s7'] + DUR['s7']
ENDPAGE = S7END + 3.0                    # silent end card (room for YouTube end-screen tiles on the right)
END = ENDPAGE + 12.0


def q(sec, phrase, nth=0):
    k = sec if isinstance(sec, str) else f's{sec}'
    t = SEC[k]['text']; i = -1
    for _ in range(nth + 1):
        i = t.index(phrase, i + 1)
    return OFF[k] + SEC[k]['starts'][i]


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

    def tx(self, s, t, x, y, size=64, col=GRAPH, dur=0.6):
        while True:                                   # never run off the right edge of the page
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if x + e.w <= 1850 or size <= 34: break
            size -= 2
        self.E.append(e); return e

    def line(self, pts, t, dur=0.35, col=RUST, width=7, seed=0, arrow=False):
        self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i * 7, arrow))

    def under(self, e, t, col=RUST, pad=0):
        self.line([(e.x - self.x0 + 8, e.y + e.h - 6 + pad), (e.x - self.x0 + e.w - 12, e.y + e.h - 14 + pad)], t, 0.35, col)

    def ring(self, x, y, r, t):
        self.line(circle(x, y, r), t, 0.5)


def build():
    import pages
    pages.build(sys.modules[__name__])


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
    ins += ['-stream_loop', '1', '-i', HERE + 'audio/full/music.mp3']
    filt.append(f'[{n}:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=2,afade=t=out:st={END - 5:.2f}:d=5[m]')
    filt.append(''.join(f'[v{i}]' for i in range(n)) + f'[m]amix=inputs={n + 1}:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(filt), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)


def render(n=2):
    parts = [HERE + f'_part{i}.mp4' for i in range(n)]
    ps = [subprocess.Popen([sys.executable, __file__, 'part', str(i), str(n), parts[i]]) for i in range(n)]
    for p in ps: p.wait()
    open(HERE + '_list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    audio(HERE + '_a.m4a')
    out = HERE + 'Purple full v2.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '_list.txt', '-i', HERE + '_a.m4a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
    for p in parts + [HERE + '_list.txt', HERE + '_a.m4a']: os.remove(p)
    print('wrote', out, round(END, 1), 's')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sheet': sheet([float(x) for x in sys.argv[2:]])
    elif cmd == 'part': part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'render': render()
