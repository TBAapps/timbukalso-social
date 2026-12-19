"""Twistories 003 (JonBenet and the second house), full video. Engine copied from 002-two-lives/video.py (one slow move per shot aimed
at the subject, wipes/slides/fades between shots, handwritten notes on paper tags). Changed for this video:
  - shots come straight from plan.py (PLAN: chunk, cue, drawing, scene, notes, options);
  - drawings that came back with a cream margin round them are trimmed to the drawn area before use (Renderer.img);
  - the pause before section 5 (chunk s05a) is set so that it starts at exactly 9:35.0, the time Charles tells people to jump to;
  - the music loops for the whole length; render runs in parts that can be started one by one (render_part / join).
Usage:  python3 video.py check | sheet [t ...] | ends a b | part i n out | join n"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
from narration import SECTIONS
from plan import PLAN
SHOTS = [(k, c, n, no, o) for k, c, n, sc, no, o in PLAN]
W, H, FPS = 1920, 1080, 30
BOX = (1110, 330, 1850, 746)         # end card: where the drawn 'watch next' box goes (16:9, right side)
ART = HERE + 'art/'
FONT = HERE + '../../fonts/ArchitectsDaughter.ttf'  # channels/fonts
PAPER = (240, 243, 248)            # BGR of the cream paper the drawings are on (used for fades and tags)
GRAPH = (66, 62, 62)               # BGR graphite
RED = (48, 44, 196)                # BGR: the red of the string on the Twistories cork board
GAP = 0.55                         # default pause between voice chunks
TITLE = 3.4                        # title card, shown in the pause after the channel shoutout
JUMP = 575.0                       # 9:35, where section 5 (the theories) must start
PAUSE = {'s00': 1.0, 's01': 0.0,   # s01 runs straight into Charles ("the handle... but before we get"), as one sentence
         's02': TITLE + 0.9, 's03a': 0.8, 's03b': 1.2, 's04': 1.2, 's05a': 0.8, 's05b': 1.2, 's06': 1.2, 's07a': 0.8, 's07b': 1.2, 's08': 1.2, 's09': 1.4,
         's10': 0.9, 's11': 1.2, 's12': 1.2, 's13': 1.2, 's14': 1.3, 's15': 1.3}
ENDCARD = 12.3657                     # silent end card after Charles's closing lines (room for YouTube's end-screen tiles)

# ---- narration timing: where each voice chunk sits on the clock
CLIPS = [k for k, _ in SECTIONS]


def _load(k):
    raw = json.load(open(HERE + f'audio/{k}.json'))
    return {'text': ''.join(c for s in raw for c in s['characters']), 'starts': [t for s in raw for t in s['character_start_times_seconds']]}


SEC = {k: _load(k) for k in CLIPS}
DUR = {k: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', HERE + f'audio/{k}.mp3'])) for k in CLIPS}
OFF = {}; _t = 0.6
for k in CLIPS:
    if k == 's05a':                 # stretch or shrink the pauses before it so that it lands on JUMP
        d = JUMP - _t; before = CLIPS[:CLIPS.index(k)]
        assert -2.4 < d < 6.0, ('cannot pin the jump time', _t)
        for b in before[3:]: OFF[b] += d * (before.index(b) - 2) / (len(before) - 2)
        _t = JUMP
    OFF[k] = _t; _t += DUR[k] + PAUSE.get(k, GAP)
VOEND = OFF[CLIPS[-1]] + DUR[CLIPS[-1]]
ENDPAGE = VOEND + 0.8
END = ENDPAGE + ENDCARD
POS = {k: 0 for k in CLIPS}; BAD = []


def q(k, phrase):
    """time of a phrase; searched forward from the last cue found in that chunk, so cues stay in order"""
    t = SEC[k]['text']; i = t.find(phrase, POS[k])
    if i < 0:
        BAD.append((k, phrase)); i = POS[k]
    POS[k] = i
    return OFF[k] + SEC[k]['starts'][min(i, len(SEC[k]['starts']) - 1)]


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


# ---- handwritten notes on paper tags
class Tag:
    """a small paper tag with a handwritten note; the note is written on left to right at its cue"""
    def __init__(self, text, t0, size=62, red=False):
        f = ImageFont.truetype(FONT, size); tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
        lines = text.split('|'); pad = int(size * 0.45); lh = int(size * 1.28)
        tw = max(int(tmp.textlength(s, font=f)) for s in lines)
        self.w, self.h = tw + pad * 2, lh * len(lines) + pad + (14 if red else 0) + int(size * 0.25)
        ink = Image.new('L', (self.w, self.h), 0); d = ImageDraw.Draw(ink)
        for i, s in enumerate(lines): d.text((pad + (tw - int(tmp.textlength(s, font=f))) // 2, int(pad * 0.55) + i * lh), s, font=f, fill=255)
        self.ink = (np.array(ink).astype(np.float32) / 255 * 0.93)[..., None]
        self.under = None
        if red:
            u = Image.new('L', (self.w, self.h), 0); y = int(pad * 0.55) + len(lines) * lh + 4
            rng = np.random.default_rng(len(text)); pts = [(pad + x, y + rng.normal(0, 1.6) - 5 * (x / max(tw, 1))) for x in range(0, tw + 1, 12)]
            ImageDraw.Draw(u).line(pts, fill=235, width=max(5, size // 11), joint='curve')
            self.under = (np.array(u.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255)[..., None]
        plate = Image.new('L', (self.w, self.h), 0); ImageDraw.Draw(plate).rounded_rectangle((3, 3, self.w - 4, self.h - 4), radius=int(size * 0.4), fill=255)
        self.plate = (np.array(plate.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * 0.90)[..., None]
        sh = Image.new('L', (self.w + 40, self.h + 40), 0); ImageDraw.Draw(sh).rounded_rectangle((22, 26, self.w + 16, self.h + 20), radius=int(size * 0.4), fill=255)
        self.shadow = (np.array(sh.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255 * 0.22)[..., None]
        self.t0 = t0; self.t1 = t0 + min(0.7, max(0.35, len(text) * 0.03))
        self.ramp = np.linspace(0, 1, self.w, dtype=np.float32)[None, :, None]
        self.x = self.y = 0

    def draw(self, f, t, out=1.0):
        a = ease((t - self.t0 + 0.18) / 0.18) * out                    # the tag arrives just before the writing starts
        if a <= 0: return
        x, y, w, h = self.x, self.y, self.w, self.h
        reg = f[y - 20:y + h + 20, x - 20:x + w + 20].astype(np.float32)
        reg *= 1 - self.shadow * a
        r = reg[20:20 + h, 20:20 + w]
        pa = self.plate * a; r[:] = r * (1 - pa) + np.array(PAPER, np.float32) * pa
        p = (t - self.t0) / (self.t1 - self.t0)
        wa = np.clip((p * 1.06 - self.ramp) / 0.05, 0, 1) * a
        ia = self.ink * wa; r[:] = r * (1 - ia) + np.array(GRAPH, np.float32) * ia
        if self.under is not None:
            ua = self.under * np.clip(((t - self.t1) / 0.3 * 1.06 - self.ramp) / 0.05, 0, 1) * a
            r[:] = r * (1 - ua) + np.array(RED, np.float32) * ua
        f[y - 20:y + h + 20, x - 20:x + w + 20] = np.clip(reg, 0, 255).astype(np.uint8)


def place(tags, pos):
    """stack a shot's tags in a corner (bl, br, tl, tr, bc, tc) or the centre (c)"""
    m = 54; gap = 14; hs = sum(t.h for t in tags) + gap * (len(tags) - 1)
    y = m if pos[0] == 't' else (H - hs) // 2 if pos == 'c' else H - m - hs
    for t in tags:
        t.x = m if pos.endswith('l') else W - m - t.w if pos.endswith('r') else (W - t.w) // 2
        t.y = y; y += t.h + gap


