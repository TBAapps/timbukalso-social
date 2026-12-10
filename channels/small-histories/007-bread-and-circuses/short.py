"""Vertical Shorts (1080x1920) cut from the 007 long video. Each opens on a short spoken hook that names The Hunger Games
(Nick, Dec 10), then plays one or more stretches of the long video's narration, ending on the payoff.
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
# name: hook labels (shown while audio/full/hook_<name>.mp3 plays), drawing for the hook and for pages without one,
#       stretches of narration (voice chunk, first phrase, phrase where it stops), output file
SHORTS = {
 'reaping': (['the reaping', 'r:came from a Greek myth'], 'lottery_urn',
             [('a1', 'Every nine years', 'The first time, Athens pays'), ('a1', 'Then the third time', 'And as the names are pulled'), ('a3', 'When she built a country', 'And she kept the other thing')],
             'Hunger Games short 1 reaping.mp4'),
 # vines v3 (Nick, Dec 10): no separate hook; one new recording (vines_new) that never names Spartacus, then the reveal from the long video
 'vines': (None, 'spartacus',
           [('vines_new', 'Katniss Everdeen', None), ('b5', 'When Suzanne Collins', 'And look at what comes next')],
           'Hunger Games short 2 vines.mp4'),
 'panem': (['panem et circenses', 'r:you know the first word'], 'two_words',
           [('c3', 'A few generations earlier', 'It was never the name')],
           'Hunger Games short 3 panem.mp4')}
NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in SHORTS else 'reaping'
HOOK, FALLBACK, SEGS, OUT = SHORTS[NAME]
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def load(k):
    raw = json.load(open(HERE + f'audio/full/{k}.json'))
    return {'text': ''.join(c for s in raw for c in s['characters']), 'starts': [t for s in raw for t in s['character_start_times_seconds']]}
HOOKF = HERE + f'audio/full/hook_{NAME}.mp3'; HDUR = dur(HOOKF) if HOOK else 0.0
ALL = ALL + [('vines_new', 'Katniss Everdeen', 'spartacus', ['Katniss Everdeen@Katniss', 'r:was a real person@a real person']),
             ('vines_new', 'A leader has', 'joining', ['a leader@A leader', 'runaway rebels@runaway', 'r:freedom from Rome@freedom']),
             ('vines_new', 'The first Roman', 'glaber_march', ['Roman troops@Roman troops', 'cornered on Mount Vesuvius@cornered']),
             ('vines_new', 'But the rebels', 'vine_ladders', ['ladders made of vines@twist', 'down the back side@climb']),
             ('vines_new', 'and surprise', 'camp_attack', ['from behind@from behind', 'r:this is now a war@This is now'])]
PLAN = []; _t = HDUR + 0.35 if HOOK else 0.0            # (chunk data, first char, last char, audio in, audio out, place on the Short's clock)
for k, a, b in SEGS:
    S = load(k); i0 = S['text'].index(a); i1 = S['text'].index(b, i0) if b else len(S['text'])
    t0 = max(0.0, S['starts'][i0] - 0.12); t1 = S['starts'][i1] - 0.25 if b else dur(HERE + f'audio/full/{k}.mp3')
    PLAN.append((k, S, i0, i1, t0, t1, _t)); _t += t1 - t0 + 0.3
VO_END = _t - 0.3; END = VO_END + 3.6; T0 = 0.0
VOFILE = f'/tmp/vo_{NAME}.m4a'
def voice():
    ins = ['-i', HOOKF if HOOK else HERE + 'audio/full/music.mp3']; f = ['[0:a]anull[h]' if HOOK else '[0:a]atrim=0:0.05,volume=0[h]']; lab = ['[h]']
    for n, (k, S, i0, i1, t0, t1, at) in enumerate(PLAN):
        ins += ['-i', HERE + f'audio/full/{k}.mp3']
        f.append(f'[{n + 1}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={t1 - t0 - 0.06:.3f}:d=0.06,adelay={int(at * 1000)}|{int(at * 1000)}[s{n}]'); lab.append(f'[s{n}]')
    f.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0:duration=longest[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', VOFILE], check=True)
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


def wrap(s, n=20):
    if len(s) <= n: return [s]
    w = s.split(); best = None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        if best is None or max(len(a), len(b)) < max(len(best[0]), len(best[1])): best = (a, b)
    return list(best)


def build():
    """hook page, then the long video's pages that fall inside each stretch, re-laid out tall: drawing on top, labels underneath"""
    if HOOK: p = Page(0.0); p.sk(FALLBACK, 40, 300, 1000, t=0.3); y = 1130; p.tx('The Hunger Games', 0.15, 110, 120, 96, RUST)
    for j, lab in enumerate(HOOK or []):
        rust = lab.startswith('r:'); lab = lab[2:] if rust else lab
        for n, part in enumerate(wrap(lab)): p.tx(part, 0.5 + j * HDUR * 0.45 + 0.15 * n, 110, y, 124 if len(lab) <= 18 else 92, RUST if rust else GRAPH); y += 170 if len(lab) <= 18 else 128
    for k, S, I0, I1, t0, t1, at in PLAN:
        pos = 0; tm = lambda i: at + S['starts'][i] - t0
        for kk, cue, img, labels in ALL:
            if kk != k: continue
            i = S['text'].find(cue, pos)
            if i < 0: continue
            pos = i; nxt = [S['text'].find(c2, i + 1) for k2, c2, _, _ in ALL if k2 == k and S['text'].find(c2, i + 1) > i]
            if (min(nxt) if nxt else len(S['text'])) <= I0 or i >= I1: continue
            p = Page(max(at - 0.25, tm(max(i, I0)) - 0.25)); p.sk(img or FALLBACK, 40, 300, 1000)
            y = 1130; lp = i
            for j, lab in enumerate(labels):
                text, _, c = lab.partition('@'); rust = text.startswith('r:'); text = text[2:] if rust else text
                li = S['text'].find(c, lp) if c else i
                if li < 0 or li >= I1 or li < I0: continue          # only labels the narrator actually says inside this Short
                lp = li; tt = max(p.t + 0.3, tm(li) + 0.05); big = len(text) <= 16
                for n, part in enumerate(wrap(text)):
                    p.tx(part, tt + 0.15 * n, 110, y, 124 if big else 90, RUST if rust else GRAPH); y += 170 if big else 126
    if not HOOK: PAGES[0].tx('The Hunger Games', 0.15, 110, 120, 96, RUST)
    p = Page(VO_END + 0.3); p.sk('thumb', 330, 330, 420)
    p.tx('the full story', VO_END + 0.5, 110, 880, 116); p.tx('is on our channel', VO_END + 0.9, 110, 1030, 100, RUST)
    e = p.tx('History Smalls', VO_END + 1.5, 110, 1260, 124); p.under(e, VO_END + 2.2)


def render(times=None):
    voice(); build(); rng = np.random.default_rng(4); CW = W * len(PAGES) + 40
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
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', VOFILE, '-i', HERE + 'audio/full/music.mp3', '-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print('wrote', out, round(END, 1))


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:] if x not in SHORTS] or None)
