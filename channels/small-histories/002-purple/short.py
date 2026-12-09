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
# which Short: python3 short.py <beach|smell|perkin> [times...]
SHORTS = {'beach': ('s1', None, 'Nouira runs', 'Purple short v2.mp4'),
          'smell': ('s3', 'To dye one robe', 'At the city of Sidon', 'Purple short 2 smell.mp4'),
          'perkin': ('s6', 'London, 1856', 'Within a few years', 'Purple short 3 perkin.mp4')}
NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in SHORTS else 'beach'
SEC, START, STOP, OUT = SHORTS[NAME]
S = json.load(open(HERE + f'audio/full/{SEC}.json'))
T0 = max(0.0, S['starts'][S['text'].index(START)] - 0.15) if START else 0.0
q = lambda ph: S['starts'][S['text'].index(ph)] - T0
VO_END = q(STOP) - 0.3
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


def build_beach():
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


def card(a, b):
    p = Page(VO_END + 0.3); p.sk('stain', 290, 260, 500, col=PU)
    p.tx(a, VO_END + 0.5, 110, 840, 110); p.tx(b, VO_END + 0.9, 110, 990, 110, PU)
    p.tx('the full story is on our channel', VO_END + 1.5, 110, 1220, 54)
    e = p.tx('History Smalls', VO_END + 1.9, 110, 1330, 120); p.under(e, VO_END + 2.6)


def build_smell():
    R = PU
    p = Page(0); p.sk('traps', 0, 230, 1080, t=0.3)
    p.tx('how Rome made purple dye', 0.2, 110, 90, 60, R)
    p.tx('to dye one robe:', q('To dye one robe') + 0.1, 110, 1080, 96)
    p.tx('hundreds of thousands', q('by the hundreds'), 110, 1240, 76, R); p.tx('of snails', q('by the hundreds') + 0.6, 110, 1340, 76, R)
    p.tx('caught in baited traps', q('Caught in'), 110, 1500, 62)
    p = Page(q('Cracked open')); p.sk('cracking', 30, 230, 1020)
    p.tx('cracked open', q('Cracked open') + 0.1, 110, 1060, 104); p.tx('one at a time', q('one at a time'), 110, 1210, 104, R)
    p.tx('for a gland the size of a pea', q('for a gland'), 110, 1420, 58)
    p = Page(q('Then came the vats')); p.sk('pliny', 40, 220, 1000)
    p.tx('then came the vats', q('Then came the vats') + 0.1, 110, 1040, 72); p.tx('Pliny', q('Pliny'), 110, 1150, 170)
    p.tx('the only real description we have', q('left the only'), 110, 1420, 52)
    p = Page(q('Salt the glands')); p.sk('vat', 0, 230, 1080)
    p.tx('1. salt: 3 days', q('Salt the glands'), 110, 1080, 88); p.tx('2. simmer, slowly', q('Then simmer'), 110, 1230, 80)
    p.tx('in a lead pot', q('in a lead pot'), 150, 1350, 66); p.tx('about 10 more days', q('for about ten'), 150, 1450, 72, R)
    p = Page(q('Dip a clean fleece')); p.skw('fleece', 40, 220, 1000, q('to test the color'))
    p.tx('test the color', q('to test the color'), 110, 1060, 104, R); p.tx('Not right?', q('Not right?'), 110, 1260, 104); p.tx('Keep going.', q('Keep going'), 110, 1410, 104, R)
    p = Page(q('Ten days of simmering')); p.sk('vat', 0, 230, 1080)
    p.tx('10 days simmering', q('Ten days of simmering') + 0.1, 110, 1080, 88); p.tx('after 3 days sitting', q('that had already'), 110, 1230, 80, R)
    p = Page(q('If you have ever')); p.sk('fish', 40, 230, 1000)
    p.tx('fish left out in the sun?', q('fish left out'), 110, 1060, 68); p.tx('only the beginning', q('you have the beginning'), 110, 1200, 92, R)
    p = Page(q('The smell was famous')); p.sk('strabo', 60, 200, 960)
    p.tx('the smell was famous', q('The smell was famous') + 0.1, 110, 1000, 76, R); p.tx('Strabo', q('Strabo'), 110, 1120, 150)
    p.tx('Greek geographer', q('Strabo') + 0.5, 120, 1330, 56)
    p.tx('the dye works made Tyre', q('made Tyre'), 110, 1470, 60); p.tx('an unpleasant place to live', q('an unpleasant'), 110, 1560, 60, R)
    card('So why did the', 'rich pay for it?')


def build_perkin():
    R = PU
    p = Page(0); p.sk('london', 0, 230, 1080, t=0.3)
    p.tx('London, 1856', 0.2, 110, 1100, 124); p.tx('Easter vacation', q('Easter'), 120, 1290, 72, R)
    p = Page(q('An eighteen')); p.sk('perkin', 0, 230, 1080)
    p.tx('18 years old', q('An eighteen') + 0.1, 110, 1080, 96); p.tx('William Perkin', q('William Perkin'), 110, 1230, 104, R)
    p.tx('a chemistry student', q('chemistry student'), 110, 1400, 60)
    p.tx("a lab on the top floor of his parents' house", q('in a laboratory'), 110, 1500, 50)
    p = Page(q('He is trying')); p.sk('gasworks', 0, 230, 1080)
    p.tx('trying to make medicine', q('He is trying') + 0.2, 110, 1070, 64); p.tx('quinine, for malaria', q('Quinine'), 110, 1170, 64)
    p.tx('out of coal tar', q('out of coal tar'), 110, 1310, 116, R); p.tx('black waste from the gasworks', q('the black waste'), 110, 1510, 56)
    p = Page(q('It does not work')); p.skw('flask', 140, 170, 800, q('turns purple') - 0.4)
    p.tx('It does not work.', q('It does not work') + 0.1, 110, 1020, 84); p.tx('a dark sludge', q('a dark sludge'), 110, 1160, 72)
    p.tx('he cleans it out with alcohol', q('He goes to clean'), 110, 1280, 56)
    p.tx('it turns purple', q('turns purple') - 0.4, 110, 1420, 124, R)
    p = Page(q('He dips a piece')); p.skw('silk', 40, 220, 1000, q('The color holds'))
    p.tx('a piece of silk', q('a piece of silk'), 110, 1040, 72); p.tx('the color holds', q('The color holds'), 110, 1170, 112, R)
    p.tx('survives washing', q('It survives washing'), 110, 1370, 72); p.tx('survives sunlight', q('It survives sunlight'), 110, 1480, 72)
    p = Page(q('Perkin has just')); p.sk('stain', 240, 140, 600, col=PU)
    p.tx('the first factory-made dye', q('the first factory'), 110, 800, 62)
    p.tx('by mistake', q('by mistake'), 110, 920, 110, R); p.tx('out of garbage', q('out of garbage'), 110, 1080, 110)
    p.tx('his first name for it:', q('His first name'), 110, 1300, 58); p.tx('Tyrian purple', q('Tyrian purple'), 110, 1400, 130, R)
    card('Why name it after', 'a dead color?')


def build(): globals()['build_' + NAME]()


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