# ---- shots
class Shot:
    pass


S = []


def build():
    """one Shot per line of shots.py: (chunk, cue phrase, drawing, [notes], options)"""
    for n, row in enumerate(SHOTS):
        k, cue, img, labels = row[:4]; o = row[4] if len(row) > 4 else {}
        s = Shot(); s.k, s.cue, s.img, s.o, s.n = k, cue, img, o, n
        if k == 'title': s.t = OFF['s02'] + DUR['s02'] + 0.45
        elif k == 'end': s.t = ENDPAGE
        else: s.t = max(0.0, q(k, cue) - 0.25) if n else 0.0
        s.tags = []
        labs = []
        for lab in labels:                                           # 'plain line|r:red line@cue' = two notes, the red one written at the cue
            text, _, c = lab.partition('@')
            if '|r:' in text: a1, a2 = text.split('|r:', 1); labs += [(a1, ''), ('r:' + a2, c)]
            else: labs.append((text, c))
        for j, (text, c) in enumerate(labs):
            red = text.startswith('r:'); text = text[2:] if red else text
            tt = (q(k, c) + 0.05) if c else s.t + 0.55 + 0.5 * j
            s.tags.append(Tag(text, tt, o.get('size', 68), red))
        if s.tags: place(s.tags, o.get('pos', 'bl'))
        S.append(s)
    for a, b in zip(S, S[1:]): a.end = b.t
    S[-1].end = END
    # a shot that would sit still for more than 12 seconds is cut, at the start of a sentence near its middle, to a closer view of the same drawing
    out = []
    for s in S:
        out.append(s)
        while s.k not in ('title', 'end') and s.o.get('move') != 'still' and s.end - s.t > 12 and not s.o.get('whole'):
            tx = SEC[s.k]['text']; st = SEC[s.k]['starts']
            cand = [OFF[s.k] + st[i + 2] - 0.2 for i in range(len(tx) - 2) if tx[i] in '.?!' and tx[i + 1] == ' ']
            cand = [c for c in cand if s.t + 5 <= c <= s.end - 5]
            if not cand: break
            c = min(cand, key=lambda c: abs(c - (s.t + s.end) / 2))
            n = Shot(); n.k, n.cue, n.img, n.n, n.tags = s.k, s.cue + ' (closer)', s.img, s.n, s.tags
            n.o = dict(s.o, trans='cut', part=s.o.get('part', 0) + 1); n.t, n.end = c, s.end; s.end = c
            out.append(n); s = n
    S[:] = out
    for i, s in enumerate(S):
        d = s.end - s.t; fx, fy = s.o.get('focus', (0.5, 0.47)); kind = s.o.get('move', 'in')
        zw = s.o.get('wide', 1.02)                                   # the open end of the move: almost the whole drawing
        zt = s.o.get('zoom', zw + min(0.012 * d, 0.15))              # the close end: 1.2% of the picture a second, never more than 15% in all
        wide = (0.5 + (fx - 0.5) * 0.3, 0.5 + (fy - 0.5) * 0.3, zw); tight = (fx, fy, zt)
        if s.o.get('part'):                                          # the closer view after a cut: 18% nearer, still drifting slowly the same way
            near = 1.18 if s.o['part'] % 2 else 1.02; zw += near - 1.02; zt = zw + min(0.012 * d, 0.12)
            wide = (0.5 + (fx - 0.5) * 0.6, 0.5 + (fy - 0.5) * 0.6, zw); tight = (fx, fy, zt)
        if kind == 'in': s.va, s.vb = wide, tight
        elif kind == 'out': s.va, s.vb = tight, wide
        elif kind in ('left', 'right'):                              # a slow slide across the subject at a steady size
            dx = min(0.006 * d, 0.05) * (1 if kind == 'left' else -1); z = s.o.get('zoom', 1.12)
            s.va = (fx + dx, fy, z); s.vb = (fx - dx, fy, z)
        else: s.va = s.vb = (0.5, 0.5, 1.09)                         # still (end card, title)
        s.trans = s.o.get('trans', ('wipe', 'slide', 'wipe', 'fade')[i % 4] if i else 'fade')
    for a, b in zip(S, S[1:]):                                       # a very short shot (a quick list of things) is joined by straight cuts, not wipes
        if a.end - a.t < 2.3 and a.k not in ('title', 'end'): a.trans = 'cut'; b.trans = 'cut'
    for s in S: s.lead = 0.0 if s.trans == 'cut' else 0.42


