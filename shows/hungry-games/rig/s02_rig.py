"""Shot 2 on the flat assets: the arena wide. Plotter's plate shoots up out of the ground while he keeps licking the
cheese dust; the five rivals (from their game art, ink-and-painted) breathe and flinch when his plate clunks in.
Harry: "Welcome to the Hungry Games!" The board counts 10 -> 9."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE); sys.path.insert(0, HERE + '..')
from plotter_rig import deform, crumbs
import cut_v4 as cv

W, H, FPS = 1080, 1920, 24
C = HERE + 'cache/'
OUT = HERE + '../tests/_s02_rig.mp4'
A = HERE + '../audio/'
ZOOM = 1.4

# (cel, flip, plate centre in bg px, plate width, breathing phase, hop delay in frames)
RIVALS = [('snaipple-front', False, (777, 1073), 256, 0.0, 1),
          ('croaket-side', True, (255, 1305), 280, 0.3, 0),
          ('mossquack-side', False, (1250, 1305), 280, 0.6, 2),
          ('thuddie-back34', True, (323, 1711), 290, 0.15, 1),
          ('capybarga-back34', False, (1234, 1711), 290, 0.45, 0)]
PLOTTER_PLATE = (777, 1914, 400)
HOP = [0, -16, -26, -22, -10, 0, 0]                 # startled hop (px in frame) after the clunk
HOP_SQ = [(1.0, 1.0), (0.97, 1.05), (0.98, 1.03), (1.0, 1.0), (1.02, 0.97), (1.04, 0.95), (1.0, 1.0)]


def load(name, flip=False):
    im = Image.open(C + name + '.png'); im = im.crop(im.getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def paste_bottom(fr, cel, scale, cx, bottom, sx=1.0, sy=1.0, tilt=0.0):
    if sx != 1 or sy != 1 or tilt != 0:
        pad = Image.new('RGBA', (cel.width + 80, cel.height + 80), (0, 0, 0, 0)); pad.alpha_composite(cel, (40, 80))
        cel = deform(pad, sx, sy, tilt)
        bottom_off = 0
    else:
        bottom_off = 0
    c = cel.resize((max(1, round(cel.width * scale)), max(1, round(cel.height * scale))), Image.LANCZOS)
    fr.alpha_composite(c, (round(cx - c.width / 2), round(bottom - c.height + bottom_off)))


def main():
    base = Image.open(C + 'bg-a2-flat.png').convert('RGB')
    s = max(W / base.width, H / base.height) * ZOOM
    big = base.resize((round(base.width * s), round(base.height * s)), Image.LANCZOS)
    x0 = min(max(0, round(big.width * 0.5 - W / 2)), big.width - W)
    y0 = min(round(300 * s), big.height - H)
    bg = big.crop((x0, y0, x0 + W, y0 + H))
    tf = lambda x, y: (x * s - x0, y * s - y0)
    rivals = []
    for name, flip, (px, py), pw, ph, hd in RIVALS:
        c = load(name, flip)
        sc = pw * 0.78 * s / c.width
        fx, fy = tf(px, py)
        rivals.append((c, sc, fx, fy + pw * s * 0.10, ph, hd))
    cels = {n: Image.open(C + n + '.png') for n in ('b2-stretch', 'b3-squash', 'b4-lick1')}
    pbox = cels['b3-squash'].getbbox(); plate_px = pbox[2] - pbox[0]
    SC = PLOTTER_PLATE[2] * s / plate_px
    CX, RY = tf(PLOTTER_PLATE[0], PLOTTER_PLATE[1])
    FLOOR = RY + 2048 * SC * 0.15
    GROUND = RY + PLOTTER_PLATE[2] * s * 0.16
    MOUTH = (631, 771)                                    # dusty paw at his mouth in the b4 page
    sheet = [('b2-stretch', 2, -260), ('b2-stretch', 2, -90), ('b4-lick1', 2, 40), ('b3-squash', 4, 0)]
    lick_frames = 64
    CLUNK = 6                                             # frame the plate lands
    events = [('s_arena_amb.mp3', 0, 0.45), ('s_plate_rise.mp3', 0, 1.0), ('harry-welcome.wav', 12, 1.15)]
    frames = []
    seq = [(n, up) for n, k, up in sheet for _ in range(k)] + [('b4-lick1', 0)] * lick_frames
    for f, (name, up) in enumerate(seq):
        fr = bg.copy(); cv.board_digits(fr, s, x0, y0, 10 if f < 46 else 9)
        if f == 46: events.append(('BEEP', f, 0.5))
        fr = fr.convert('RGBA')
        for c, sc, fx, fy, ph, hd in rivals:            # rivals: breathing + a startled hop at the clunk
            k = f - CLUNK - hd
            hop = HOP[k] if 0 <= k < len(HOP) else 0
            hsx, hsy = HOP_SQ[k] if 0 <= k < len(HOP_SQ) else (1.0, 1.0)
            br = 1 + 0.012 * math.sin(2 * math.pi * (f / 34 + ph))
            paste_bottom(fr, c, sc, fx, fy + hop, hsx, hsy * br)
        if up < 0:                                       # the lift hole while the plate comes up
            d = ImageDraw.Draw(fr); hw = PLOTTER_PLATE[2] * s * 0.52
            d.ellipse((CX - hw, RY - hw * 0.22, CX + hw, RY + hw * 0.30), fill=(30, 26, 22, 255))
        cel = cels[name]
        if name == 'b4-lick1' and f >= 10:              # lick bob: squash/stretch on 3s
            k = (f - 10) // 3
            cyc = [(1.0, 1.0, 0), (0.985, 1.025, -1.2), (1.0, 1.0, 0), (1.02, 0.975, 1.0)]
            bx, by, bt = cyc[k % 4]
            cel = deform(cel, bx, by, bt)
            if (f - 10) % 14 < 9:
                cel = cel.copy(); cel.alpha_composite(crumbs(cel.size, ((f - 10) % 14) / 14 * 0.6, MOUTH, seed=(f - 10) // 14))
            if (f - 10) % 14 == 0: events.append(('s_pop.mp3', f, 0.35))
        c = cel.resize((round(cel.width * SC), round(cel.height * SC)), Image.LANCZOS)
        pl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        pl.alpha_composite(c, (round(CX - c.width / 2), round(FLOOR - up - c.height))) if True else None
        if up < 0:
            ImageDraw.Draw(pl).rectangle((0, round(GROUND), W, H), fill=(0, 0, 0, 0))
        fr.alpha_composite(pl)
        if f >= 12:
            cap = cv.caption_layer('WELCOME TO THE HUNGRY GAMES!', 1.15 if f - 12 < 2 else 1.0)
            fr.alpha_composite(cap, ((W - cap.width) // 2, 400 - (cap.height - 200) // 2))
        img = fr.convert('RGB')
        if name == 'b3-squash' and f - CLUNK < 4 and f >= CLUNK:
            img = cv.shake(img, 0, (14, -10, 6, -3)[f - CLUNK])
        frames.append(img)
    cv.beep('/tmp/beep.wav')
    tmp = HERE + '_v2.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in frames: ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    inputs, parts, labels = [], [], []
    for name, f, vol in events:
        i = len(inputs) // 2; inputs += ['-i', '/tmp/beep.wav' if name == 'BEEP' else A + name]
        ms = int(f / FPS * 1000)
        parts.append(f'[{i + 1}:a]adelay={ms}|{ms},volume={vol}[e{i}]'); labels.append(f'[e{i}]')
    filt = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + inputs + ['-filter_complex', filt, '-map', '0:v',
                    '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', OUT], check=True)
    os.remove(tmp)
    print('wrote', OUT, len(frames), len(frames) / FPS)


if __name__ == '__main__':
    main()
