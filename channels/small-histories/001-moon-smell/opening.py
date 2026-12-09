"""Small Histories 001, opening (about 90 s). Every scene is cut to the narration's word timings (audio/chars.json)
so the picture shows what the voice is saying at that moment (RULES 14, 16)."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '../../style-test')
from frames import F, tracked, W, H, SEPIA, CREAM, TEAL

FPS = 30
C = json.load(open(HERE + 'audio/chars.json')); TXT, ST = C['text'], C['starts']
RUST = (150, 70, 40)


def tw(phrase, nth=0):
    i = -1
    for _ in range(nth + 1): i = TXT.index(phrase, i + 1)
    return ST[i]


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def plate(name):
    im = Image.open(HERE + 'raw/' + name + '.png').convert('RGB')
    s = max(W / im.width, H / im.height) * 1.5               # keep 1.5x so pushes stay sharp
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W * 3 // 2) // 2, (im.height - H * 3 // 2) // 2
    return im.crop((x, y, x + W * 3 // 2, y + H * 3 // 2))


class Cam:
    """camera on a 1.5x plate; positions are given in 1920x1080 plate coordinates"""
    def __init__(self, im, z, cx, cy):
        k = im.width / W
        z = max(z, 1.0); w, h = W / z, H / z
        self.x0 = min(max(cx - w / 2, 0), W - w); self.y0 = min(max(cy - h / 2, 0), H - h); self.z = z
        self.frame = im.resize((W, H), Image.BICUBIC, box=(self.x0 * k, self.y0 * k, min((self.x0 + w) * k, im.width), min((self.y0 + h) * k, im.height))).convert('RGBA')

    def pt(self, x, y):
        return ((x - self.x0) * self.z, (y - self.y0) * self.z)


def fade(layer, a):
    if a >= 1: return layer
    if a <= 0: return Image.new('RGBA', layer.size, (0, 0, 0, 0))
    l = layer.copy(); l.putalpha(l.split()[3].point(lambda v: int(v * a))); return l


def card(lines, w=None, pad=26):
    """specimen label card. lines: [(text, font, colour, tracked?)]"""
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    ws = [tmp.textlength(t, font=f) * (1.0 if not tr else 1.0) + (tr * f.size * (len(t) - 1) if tr else 0) for t, f, c, tr in lines]
    w = w or int(max(ws) + pad * 2 + 20)
    h = int(sum(f.size * 1.35 for _, f, _, _ in lines) + pad * 2)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=CREAM + (250,), outline=SEPIA, width=3); d.rectangle((9, 9, w - 10, h - 10), outline=SEPIA, width=1)
    y = pad + 4
    for t, f, c, tr in lines:
        if tr: tracked(d, (w / 2, y + f.size * 0.95), t, f, c, tr, anchor='m')
        else: d.text((w / 2, y + f.size * 0.6), t, font=f, fill=c, anchor='mm')
        y += f.size * 1.35
    return im


def put(fr, layer, xy, a=1.0, rise=0):
    fr.alpha_composite(fade(layer, a), (round(xy[0]), round(xy[1] + rise * (1 - ease(a)))))


def ring(fr, p, r, t, col=RUST):
    d = ImageDraw.Draw(fr)
    k = ease(t / 0.5)
    rr = r * (1.6 - 0.6 * k)
    d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=col + (int(255 * k),), width=5)
    pulse = (t % 1.4) / 1.4
    r2 = r * (1 + 0.7 * pulse)
    d.ellipse((p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2), outline=col + (int(150 * (1 - pulse) * k),), width=3)


def leader(fr, p, q, a):
    ImageDraw.Draw(fr).line([p, (p[0] + (q[0] - p[0]) * ease(a), p[1] + (q[1] - p[1]) * ease(a))], fill=SEPIA + (255,), width=2)


def wisps(fr, origin, t, strength=1.0, n=5, height=460, seed=0):
    """engraved smell lines curling upward; strength 0..1 fades them"""
    if strength <= 0: return
    lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(seed)
    for i in range(n):
        ox = origin[0] + (i - (n - 1) / 2) * 46 + rng.uniform(-8, 8); ph = rng.uniform(0, 6.28); amp = rng.uniform(22, 38)
        grow = min(1.0, max(0.0, (t - i * 0.12) / 1.1))
        pts = []
        for s in np.linspace(0, grow, 60):
            y = origin[1] - s * height
            x = ox + amp * math.sin(s * 7 + ph + t * 1.3) * (0.3 + s)
            pts.append((x, y))
        if len(pts) > 2:
            for j in range(len(pts) - 1):
                a = int(235 * strength * (1 - j / 60) ** 0.7)
                d.line([pts[j], pts[j + 1]], fill=RUST + (a,), width=6)
    fr.alpha_composite(lay)


def motes(fr, box, t, n=70, seed=3):
    d = ImageDraw.Draw(fr); rng = np.random.default_rng(seed)
    for i in range(n):
        x0, y0 = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]); sp = rng.uniform(8, 26); r = rng.uniform(1.2, 3.2); ph = rng.uniform(0, 6.28)
        y = box[3] - ((box[3] - y0 + sp * t) % (box[3] - box[1])); x = x0 + 10 * math.sin(t * 0.8 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(70, 66, 62, int(rng.uniform(70, 170))))


def typed(s, t0, t1, t):
    if t <= t0: return ''
    return s[:max(1, int(len(s) * min(1, (t - t0) / max(t1 - t0, 0.01))))]


IT = lambda s: F('IMFellEnglish-Italic.ttf', s)
RM = lambda s: F('IMFellEnglish.ttf', s)

# ------------------------------------------------------------------ timings from the narration
T = dict(valley=tw('Two men'), littrow=tw('Taurus'), schmitt=tw('One of them'), geologist=tw('geologist'), cabin=tw('Seven hours'), closet=tw('lander the size'),
         hatch=tw('He seals'), air=tw('The cabin fills'), helmet=tw('He takes off'), nose=tw('And within'), voice=tw('His voice'), houston=tw('Down in Houston'),
         hay=tw('Jack Schmitt has'), onmoon=tw('On the Moon'), carried=tw('Something he carried'), powder=tw('A fine grey'), smell=tw('And it has a smell'),
         first=tw("He isn't"), crews=tw('The crews'), sniffs=tw('Schmitt sniffs'), quote=tw('Smells like gunpowder'), gun=tw('Gunpowder.'), noair=tw('In a place'),
         nofire=tw('no fire'), burned=tw('where nothing'), strange=tw('And here is'), today=tw('Today'), vault=tw('sit in a vault'), open=tw('Open a container'),
         nothing=tw('it smells like nothing'), q1=tw('So what'), q2=tw('Where did'), q3=tw('And what was'))
END_VO = ST[-1] + 0.5
TITLE = END_VO + 0.9
TOTAL = TITLE + 5.2
P = {}


def scene_date(t):
    c = Cam(P['moon'], 1.25 + 0.05 * t / 3.6, 960, 600); fr = c.frame
    fr.alpha_composite(Image.new('RGBA', (W, H), CREAM + (150,)))
    d = ImageDraw.Draw(fr)
    s = typed('December 11th, 1972', 0.15, 2.3, t)
    d.text((W / 2, 520), s, font=IT(150), fill=SEPIA, anchor='mm')
    if t > 2.5: d.line((W / 2 - 300 * ease((t - 2.5) / 0.5), 630, W / 2 + 300 * ease((t - 2.5) / 0.5), 630), fill=SEPIA, width=3)
    return fr


def scene_valley(t0):
    def f(t):
        g = t + t0
        c = Cam(P['valley'], 1.0 + 0.55 * ease(t / 8.2), 965, 583); fr = c.frame
        p = c.pt(965, 583)
        if g > T['littrow'] - 0.5: ring(fr, p, 46 * c.z ** 0.5, g - (T['littrow'] - 0.5))
        if g > T['littrow']:
            a = (g - T['littrow']) / 0.5; q = (p[0] + 190, p[1] - 210); leader(fr, (p[0] + 34, p[1] - 34), q, a)
            put(fr, card([('Fig. 1', IT(40), SEPIA, 0), ('The valley of Taurus-Littrow', RM(44), SEPIA, 0), ('APOLLO 17 LANDING SITE', RM(24), TEAL, 0.25)]), (q[0] - 20, q[1] - 190), a, 12)
        if g > T['geologist'] - 0.3:
            a = (g - T['geologist'] + 0.3) / 0.5
            put(fr, card([('Harrison “Jack” Schmitt', RM(46), SEPIA, 0), ('GEOLOGIST', RM(24), TEAL, 0.3)]), (150, 800), a, 12)
        return fr
    return f


def gauge(fr, xy, k, a):
    lay = Image.new('RGBA', (360, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, 359, 299), fill=CREAM + (250,), outline=SEPIA, width=3)
    d.arc((50, 60, 310, 320), 200, 340, fill=SEPIA, width=4)
    for i in range(9):
        an = math.radians(200 + 140 * i / 8); d.line((180 + 118 * math.cos(an), 190 + 118 * math.sin(an), 180 + 132 * math.cos(an), 190 + 132 * math.sin(an)), fill=SEPIA, width=3)
    an = math.radians(200 + 140 * k)
    d.line((180, 190, 180 + 110 * math.cos(an), 190 + 110 * math.sin(an)), fill=RUST, width=6); d.ellipse((170, 180, 190, 200), fill=SEPIA)
    tracked(d, (180, 46), 'CABIN AIR', RM(26), SEPIA, 0.25, anchor='m')
    d.text((180, 250), 'from vacuum to breathable', font=IT(30), fill=SEPIA, anchor='mm')
    put(fr, lay, xy, a, 12)


def scene_cabin(t0):
    def f(t):
        g = t + t0
        c = Cam(P['cabin'], 1.05 + 0.5 * ease(t / 9.5), 960, 600 + 60 * ease(t / 9.5)); fr = c.frame
        if g > T['closet']:
            a = (g - T['closet']) / 0.5
            put(fr, card([('Fig. 2', IT(40), SEPIA, 0), ('The lander’s cabin', RM(44), SEPIA, 0), ('TWO MEN, STANDING ROOM ONLY', RM(22), TEAL, 0.22)]), (120, 150), a, 12)
        if T['hatch'] - 0.2 < g < T['air'] + 0.4: ring(fr, c.pt(960, 800), 86 * c.z, g - T['hatch'] + 0.2)
        if g > T['air'] - 0.2:
            gauge(fr, (1440, 640), ease((g - T['air']) / 1.8), (g - T['air'] + 0.2) / 0.4)
        return fr
    return f


def wave_line(fr, box, t, a, thick):
    d = ImageDraw.Draw(fr); x0, y0, x1, y1 = box; mid = (y0 + y1) / 2; pts = []
    for x in range(int(x0), int(x1), 6):
        u = (x - x0) / (x1 - x0); env = math.sin(math.pi * u) ** 1.5
        mod = 0.45 + 0.55 * abs(math.sin(u * 9 + t * 5)) * abs(math.sin(u * 23 - t * 7))
        wob = math.sin(u * (26 if thick else 60) + t * 11)
        pts.append((x, mid + (y1 - y0) / 2 * env * mod * wob))
    d.line(pts, fill=RUST + (int(255 * a),), width=4)


def scene_helmet(t0):
    def f(t):
        g = t + t0
        c = Cam(P['helmet'], 1.0 + 0.35 * ease(t / 15.8), 1090, 520 - 60 * ease(t / 6)); fr = c.frame
        d = ImageDraw.Draw(fr)
        if T['nose'] < g < T['hay']:
            a = min(1, (g - T['nose']) / 0.4) * min(1, (T['hay'] - g) / 0.3)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((100, 170), 'Within minutes', font=IT(84), fill=SEPIA, anchor='lm')
            put(fr, lay, (0, 0), a)
        if T['voice'] - 0.2 < g < T['hay']:
            a = min(1, (g - T['voice'] + 0.2) / 0.4) * min(1, (T['hay'] - g) / 0.3)
            lay = Image.new('RGBA', (640, 250), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.rectangle((0, 0, 639, 249), fill=CREAM + (250,), outline=SEPIA, width=3)
            tracked(dd, (320, 48), 'CHALLENGER  TO  HOUSTON', RM(26), SEPIA, 0.22, anchor='m')
            wave_line(lay, (40, 80, 600, 190), g, 1.0, True)
            dd.text((320, 216), 'a congested voice on the radio', font=IT(30), fill=SEPIA, anchor='mm')
            put(fr, lay, (100, 420), a, 12)
        if g > T['hay']:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.rectangle((0, 380, 820, 700), fill=CREAM + (235,))
            dd.text((110, 470), 'Hay fever.', font=IT(140), fill=SEPIA, anchor='lm')
            if g > T['onmoon']: dd.text((114, 610), 'On the Moon.', font=IT(100), fill=RUST, anchor='lm')
            put(fr, lay, (0, 0), (g - T['hay']) / 0.25)
        return fr
    return f


def scene_dust(t0):
    def f(t):
        g = t + t0
        c = Cam(P['moon'], 1.7 + 0.5 * ease(t / 8.6), 700, 860); fr = c.frame
        tip = c.pt(845, 905)
        motes(fr, (tip[0] - 420, tip[1] - 620, tip[0] + 420, tip[1] + 40), g)
        if g > T['powder']:
            a = (g - T['powder']) / 0.4
            put(fr, card([('Fig. 3', IT(40), SEPIA, 0), ('A fine grey powder', RM(46), SEPIA, 0)]), (130, 720), a, 12)
        if g > T['smell']: wisps(fr, (tip[0], tip[1] - 30), g - T['smell'], 1.0, seed=2)
        return fr
    return f


def scene_crews(t0):
    def f(t):
        g = t + t0
        c = Cam(P['moon'], 1.25 + 0.2 * ease(t / 7.5), 1160, 760); fr = c.frame
        wisps(fr, c.pt(1225, 800), g - T['smell'], 0.7, seed=5)
        for i, (name, date) in enumerate([('Apollo 16', 'APRIL 1972'), ('Apollo 17', 'DECEMBER 1972')]):
            ts = T['crews'] + 0.2 + i * 1.3
            if g > ts: put(fr, card([(name, RM(50), SEPIA, 0), (date, RM(24), TEAL, 0.25), ('“gunpowder”', IT(40), RUST, 0)], w=420), (130, 330 + i * 260), (g - ts) / 0.4, 12)
        return fr
    return f


def scene_quote(t0):
    q = 'Smells like gunpowder, just like the boys said.'
    def f(t):
        g = t + t0
        c = Cam(P['helmet'], 1.5, 300, 300); fr = c.frame                         # quiet paper corner of the plate
        fr.alpha_composite(Image.new('RGBA', (W, H), CREAM + (140,)))
        d = ImageDraw.Draw(fr)
        d.rectangle((200, 240, W - 200, 840), outline=SEPIA, width=4); d.rectangle((216, 256, W - 216, 824), outline=SEPIA, width=1)
        tracked(d, (W / 2, 340), 'APOLLO 17  ·  INSIDE THE LANDER', RM(34), TEAL, 0.25, anchor='m')
        d.text((300, 450), 'SCHMITT:', font=F('CourierPrime.ttf', 44), fill=RUST, anchor='lm')
        s = typed(q, T['quote'], T['gun'] - 0.5, g)
        words, line, y = s.split(' '), '', 540
        fq = IT(86)
        for wd in words:
            if d.textlength(line + wd, font=fq) > W - 620: d.text((300, y), line, font=fq, fill=SEPIA, anchor='lm'); line, y = '', y + 110
            line += wd + ' '
        d.text((300, y), line, font=fq, fill=SEPIA, anchor='lm')
        return fr
    return f


def scene_gun(t0):
    def f(t):
        g = t + t0
        c = Cam(P['powder'], 1.15 + 0.25 * ease(t / 7), 720 + 420 * ease(t / 6.5), 560); fr = c.frame
        d = ImageDraw.Draw(fr)
        if g > T['gun']:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W / 2, 190), 'Gunpowder.', font=IT(170), fill=SEPIA, anchor='mm')
            put(fr, lay, (0, 0), (g - T['gun']) / 0.2)
        for i, (k, s) in enumerate([('noair', 'No air'), ('nofire', 'No fire'), ('burned', 'Nothing has ever burned')]):
            if g > T[k]:
                a = (g - T[k]) / 0.3
                lay = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
                x = 360 + i * 420 if i < 2 else 1160
                wdt = dd.textlength(s, font=RM(54))
                dd.text((x, 60), s, font=RM(54), fill=RUST, anchor='lm'); dd.line((x, 96, x + wdt * ease(a), 96), fill=RUST, width=4)
                put(fr, lay, (0, 880), a)
        return fr
    return f


def scene_vault(t0):
    def f(t):
        g = t + t0
        c = Cam(P['vault'], 1.0 + 0.45 * ease(t / 11.8), 820, 560); fr = c.frame
        if g > T['vault'] - 2.2:
            a = (g - T['vault'] + 2.2) / 0.5
            put(fr, card([('Fig. 4', IT(40), SEPIA, 0), ('The lunar sample vault', RM(46), SEPIA, 0), ('HOUSTON, TEXAS  ·  TODAY', RM(24), TEAL, 0.25)]), (1230, 120), a, 12)
        p = c.pt(700, 600)
        if g > T['open']:
            k = max(0.0, 1 - max(0, g - T['nothing']) / 1.2)          # the smell lines appear... and die away
            wisps(fr, p, g - T['open'], k, seed=8)
        if g > T['nothing'] + 0.9:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.rectangle((0, 820, W, 1000), fill=CREAM + (240,)); dd.text((W / 2, 910), 'Nothing at all.', font=IT(120), fill=RUST, anchor='mm')
            put(fr, lay, (0, 0), (g - T['nothing'] - 0.9) / 0.3)
        return fr
    return f


def scene_questions(t0):
    qs = [('q1', 'What did those men smell?'), ('q2', 'Where did the smell go?'), ('q3', 'And what was it doing to them?')]
    def f(t):
        g = t + t0
        c = Cam(P['moon'], 1.3 + 0.12 * ease(t / 9), 960, 620); fr = c.frame
        fr.alpha_composite(Image.new('RGBA', (W, H), CREAM + (170,)))
        d = ImageDraw.Draw(fr)
        for i, (k, s) in enumerate(qs):
            if g > T[k]:
                lay = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
                dd.text((300, 80), f'{i + 1}.', font=RM(70), fill=TEAL, anchor='rm'); dd.text((340, 80), s, font=IT(96), fill=SEPIA, anchor='lm')
                put(fr, lay, (0, 300 + i * 180), (g - T[k]) / 0.35, 14)
        return fr
    return f


def scene_title(t0):
    def f(t):
        c = Cam(P['moon'], 1.0 + 0.04 * t / 5, 960, 560); fr = c.frame
        k = ease(t / 0.6)
        band = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(band)
        d.rectangle((0, 0, W, 296), fill=CREAM + (250,)); d.line((0, 296, W, 296), fill=SEPIA, width=3)
        fr.alpha_composite(band, (0, round(-300 * (1 - k))))
        lay = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        tracked(d, (W / 2, 66), 'PLATE  No. 001', RM(40), SEPIA, 0.25, anchor='m')
        d.text((W / 2, 150), 'The Moon Smells Like Gunpowder', font=IT(104), fill=SEPIA, anchor='mm')
        d.text((W / 2, 244), 'Nobody knows why.', font=IT(60), fill=RUST, anchor='mm')
        put(fr, lay, (0, 0), (t - 0.6) / 0.6)
        return fr
    return f


def timeline():
    cuts = [(0.0, scene_date), (T['valley'] - 0.25, scene_valley), (T['cabin'] - 0.25, scene_cabin), (T['helmet'] - 0.2, scene_helmet), (T['carried'] - 0.25, scene_dust),
            (T['first'] - 0.2, scene_crews), (T['sniffs'] - 0.2, scene_quote), (T['gun'] - 0.15, scene_gun), (T['strange'] - 0.2, scene_vault),
            (T['q1'] - 0.3, scene_questions), (TITLE, scene_title)]
    out = []
    for i, (t0, mk) in enumerate(cuts):
        out.append((t0, cuts[i + 1][0] if i + 1 < len(cuts) else TOTAL, scene_date if mk is scene_date else mk(t0)))
    return out


def render(times=None):
    for n in ('moon', 'valley', 'cabin', 'helmet', 'powder', 'vault'): P[n] = plate(n)
    tl = timeline()
    rng = np.random.default_rng(1)
    grains = [np.array(Image.fromarray((rng.normal(0, 5, (H // 2, W // 2)) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.int16)[..., None] - 128 for _ in range(3)]
    XF = 0.4

    def frame(g):
        for i, (a, b, fn) in enumerate(tl):
            if a <= g < b:
                fr = fn(g - a)
                if i > 0 and g - a < XF:                       # dissolve from the previous scene
                    pa, pb, pf = tl[i - 1]
                    fr = Image.blend(pf(g - pa), fr, ease((g - a) / XF))
                return fr
        return tl[-1][2](g - tl[-1][0])
    if times:
        row = Image.new('RGB', (480 * len(times), 270))
        for i, g in enumerate(times): row.paste(frame(g).convert('RGB').resize((480, 270), Image.LANCZOS), (i * 480, 0))
        return row
    tmp = HERE + '_v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18',
                          '-preset', 'medium', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for f in range(n):
        a = np.array(frame(f / FPS).convert('RGB')).astype(np.int16) + grains[(f // 3) % 3]
        if f > n - 20: a = a * ((n - f) / 20)
        p.stdin.write(a.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    out = HERE + 'moon-opening-v1.mp4'
    filt = (f"[1:a]adelay=300|300,volume=1.0[vo];[2:a]volume=0.16,afade=t=in:d=2,afade=t=out:st={TOTAL - 3:.2f}:d=3[m];"
            f"[vo][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', HERE + 'audio/vo.mp3', '-i', HERE + 'audio/music.mp3', '-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.2f}', out], check=True)
    os.remove(tmp); print('wrote', out, round(TOTAL, 1))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1:]]
        rows = [render(ts[i:i + 4]) for i in range(0, len(ts), 4)] if False else None
        for n in ('moon', 'valley', 'cabin', 'helmet', 'powder', 'vault'): P[n] = plate(n)
        sheet = Image.new('RGB', (480 * 4, 270 * math.ceil(len(ts) / 4)))
        for i in range(0, len(ts), 4): sheet.paste(render(ts[i:i + 4]), (0, 270 * (i // 4)))
        sheet.save('/tmp/open.png')
    else:
        render()