def view(s, t):
    """(centre x, centre y, zoom) of the camera on a shot's drawing at time t: one steady move from the shot's first frame to its last"""
    return lerp3(s.va, s.vb, (t - s.t + s.lead) / max(s.end - s.t + s.lead, 0.1))


def lerp3(a, b, p):
    p = min(max(p, 0.0), 1.0); return tuple(x + (y - x) * p for x, y in zip(a, b))


def trim(a):
    """cut off a cream paper margin (some drawings come back as a vignette with soft edges): only when all four corners are bare paper,
    and never more than 9% from a side; the result is cut to 16:9 round its middle"""
    h, w = a.shape[:2]; c = [a[:14, :14], a[:14, -14:], a[-14:, :14], a[-14:, -14:]]
    if not all(np.abs(x.reshape(-1, 3).mean(0) - PAPER).max() < 14 and x.std() < 9 for x in c): return a
    d = (np.abs(a.astype(np.int16) - np.array(PAPER, np.int16)).max(2) > 22)
    rows = d.mean(1); cols = d.mean(0); my = int(h * 0.09); mx = int(w * 0.09)
    def first(v, m):
        for i in range(m):
            if v[i] > 0.86: return i + 3
        return 0                                                    # no drawn edge found on this side (a figure on bare paper): leave it
    y0 = first(rows, my); y1 = h - first(rows[::-1], my); x0 = first(cols, mx); x1 = w - first(cols[::-1], mx)
    cw, ch = x1 - x0, y1 - y0
    if cw * 9 > ch * 16: nw = ch * 16 // 9; x0 += (cw - nw) // 2; x1 = x0 + nw
    else: nh = cw * 9 // 16; y0 += (ch - nh) // 2; y1 = y0 + nh
    return a[y0:y1, x0:x1]


