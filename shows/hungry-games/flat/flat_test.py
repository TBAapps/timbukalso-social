"""10-second test of the opening in the flat limited-animation style (reference: Weird Pumpkins Studios).
Characters are whole drawings from the model sheet; they never deform. Acting = swapping drawings, cutting between
shots, small holds and pops. Every face is the same master body with a different face."""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')
import cut_v4 as cv

W, H, FPS = 1080, 1920, 24
A = HERE + '../audio/'
OUT = HERE + '../tests/test8-flat-opening.mp4'
INK = (44, 28, 20)
_cache = {}


def cel(name, flip=False):
    """drawing on a white page -> RGBA cut out (white connected to the page border is background)"""
    k = (name, flip)
    if k in _cache: return _cache[k]
    rgb = np.array(Image.open(HERE + name + '.png').convert('RGB'))
    white = rgb.min(2) > 236
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    a = (~np.isin(lab, list(border))).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    lab, n = ndimage.label(a)
    if n > 1:
        sz = ndimage.sum(a, lab, range(1, n + 1))
        a = np.isin(lab, [i + 1 for i in range(n) if sz[i] > 0.002 * sz.max()]).astype(np.uint8)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.7)
    im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    _cache[k] = im
    return im


def face_onto(body, face_src, ref='plotter-a', ymax=745, protect=None):
    """copy the face of face_src (an edit of `ref`) onto `body` (another edit of `ref` with the same head)"""
    r = np.array(Image.open(HERE + ref + '.png').convert('RGB')).astype(int)
    e = np.array(Image.open(HERE + face_src + '.png').convert('RGB'))
    b = np.array(Image.open(HERE + body + '.png').convert('RGB'))
    d = (np.abs(e.astype(int) - r).sum(2) > 45).astype(np.uint8); d[ymax:] = 0
    n_, lab, st, _ = cv2.connectedComponentsWithStats(d)
    keep = np.isin(lab, [i for i in range(1, n_) if st[i, 4] > 30]).astype(np.uint8)
    m = cv2.dilate(keep, np.ones((25, 25), np.uint8)).astype(np.float32); m[ymax + 15:] = 0
    if protect is not None:                       # keep the body drawing where it differs from ref (e.g. the raised hand)
        pm = (np.abs(b.astype(int) - r).sum(2) > 45).astype(np.uint8)
        pm[:, :protect] = 0
        m *= 1 - cv2.dilate(pm, np.ones((21, 21), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    return (e * m + b * (1 - m)).astype(np.uint8)


def place(fr, im, cx, bottom, height):
    s = height / im.height
    c = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    fr.alpha_composite(c, (round(cx - c.width / 2), round(bottom - c.height)))
    return c


def bbox_cel(im):
    return im.crop(im.getbbox())


def flat_spot(col_bg, col_spot):
    bg = Image.new('RGB', (W, H), col_bg); d = ImageDraw.Draw(bg)
    d.ellipse((W / 2 - 640, 330, W / 2 + 640, 1700), fill=col_spot)
    return bg


def burst():
    bg = Image.new('RGB', (W, H), (246, 170, 60)); d = ImageDraw.Draw(bg)
    cx, cy = W / 2, 900
    for i in range(18):
        a0 = i / 18 * 2 * np.pi; a1 = a0 + np.pi / 18
        d.polygon([(cx, cy), (cx + 3000 * np.cos(a0), cy + 3000 * np.sin(a0)), (cx + 3000 * np.cos(a1), cy + 3000 * np.sin(a1))], fill=(252, 196, 90))
    return bg


def title(fr, pop=1.0):
    tl = cv.title_layer(pop)
    fr.alpha_composite(tl, ((W - tl.width) // 2, 236 - (tl.height - 300) // 2))


def main():
    frames, events = [], []
    # ---- close-up assets: Plotter framed from the top of his head to mid belly
    neutral = cel('plotter-master'); salute = cel('p-salute'); lick = cel('p-lickpaw')
    sal_surp_rgb = face_onto('p-salute', 'p-surprised', protect=1350)
    Image.fromarray(sal_surp_rgb).save(HERE + 'p-salute-surprised.png'); _cache.pop(('p-salute-surprised', False), None)
    sal_surp = cel('p-salute-surprised')
    spot = flat_spot((34, 30, 52), (60, 52, 84))
    CU = 0.86                                                    # close-up scale of the 2048 page
    def closeup(img, bg, dx=0, dy=0, s=CU):
        fr = bg.copy().convert('RGBA')
        c = img.resize((round(2048 * s), round(2048 * s)), Image.LANCZOS)
        fr.alpha_composite(c, (round(W / 2 - c.width / 2 - 150 + dx), round(560 - 280 * s + dy)))
        return fr
    events.append(('s_salute_swell.mp3', 0, 1.0))
    # S1 neutral + title (0-21)
    for f in range(22):
        fr = closeup(neutral, spot); title(fr, 1.25 if f == 0 else 1.1 if f == 1 else 1.0); frames.append(fr.convert('RGB'))
    # S2 salute pops in (22-57): 2 frames bigger, then settle
    for k in range(36):
        s = CU * (1.04 if k < 2 else 1.015 if k < 4 else 1.0)
        fr = closeup(salute, spot, s=s); title(fr); frames.append(fr.convert('RGB'))
    # S3 he sees the dust: surprised face, tiny pop (58-79)
    events.append(('s_pop.mp3', len(frames), 0.8))
    for k in range(22):
        fr = closeup(sal_surp, spot, dy=-14 if k < 2 else 0); title(fr); frames.append(fr.convert('RGB'))
    # S4 paw lick on the cheesy burst (80-109): two bob positions held 4 frames each
    events.append(('s_scratch.mp3', len(frames) - 1, 1.0)); cut_swell = len(frames)
    bur = burst()
    for k in range(30):
        b = (k // 4) % 2
        fr = closeup(lick, bur, dy=-10 * b, dx=4 * b); title(fr); frames.append(fr.convert('RGB'))
        if k in (0, 8, 16): events.append(('s_pop.mp3', len(frames) - 1, 0.5))
    # ---- arena wide
    arena = Image.open(HERE + 'bg-arena.png').convert('RGB')
    sa = W / arena.width
    arena = arena.resize((W, round(arena.height * sa)), Image.LANCZOS)
    ya = (arena.height - H) // 2
    arena = arena.crop((0, ya, W, ya + H))
    P = lambda x, y: (x * sa, y * sa - ya)
    RIV = [('snaipple', False, (257, 1307), 0.95), ('thuddie', False, (777, 1073), 1.15), ('mossquack', False, (1293, 1307), 1.05),
           ('croaket', True, (321, 1707), 0.95), ('capybarga', False, (1236, 1707), 1.15)]
    rivals = [(bbox_cel(cel(n, fl)), P(*xy), k) for n, fl, xy, k in RIV]
    PW = 280 * sa                                                 # plate width on screen
    hx, hy = P(777, 2418)
    back = bbox_cel(cel('p-back'))
    def arena_frame(plotter_up=None, hop=None, hole=False):
        fr = arena.copy().convert('RGBA')
        for i, (c, (x, y), k) in enumerate(rivals):
            dy = -12 if hop is not None and hop[i] else 0
            place(fr, c, x, y + PW * 0.12 + dy, PW * 0.95 * k * c.height / max(c.width, c.height) * (1.0 if c.height > c.width else 1.4))
        if plotter_up is not None:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            pw = 380 * sa
            py = hy - plotter_up
            d.ellipse((hx - pw / 2, py - pw * 0.16, hx + pw / 2, py + pw * 0.16), fill=(250, 248, 240, 255), outline=INK + (255,), width=5)
            d.ellipse((hx - pw * 0.36, py - pw * 0.11, hx + pw * 0.36, py + pw * 0.09), outline=(205, 200, 190, 255), width=4)
            place(lay, back, hx, py + pw * 0.06, pw * 1.05)
            if plotter_up < 0:                       # still coming up through the hatch: hide what is below ground
                ImageDraw.Draw(lay).rectangle((0, round(hy), W, H), fill=(0, 0, 0, 0))
                ImageDraw.Draw(fr).ellipse((hx - pw * 0.55, hy - pw * 0.18, hx + pw * 0.55, hy + pw * 0.18), fill=(30, 26, 24, 255))
            fr.alpha_composite(lay)
        elif hole:
            ImageDraw.Draw(fr).ellipse((hx - 380 * sa * 0.55, hy - 380 * sa * 0.18, hx + 380 * sa * 0.55, hy + 380 * sa * 0.18), fill=(30, 26, 24, 255))
        return fr
    # S5 the hatch pops Plotter up (110-165)
    s5 = len(frames)
    events.append(('s_arena_amb.mp3', s5, 0.45)); events.append(('s_plate_rise.mp3', s5 + 4, 1.0))
    ups = [None] * 6 + ['hole'] * 2 + [-170] * 2 + [36] * 2 + [0]
    for k in range(56):
        up = ups[k] if k < len(ups) else 0
        hop = [k - 10 in (0, 1), k - 11 in (0, 1), k - 10 in (0, 1), k - 12 in (0, 1), k - 11 in (0, 1)]
        fr = arena_frame(None if up in (None, 'hole') else up, hop, hole=(up == 'hole'))
        img = fr.convert('RGB')
        if 10 <= k < 13: img = cv.shake(img, 0, (10, -6, 3)[k - 10])
        frames.append(img)
    # ---- Harry at the podium, lip-synced to the locked voice line (166-...)
    booth = Image.open(HERE + 'bg-booth.png').convert('RGB')
    BX, BY = 228, 390                                            # 1:1 crop of the booth painting
    boothS = booth.crop((BX, BY, BX + W, BY + H))
    pm = Image.new('L', booth.size, 0); d = ImageDraw.Draw(pm)      # podium + mic, traced from the painting
    d.polygon([(534, 1634), (1006, 1634), (1066, 1884), (470, 1884)], fill=255)
    d.rectangle((470, 1856, 1066, 1920), fill=255); d.rectangle((534, 1905, 1006, 2475), fill=255)
    d.rectangle((500, 2305, 1032, 2580), fill=255)
    d.ellipse((694, 1424, 836, 1586), fill=255); d.rectangle((686, 1478, 864, 1590), fill=255)
    d.rectangle((744, 1556, 796, 1726), fill=255); d.ellipse((694, 1684, 876, 1756), fill=255)
    fg = Image.merge('RGBA', (*booth.split(), pm)).crop((BX, BY, BX + W, BY + H))
    sb, yb = 1.0, BY
    mouths = {0: bbox_cel(cel('harry-b')), 1: bbox_cel(cel('h-half')), 2: bbox_cel(cel('h-talk'))}
    sr, wav = wavfile.read(A + 'harry-welcome.wav')
    wav = wav.astype(np.float32); wav = wav.mean(1) if wav.ndim > 1 else wav
    hop_ = sr // FPS
    rms = np.array([np.sqrt(np.mean(wav[i * hop_:(i + 1) * hop_] ** 2) + 1e-9) for i in range(len(wav) // hop_)])
    rms = np.convolve(rms, np.ones(3) / 3, 'same'); rms /= rms.max()
    lvl = np.where(rms < 0.12, 0, np.where(rms < 0.45, 1, 2))
    held, cur, cnt = [], 0, 99                                   # hold each mouth at least 3 frames
    for v in lvl:
        if v != cur and cnt >= 3: cur, cnt = v, 0
        cnt += 1; held.append(cur)
    lead, tail = 4, 10
    s6 = len(frames)
    events.append(('harry-welcome.wav', s6 + lead, 1.15))
    HH = 1450                                                # Harry's height on screen
    hb = mouths[0]
    for k in range(lead + len(held) + tail):
        i = k - lead
        m = held[i] if 0 <= i < len(held) else 0
        fr = boothS.copy().convert('RGBA')
        place(fr, mouths[m], 768 - BX + 30, 1640 - BY + 0.47 * HH, HH * mouths[m].height / hb.height)
        fr.alpha_composite(fg)
        if i >= 0:
            cap = cv.caption_layer('WELCOME TO THE HUNGRY GAMES!', 1.15 if i < 2 else 1.0)
            fr.alpha_composite(cap, ((W - cap.width) // 2, 330 - (cap.height - 200) // 2))
        frames.append(fr.convert('RGB'))
    # S7 back to the wide: everyone set, board ticks 10 -> 9
    s7 = len(frames)
    arena9 = None
    for k in range(26):
        fr = arena_frame(0)
        if k >= 10:
            if arena9 is None:
                a9 = fr.convert('RGB'); arena9 = True
            d = ImageDraw.Draw(fr)
        img = fr.convert('RGB')
        frames.append(img)
    # encode
    tmp = HERE + '_t.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in frames: ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    inputs, parts, labels = [], [], []
    for name, f, vol in events:
        i = len(inputs) // 2; inputs += ['-i', A + name]; ms = int(f / FPS * 1000)
        ch = f'[{i + 1}:a]'
        if name == 's_salute_swell.mp3':
            e = cut_swell / FPS; ch += f'atrim=0:{e:.3f},afade=t=out:st={e - 0.05:.3f}:d=0.05,'
        if name == 's_arena_amb.mp3':
            e = (len(frames) - f) / FPS; ch += f'atrim=0:{e:.3f},'
        ch += f'adelay={ms}|{ms},volume={vol}[e{i}]'; parts.append(ch); labels.append(f'[e{i}]')
    filt = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,apad[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + inputs + ['-filter_complex', filt, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', OUT], check=True)
    os.remove(tmp)
    print('wrote', OUT, len(frames), len(frames) / FPS)


if __name__ == '__main__':
    main()
