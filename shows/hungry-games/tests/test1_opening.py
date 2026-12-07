"""The Hungry Games, show-quality opening test (Nick, Dec 7 2026).

Shot 1: establishing wide (new painting), title slam, slow push-in. Harry V.O. "Welcome to the Hungry Games!"
Shot 2: close-up of Plotter on his platform, new plate, Snackucopia in the distance.
        Drawn keys, timed on 2s/3s with holds: look -> eye take -> lick lick -> drooling grin + stomach growl.
Every Plotter frame is a separate drawing (k0..k4), registered on the same page. No interpolation.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
sys.path.insert(0, '/home/claude/timbukalso-social/tools')
os.environ.setdefault('PRITTERS_DIR', '/home/claude/pritters-v2')
import render, rig
from render import W, H, FPS, font, GOLD, INK

S = os.path.dirname(os.path.abspath(__file__)) + "/"  # rerun needs wide1.png/plate1.png, not kept
A = S + "../audio/"


def load_bg(name):
    return Image.open(S + name).convert('RGB')


def cam(bg, scale, cx, cy, fx=W / 2, fy=H / 2):
    """Crop so plate point (cx, cy) lands on frame point (fx, fy) at `scale` (plate px -> frame px), clamped."""
    s = scale
    x0 = min(0, max(W - bg.width * s, fx - cx * s))
    y0 = min(0, max(H - bg.height * s, fy - cy * s))
    box = (-x0 / s, -y0 / s, (W - x0) / s, (H - y0) / s)
    return bg.resize((W, H), Image.LANCZOS, box=box)


def cel(i, flip=True):
    rgb = np.array(Image.open(S + f'k{i}.png').convert('RGB'))
    a = rig.cutout_alpha(rgb)
    lab, n = ndimage.label(a > 0.5)
    sz = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    keep = ndimage.binary_dilation(lab == (np.argmax(sz) + 1), iterations=3)
    a = a * keep
    im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), 'RGBA')
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


# ---------- art ----------
wide = load_bg('wide1.png')
plate = load_bg('plate1.png')
PS, PX0, PY0 = 0.85, -60, -419                      # close-up camera: plate -> frame
plate_f = plate.resize((round(plate.width * PS), round(plate.height * PS)), Image.LANCZOS)
plate_f = plate_f.crop((-PX0, -PY0, -PX0 + W, -PY0 + H))
K = 0.39                                            # drawing px -> frame px
cels = {}
for i in range(5):
    c = cel(i)
    cels[i] = c.resize((round(c.width * K), round(c.height * K)), Image.LANCZOS)
# drawing page 2048: body spans x 189..1784 (mirrored 263..1858), feet at y 1980
FEET_X = (2048 - (189 + 1784) / 2) * K
FEET_Y = 1980 * K
STUMP = (510, 1398)                                 # top of the stump in frame px


def shadow():
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    cx, cy = STUMP
    d.ellipse((cx - 300, cy - 40, cx + 300, cy + 34), fill=(40, 20, 0, 110))
    return sh.filter(ImageFilter.GaussianBlur(14))


SHADOW = shadow()


def title_img(scale):
    t = Image.new('RGBA', (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    render.text_center(d, W / 2, 40, 'THE', 96, fill=(255, 244, 200), sw=10)
    render.text_center(d, W / 2, 150, 'HUNGRY', 196, fill=GOLD, sw=16)
    render.text_center(d, W / 2, 340, 'GAMES', 196, fill=GOLD, sw=16)
    if scale != 1:
        t = t.resize((round(W * scale), round(520 * scale)), Image.LANCZOS)
    return t


TITLE = {s: title_img(s) for s in (1.38, 0.93, 1.0)}

# ---------- timing (frames, 30 fps) ----------
CUT = 51
# close-up exposure sheet: (start frame, drawing, overshoot frames)
SHEET = [(CUT, 0, 0), (76, 1, 2),                    # hold looking, then the eye take
         (94, 2, 0), (97, 3, 0), (100, 2, 0), (103, 3, 0), (106, 2, 0),  # lick on 3s
         (112, 4, 2)]                                # drooling grin, hold
END = 150


def drawing_at(f):
    cur = SHEET[0]
    for e in SHEET:
        if f >= e[0]:
            cur = e
    return cur


def frame(f):
    if f < CUT:
        t = f / (CUT - 1)
        z = 1 + 0.07 * render.ease_out(t)            # slow truck-in toward Plotter
        base = 1080 / 1536
        img = cam(wide, base * z, 760, 1900, W / 2, 1150).convert('RGBA')
        if f >= 4:                                   # title slam on 2s: big, squash, settle
            s = 1.38 if f < 6 else 0.93 if f < 8 else 1.0
            ti = TITLE[s]
            img.alpha_composite(ti, (round((W - ti.width) / 2), round(250 + (520 - ti.height) / 2)))
        return img.convert('RGB')
    start, k, over = drawing_at(f)
    img = plate_f.copy().convert('RGBA')
    img.alpha_composite(SHADOW)
    c = cels[k]
    if f - start < over:                             # a 2-frame take: drawing pops 4% bigger, then settles
        c = c.resize((round(c.width * 1.04), round(c.height * 1.04)), Image.LANCZOS)
        fx, fy = FEET_X * 1.04, FEET_Y * 1.04
    else:
        fx, fy = FEET_X, FEET_Y
    img.alpha_composite(c, (round(STUMP[0] - fx), round(STUMP[1] + 12 - fy)))
    return img.convert('RGB')


def main(out):
    tmp = S + 'test3_video.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(END):
        p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait()
    sec = lambda fr: int(fr / FPS * 1000)
    cues = [(A + 's_fanfare.mp3', 0, 0.55), (A + 's_whoosh.mp3', sec(2), 0.8), (A + 'a_welcome.wav', sec(8), 1.0),
            (S + 's_pop.mp3', sec(76), 0.9), (S + 's_growl.mp3', sec(112), 1.0)]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp]
    for path, _, _ in cues:
        cmd += ['-i', path]
    fl = ''.join(f'[{i+1}:a]volume={v},adelay={d}|{d}[a{i}];' for i, (_, d, v) in enumerate(cues))
    fl += ''.join(f'[a{i}]' for i in range(len(cues))) + f'amix=inputs={len(cues)}:normalize=0,apad[aout]'
    cmd += ['-filter_complex', fl, '-map', '0:v', '-map', '[aout]', '-shortest', '-c:v', 'copy', '-c:a', 'aac',
            '-b:a', '192k', out]
    subprocess.run(cmd, check=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        frame(int(sys.argv[2])).save(S + f'still_{sys.argv[2]}.png')
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else S + 'hungry-games-show-test.mp4')