class Renderer:
    def __init__(self, load=True):
        build(); self.cache = {}; self.load = load
        self.paper = np.full((H, W, 3), PAPER, np.uint8)
        self.rampx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]

    def img(self, name):
        if name not in self.cache:
            if len(self.cache) > 5: self.cache.pop(next(iter(self.cache)))
            p = ART + name + '.png'
            if name and os.path.exists(p):
                a = trim(cv2.imread(p, cv2.IMREAD_COLOR)); h, w = a.shape[:2]
                sc = max(2560 / w, 1440 / h) * 1.085; a = cv2.resize(a, (round(w * sc), round(h * sc)), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
                y0 = (a.shape[0] - 1440) // 2; x0 = (a.shape[1] - 2560) // 2; a = a[y0:y0 + 1440, x0:x0 + 2560]
            else: a = np.full((1440, 2560, 3), PAPER, np.uint8)
            self.cache[name] = a
        return self.cache[name]

    def shot_frame(self, s, t):
        a = self.img(s.img); cx, cy, z = view(s, t); sc = 0.75 * z
        cx = min(max(cx, 0.5 / z), 1 - 0.5 / z); cy = min(max(cy, 0.5 / z), 1 - 0.5 / z)
        M = np.float32([[sc, 0, W / 2 - sc * cx * 2560], [0, sc, H / 2 - sc * cy * 1440]])
        return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def watch_next(self, f, t):
        """end card: a 'watch next' note, then a pencil box drawn round the spot where YouTube's end-screen video tile goes (Nick, Dec 13: 'the end card needs to have space for a video to go eventually'; Dec 12:
        'I just like how the box gets drawn and grabs the eyes')"""
        if not hasattr(self, 'wn'):
            self.wn = Tag('watch next', ENDPAGE + 1.5, 64); self.wn.x = BOX[0] + (BOX[2] - BOX[0] - self.wn.w) // 2; self.wn.y = BOX[1] - self.wn.h - 26
            rng = np.random.default_rng(8); x0, y0, x1, y1 = BOX; pts = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0 - 14))):
                n = max(2, int(max(abs(bx - ax), abs(by - ay)) / 16))
                for i in range(n): pts.append((ax + (bx - ax) * i / n + rng.normal(0, 1.3), ay + (by - ay) * i / n + rng.normal(0, 1.3)))
            self.wnpts = np.array(pts, np.float32)
        self.wn.draw(f, t)
        p = (t - (ENDPAGE + 2.2)) / 1.1
        if p > 0:
            n = max(2, int(len(self.wnpts) * min(1.0, ease(p))))
            for dx, dy in ((0, 0), (1.5, 1.0)):                          # two passes, slightly apart, like a pencil gone over twice
                cv2.polylines(f, [np.round((self.wnpts[:n] + (dx, dy)) * 8).astype(np.int32)], False, GRAPH, 4, cv2.LINE_AA, 3)

    def frame(self, t):
        i = max(j for j, s in enumerate(S) if s.t - s.lead <= t) if t >= S[0].t - 0.42 else 0
        s = S[i]; tr0 = s.t - 0.42; p = (t - tr0) / 0.42
        if i and p < 1 and s.lead:                                             # in a transition from the previous shot
            o = S[i - 1]; A = self.shot_frame(o, t); B = self.shot_frame(s, t); e = ease(p)
            for tg in o.tags: tg.draw(A, t, 1 - min(1, p * 2.5))
            if s.trans == 'slide':
                x = int(W * e); f = np.empty_like(A)
                if x < W: f[:, :W - x] = A[:, x:]
                if x > 0: f[:, W - x:] = B[:, :x]
            elif s.trans == 'wipe':
                m = np.clip((e * 1.25 - self.rampx) / 0.25, 0, 1); f = (A * (1 - m) + B * m).astype(np.uint8)
            else: f = cv2.addWeighted(A, 1 - e, B, e, 0)
        else:
            f = self.shot_frame(s, t)
            for tg in s.tags: tg.draw(f, t)
            if s.k == 'end': self.watch_next(f, t)
        if t < 0.5: f = cv2.addWeighted(self.paper, 1 - t / 0.5, f, t / 0.5, 0)
        if t > END - 1.0: f = cv2.addWeighted(self.paper, 1 - max(0, END - t), f, max(0, END - t), 0)
        return f


