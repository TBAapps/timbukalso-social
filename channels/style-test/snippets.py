"""4.5 s silent motion tests, one per channel. Stills move by slow camera pushes; type and devices build in."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from frames import F, load, tracked, HERE, OUT, W, H, INK, OX, SEPIA, CREAM, TEAL, CHAR, ORANGE, OFF

FPS, N = 30, 135


def ease(t):
    t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3


def fit(d, s, name, width, start, wght=None):
    size = start
    while d.textlength(s, font=F(name, size, wght)) > width: size -= 2
    return F(name, size, wght)


def zoom(im, z, cx, cy):
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def grains(amount):
    out = []
    for seed in (1, 2, 3):
        n = np.random.default_rng(seed).normal(0, amount, (H // 2, W // 2))
        out.append(np.array(Image.fromarray((n + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.int16)[..., None] - 128)
    return out


def encode(name, gen, amount):
    g = grains(amount)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT + name], stdin=subprocess.PIPE)
    for f in range(N):
        a = np.array(gen(f).convert('RGB')).astype(np.int16) + g[(f // 3) % 3]
        p.stdin.write(a.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(name)


def fade(layer, a):
    if a >= 1: return layer
    l = layer.copy(); l.putalpha(l.split()[3].point(lambda v: int(v * a))); return l


# ---------------------------------------------------------------- Stoicism: Charlie Munger at 31
def stoic():
    src = load('munger')
    src = zoom(src, 1.08, 960, 540)                          # trim the deckle edge
    tmp = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(tmp)
    lines = [('CHARLIE', INK), ('MUNGER', INK), ('AT 31', OX)]
    f1 = fit(d, 'CHARLIE', 'Cinzel.ttf', 370, 120, 800)
    lays = []
    for i, (s, col) in enumerate(lines):
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(l).text((150, 400 + i * (f1.size + 22)), s, font=f1, fill=col, anchor='lm'); lays.append(l)
    cap = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tracked(ImageDraw.Draw(cap), (152, 400 + 3 * (f1.size + 22) + 10), 'PASADENA  ·  1955', F('Cinzel.ttf', 30, 600), INK, 0.2)
    top, bot = 400 - f1.size * 0.62, 400 + 2 * (f1.size + 22) + f1.size * 0.62

    def gen(f):
        fr = zoom(src, 1 + 0.05 * f / N, 1180, 560).convert('RGBA')
        d = ImageDraw.Draw(fr)
        k = ease((f - 8) / 20)
        if k > 0: d.rectangle((104, top, 124, top + (bot - top) * k), fill=OX + (255,))   # the oxblood rule draws down
        for i, l in enumerate(lays):
            t0 = 26 + i * 14
            if f >= t0: fr.alpha_composite(fade(l, min(1, (f - t0 + 1) / 3)), (0, 6 if f - t0 < 2 else 0))   # pressed on like a block
        if f >= 78: fr.alpha_composite(fade(cap, (f - 78) / 14))
        return fr
    encode('snippet-stoicism-munger.mp4', gen, 7)


# ---------------------------------------------------------------- Small histories: what the Moon smells like
def hist():
    src = load('moon')
    band = Image.new('RGBA', (W, 236), (0, 0, 0, 0)); d = ImageDraw.Draw(band)
    d.rectangle((0, 0, W, 232), fill=CREAM + (250,)); d.line((0, 232, W, 232), fill=SEPIA, width=3)
    plate = Image.new('RGBA', (W, 236), (0, 0, 0, 0)); tracked(ImageDraw.Draw(plate), (W / 2, 62), 'PLATE  No. 002', F('IMFellEnglish.ttf', 40), SEPIA, 0.25, anchor='m')
    title = Image.new('RGBA', (W, 236), (0, 0, 0, 0)); ImageDraw.Draw(title).text((W / 2, 150), 'What the Moon Smells Like', font=F('IMFellEnglish-Italic.ttf', 112), fill=SEPIA, anchor='mm')
    card = Image.new('RGBA', (440, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rectangle((0, 0, 439, 189), fill=CREAM + (252,), outline=SEPIA, width=3); d.rectangle((10, 10, 429, 179), outline=SEPIA, width=1)
    d.text((220, 48), 'Fig. 2', font=F('IMFellEnglish-Italic.ttf', 40), fill=SEPIA, anchor='mm')
    d.text((220, 100), 'A boot print in the dust', font=F('IMFellEnglish.ttf', 36), fill=SEPIA, anchor='mm')
    tracked(d, (220, 158), 'APOLLO, 1969–1972', F('IMFellEnglish.ttf', 22), TEAL, 0.25, anchor='m')

    def gen(f):
        fr = zoom(src, 1 + 0.045 * f / N, 960, 640).convert('RGBA')
        k = ease(f / 18)
        fr.alpha_composite(band, (0, round(-236 * (1 - k))))
        if f >= 20: fr.alpha_composite(fade(plate, (f - 20) / 10))
        if f >= 34: fr.alpha_composite(fade(title, (f - 34) / 16))
        if f >= 78: fr.alpha_composite(fade(card, (f - 78) / 12), (1440, 790 + round(14 * (1 - ease((f - 78) / 12)))))
        return fr
    encode('snippet-history-moon.mp4', gen, 5)


# ---------------------------------------------------------------- Trades: solo lawn care at $100K
def trade():
    src = load('lawn')
    bg = src.crop((0, 0, 700, 394)).resize((W, H), Image.BICUBIC)
    ill = src.crop((780, 0, W, H)).convert('RGBA')
    m = Image.new('L', ill.size, 0); ImageDraw.Draw(m).rectangle((70, 50, ill.width, ill.height - 50), fill=255); ill.putalpha(m.filter(ImageFilter.GaussianBlur(35)))
    tmp = ImageDraw.Draw(Image.new('RGBA', (W, H)))
    f1 = fit(tmp, 'SOLO LAWN CARE', 'ArchivoBlack.ttf', 720, 130)
    heads = []
    for i, (s, col) in enumerate([('SOLO LAWN CARE', CHAR), ('AT $100K', ORANGE), ('A YEAR', CHAR)]):
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(l).text((90, 300 + i * (f1.size + 26)), s, font=f1, fill=col, anchor='lm'); heads.append(l)
    by = 300 + 3 * (f1.size + 26)
    box = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rectangle((90, by - 46, 760, by + 46), fill=OFF + (255,), outline=CHAR, width=5)
    d.text((114, by), "WHAT'S ACTUALLY LEFT?", font=F('CourierPrime.ttf', 48), fill=CHAR, anchor='lm')

    def gen(f):
        fr = bg.copy().convert('RGBA')
        k = ease(f / 16); over = 26 * max(0, 1 - abs(f - 16) / 6)          # rolls in, small overshoot
        fr.alpha_composite(ill, (round(780 + 700 * (1 - k) - over), 0))
        for i, l in enumerate(heads):
            t0 = 22 + i * 12
            if f >= t0:
                s = 1.06 if f - t0 < 2 else 1.0                               # slams on
                ll = l if s == 1 else l.resize((round(W * s), round(H * s))).crop((0, round(H * (s - 1) / 2), W, round(H * (s - 1) / 2) + H))
                fr.alpha_composite(ll)
        if f >= 70: fr.alpha_composite(box.rotate(-2 if f < 73 else 0, center=(425, by)))
        return fr
    encode('snippet-trades-lawncare.mp4', gen, 9)


if __name__ == '__main__':
    stoic(); hist(); trade()
    for n in ('snippet-stoicism-munger', 'snippet-history-moon', 'snippet-trades-lawncare'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + n + '.mp4', '-vf', "select='eq(n,20)+eq(n,60)+eq(n,130)',scale=640:360,tile=3x1", '-frames:v', '1', f'/tmp/{n}.png'])
