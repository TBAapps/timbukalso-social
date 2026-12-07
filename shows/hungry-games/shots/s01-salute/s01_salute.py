"""The Hungry Games, shot 1 (the hook): the three-finger salute, then the cheese-dust lick.

Every frame of Plotter is one of 7 drawings (h1..h7), each drawn as an edit of h3 so they share one page.
Registration: each drawing is shifted so its head matches h3 (phase correlation on the right half of the head,
away from the paw). No interpolation. Timing on 2s and 3s with holds; one 2-frame take on the grin.
Background is painted in code: a dark, solemn spotlight that snaps to a bright cheese-orange burst at the scratch.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, '/home/claude/timbukalso-social/tools')
import rig

S = os.path.dirname(os.path.abspath(__file__)) + '/'
A = S + '../../audio/'
FONTS = '/home/claude/timbukalso-social/tools/fonts/'
W, H, FPS = 1080, 1920, 30
OUT = S + 's01-salute-test.mp4'

NAMES = ['h1-ready', 'h2-rise', 'h3-salute', 'h4-notice', 'h5-lick1', 'h6-lick2', 'h7-grin']
K = 0.72          # drawing px -> frame px (drawing page 1536 x 2752)
DY = 80           # drop the character so the title clears his hair


def head_shift(ref, img):
    """(dy, dx) that moves img's head onto ref's head: phase correlation on the right half of the head."""
    y0, y1, x0, x1 = 600, 1300, 800, 1500
    a = ref[y0:y1, x0:x1].mean(2); b = img[y0:y1, x0:x1].mean(2)
    a = a - a.mean(); b = b - b.mean()
    R = np.fft.fft2(a) * np.conj(np.fft.fft2(b)); R /= np.abs(R) + 1e-9
    r = np.abs(np.fft.ifft2(R)); dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > r.shape[0] / 2: dy -= r.shape[0]
    if dx > r.shape[1] / 2: dx -= r.shape[1]
    return int(dy), int(dx)


def load_cels():
    raw = {n: np.array(Image.open(S + n + '.png').convert('RGB')) for n in NAMES}
    ref = raw['h3-salute']
    cels = {}
    for n in NAMES:
        rgb = raw[n]
        dy, dx = head_shift(ref, rgb)
        if abs(dy) > 60 or abs(dx) > 60: dy = dx = 0      # a bad match: trust the page
        print(f'{n}: register shift dy={dy} dx={dx}')
        a = rig.cutout_alpha(rgb)
        im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), 'RGBA')
        page = Image.new('RGBA', im.size, (0, 0, 0, 0)); page.alpha_composite(im, (dx, dy))
        cels[n] = page.resize((round(page.width * K), round(page.height * K)), Image.LANCZOS)
    return cels


def bg_solemn():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W * 0.52) / W) ** 2 + ((y - H * 0.42) / H * 0.9) ** 2)
    glow = np.clip(1 - d * 1.9, 0, 1) ** 1.6
    base = np.array([18, 22, 40], np.float32); hi = np.array([96, 86, 120], np.float32)
    img = base + (hi - base) * glow[..., None]
    rng = np.random.default_rng(3)
    img += rng.normal(0, 3.0, img.shape[:2])[..., None]          # a little paint grain
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d2 = ImageDraw.Draw(im, 'RGBA')                               # soft light shaft from above
    d2.polygon([(W * 0.36, 0), (W * 0.64, 0), (W * 0.86, H), (W * 0.18, H)], fill=(255, 240, 200, 14))
    return im.filter(ImageFilter.GaussianBlur(1))


def bg_cheesy():
    im = Image.new('RGB', (W, H), (255, 170, 40)); d = ImageDraw.Draw(im)
    cx, cy, n = W / 2, H * 0.47, 18
    for i in range(n):                                            # sunburst rays, flat cartoon style
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 0.5) / n
        d.polygon([(cx, cy), (cx + 3000 * np.cos(a0), cy + 3000 * np.sin(a0)),
                   (cx + 3000 * np.cos(a1), cy + 3000 * np.sin(a1))], fill=(255, 196, 70))
    return im


def title_layer(scale):
    t = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    def ctext(y, s, size, fill, sw):
        fo = ImageFont.truetype(FONTS + 'Baloo2_800ExtraBold.ttf', size)
        while d.textlength(s, font=fo) > 860:                     # keep inside x 110..970
            size -= 2; fo = ImageFont.truetype(FONTS + 'Baloo2_800ExtraBold.ttf', size)
        w = d.textlength(s, font=fo)
        d.text(((W - w) / 2, y), s, font=fo, fill=fill, stroke_width=sw, stroke_fill=(40, 24, 10))
    ctext(0, 'PRITTERS:', 78, (255, 244, 210), 9)
    ctext(80, 'THE HUNGRY GAMES', 118, (255, 196, 60), 12)
    if scale != 1:
        t = t.resize((round(W * scale), round(300 * scale)), Image.LANCZOS)
    return t


# ---------- timing: (drawing, frames) on 2s/3s with holds ----------
SHEET = [('h1-ready', 12), ('h2-rise', 4), ('h3-salute', 32), ('h4-notice', 16),
         ('h5-lick1', 8), ('h6-lick2', 8), ('h5-lick1', 8), ('h6-lick2', 8), ('h7-grin', 34)]
SCRATCH_F = 12 + 4 + 32 + 16          # the scratch lands on the first lick
N = sum(f for _, f in SHEET)


def main():
    cels = load_cels()
    solemn, cheesy = bg_solemn(), bg_cheesy()
    seq = [n for n, f in SHEET for _ in range(f)]
    x0 = (W - cels['h3-salute'].width) // 2
    y0 = DY
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                           '-pix_fmt', 'yuv420p', S + '_video.mp4'], stdin=subprocess.PIPE)
    grin_start = N - 34
    for f, name in enumerate(seq):
        cheese = f >= SCRATCH_F
        frame = (cheesy if cheese else solemn).copy().convert('RGBA')
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.alpha_composite(cels[name], (x0, y0))
        # camera: slow solemn push-in on the face; snaps back wide at the scratch; 2-frame take on the grin
        if not cheese:
            z = 1.0 + 0.07 * (f / SCRATCH_F) ** 1.3
        else:
            z = 1.0
            if grin_start <= f < grin_start + 2: z = 1.06
        if z != 1.0:
            fx, fy = W / 2, 820
            box = (fx - fx / z, fy - fy / z, fx + (W - fx) / z, fy + (H - fy) / z)
            layer = layer.resize((W, H), Image.LANCZOS, box=box)
        frame.alpha_composite(layer)
        # title: slams in on frame 0 (2-frame overshoot), holds through the whole hook
        s = 1.25 if f == 0 else (1.08 if f == 1 else 1.0)
        t = title_layer(s)
        frame.alpha_composite(t, ((W - t.width) // 2, 236 - (t.height - 300) // 2))
        ff.stdin.write(frame.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()

    sec = lambda fr: fr / FPS
    lick1, lick2, lick3, lick4 = (SCRATCH_F + 8 * i for i in range(4))
    # sound: solemn swell from frame 0, cut dead by the scratch; a pop on each tongue flick
    filt = (f"[1:a]atrim=0:{sec(SCRATCH_F):.3f},afade=t=out:st={sec(SCRATCH_F)-0.06:.3f}:d=0.06[sw];"
            f"[2:a]adelay={int(sec(SCRATCH_F)*1000-60)}|{int(sec(SCRATCH_F)*1000-60)},volume=0.9[sc];"
            + ''.join(f"[3:a]adelay={int(sec(t)*1000)}|{int(sec(t)*1000)},volume=0.55[p{i}];"
                      for i, t in enumerate([lick1, lick2, lick3, lick4]))
            + "[sw][sc][p0][p1][p2][p3]amix=inputs=6:normalize=0,apad[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S + '_video.mp4', '-i', A + 's_salute_swell.mp3',
                    '-i', A + 's_scratch.mp3', '-i', A + 's_pop.mp3', '-filter_complex', filt,
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT],
                   check=True)
    os.remove(S + '_video.mp4')
    print('wrote', OUT, f'{N} frames, {N / FPS:.2f}s')


if __name__ == '__main__':
    main()