def check():
    build()
    for s in S:
        d = s.end - s.t; flag = 'LONG' if d > 13.5 and s.k not in ('end',) else 'SHORT' if d < 2.0 else ''
        if flag: print(f'{flag:5s} {d:5.1f}s  {s.k}  {s.cue}')
    print('BAD CUES', BAD); print('s05a starts at', OFF['s05a'], '| pauses before it changed by', round(JUMP - (OFF['s04'] + DUR['s04'] + PAUSE['s04']) , 2) if 0 else '')
    need = sorted({s.img for s in S if s.img}); miss = [n for n in need if not os.path.exists(ART + n + '.png')]
    ds = [s.end - s.t for s in S[:-1]]
    print(sum(1 for s in S if s.o.get('part')), 'closer views added;', 'longest', round(max(s.end - s.t for s in S[:-1]), 1)); print(len(S), 'shots', len(need), 'drawings; missing', len(miss), miss if len(miss) < 20 else '', '| END', round(END, 1), 's =', round(END / 60, 2), 'min | average shot', round(sum(ds) / len(ds), 1), 's')


def sheet(times, out='/tmp/sheet.jpg', cols=4, tw=480):
    R = Renderer()
    if not times: times = [(s.t + s.end) / 2 for s in S]
    th = tw * 9 // 16; im = Image.new('RGB', (tw * cols, th * math.ceil(len(times) / cols)))
    for i, t in enumerate(times):
        im.paste(Image.fromarray(cv2.cvtColor(R.frame(t), cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    im.save(out, quality=88); print(len(times), 'frames ->', out)


def ends(a, b, out='/tmp/ends'):
    """first and last frame of each shot a..b-1, side by side, 3 shots to a row: what the camera does on every shot"""
    R = Renderer(); tw = 320; th = 180; idx = list(range(a, min(b, len(S)))); rows = math.ceil(len(idx) / 3)
    im = Image.new('RGB', (tw * 6 + 12, th * rows), (30, 30, 30)); d = ImageDraw.Draw(im)
    for j, i in enumerate(idx):
        s = S[i]
        for e, t in enumerate((s.t + 0.05, s.end - 0.47)):
            fr = Image.fromarray(cv2.cvtColor(R.frame(max(t, s.t + 0.02)), cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS)
            im.paste(fr, ((j % 3) * (tw * 2 + 6) + e * tw, (j // 3) * th))
        d.text(((j % 3) * (tw * 2 + 6) + 4, (j // 3) * th + 2), f"{i} {s.img} {s.o.get('move', 'in')} {s.end - s.t:.1f}s", fill=(255, 0, 0))
    im.save(f'{out}_{a}.jpg', quality=85); print(f'{out}_{a}.jpg')


def part(i, n, out):
    R = Renderer(); N = int(END * FPS); f0, f1 = N * i // n, N * (i + 1) // n
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '22', '-maxrate', '1250k', '-bufsize', '2500k',
                          '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(f0, f1): p.stdin.write(R.frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()


def audio(out):
    # the raw mix measures about -24 LUFS; YouTube plays at -14 and never turns a quiet video up, so lift it 8.5 dB into a limiter (about -15.5 LUFS; limiter at -1.9 dB so the AAC file still peaks under -1 dB)
    ins = []; filt = []; n = len(CLIPS)
    for i, k in enumerate(CLIPS):
        ins += ['-i', HERE + f'audio/{k}.mp3']; filt.append(f'[{i}:a]adelay={int(OFF[k] * 1000)}|{int(OFF[k] * 1000)}[v{i}]')
    ins += ['-stream_loop', str(int(END // 300) + 1), '-i', HERE + 'audio/music.mp3']
    filt.append(f'[{n}:a]atrim=0:{END:.2f},volume=0.12,afade=t=in:d=2,afade=t=out:st={END - 5:.2f}:d=5[m]')
    filt.append(''.join(f'[v{i}]' for i in range(n)) + f'[m]amix=inputs={n + 1}:normalize=0:duration=longest,volume=8.5dB,alimiter=limit=0.80:attack=4:release=60:level=disabled[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(filt), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)


OUT = 'Twistories 003 JonBenet And The Other Boulder Girl Case v5.mp4'


def join(n):
    parts = [HERE + f'_part{i}.mp4' for i in range(n)]
    open(HERE + '_list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    audio(HERE + '_a.m4a')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '_list.txt', '-i', HERE + '_a.m4a', '-c', 'copy', '-movflags', '+faststart', HERE + OUT], check=True)
    print('wrote', OUT, round(END, 1), 's')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sheet': sheet([float(x) for x in sys.argv[2:]])
    elif cmd == 'part': part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'join': join(int(sys.argv[2]))
    elif cmd == 'audio': audio(HERE + '_a.m4a')
    elif cmd == 'check': check()
    elif cmd == 'ends': ends(int(sys.argv[2]), int(sys.argv[3]))
