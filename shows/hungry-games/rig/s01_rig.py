"""Shot 1 (the hook) on the Plotter rig: same parts every frame, posed and timed like a TV cartoon.

0-11   ready: breathing, a blink, title slams in
12-17  anticipation: squash down, brows lower, mouth tightens
18-21  the salute arm swings up from off-screen with smear copies, body stretches, overshoot
22-27  settle with a small bounce
28-49  hold the salute: breathing, lids drop solemnly, chin lifts
50-54  he notices the cheese dust: pupils slide to the fingers
55-65  a cute surprise: eyes pop wide, brows up, little 'o' mouth, quick stretch (Nick: no drool, no weird face)
66-67  impact frames on the record scratch
68-85  the lick: special pose drawing, squash/stretch bob, crumbs flying, slurps
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE); sys.path.insert(0, HERE + '..')
from plotter_rig import build, lick_drawing, character, deform, crumbs
import cut_v4 as cv

W, H, FPS = 1080, 1920, 24
K, DY, XOFF = 0.72, 230, -90
OUT = HERE + '../tests/test5-rig-shot1.mp4'
A = HERE + '../audio/'


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def breath(f):
    return 1 + 0.007 * math.sin(2 * math.pi * f / 40)


SCALER = None          # finishing system hook: page -> screen-size cel (re-inked); default plain resize


def to_frame(page, bg):
    c = SCALER(page, K) if SCALER else page.resize((round(page.width * K), round(page.height * K)), Image.LANCZOS)
    fr = bg.copy().convert('RGBA')
    fr.alpha_composite(c, (round(W / 2 + XOFF - c.width / 2), DY))
    return fr


def render():
    base, arm = build(); lick = lick_drawing()
    solemn, cheesy = cv.bg_solemn(), cv.bg_cheesy()
    frames, events = [], []
    events.append(('s_salute_swell.mp3', 0, 1.0))
    N = 86
    for f in range(N):
        pose = dict(lid=0.45, mouth='flat'); sx = sy = 1.0; tilt = 0.0; bg = solemn
        if f < 12:
            pose['lid'] = {6: 0.75, 7: 1.0, 8: 0.75}.get(f, 0.45)
            sy = breath(f)
        elif f < 18:
            t = ease((f - 12) / 5)
            sy, sx = lerp(1, 0.955, t), lerp(1, 1.03, t)
            pose.update(lid=lerp(0.45, 0.58, t), brow_y=14 * t, brow_tilt=9 * t, mouth='tight')
        elif f < 22:
            k = f - 18
            angs = [-22, -14, -4, 6]; dys = [900, 520, 120, -40]       # rises from below frame, fast, overshoots
            ang, dy = angs[k], dys[k]
            ghosts = []
            if k >= 1:                                                  # speed copies trailing below the hand
                ghosts.append(((lerp(angs[k - 1], ang, 0.33), 0, lerp(dys[k - 1], dy, 0.33)), 0.30))
                ghosts.append(((lerp(angs[k - 1], ang, 0.66), 0, lerp(dys[k - 1], dy, 0.66)), 0.55))
            pose.update(arm=(ang, 0, dy), ghosts=ghosts, lid=0.5, mouth='flat')
            sy, sx = [1.0, 1.045, 1.035, 1.01][k], [1.0, 0.975, 0.985, 0.995][k]
            if k == 0: events.append(('s_whoosh.mp3', f, 0.9))
        elif f < 28:
            t = ease_out((f - 22) / 5)
            ang = lerp(8, 0, t) + (-3 * math.sin(math.pi * t))
            pose.update(arm=(ang, 0, lerp(-36, 0, t)), lid=0.5)
            sy = lerp(0.985, 1.0, t); sx = lerp(1.01, 1.0, t)
        elif f < 50:
            t = ease((f - 28) / 21)
            pose.update(arm=(0, 0, 0), lid=lerp(0.5, 0.64, t), mouth='flat')
            sy = breath(f); tilt = 1.6 * t
        elif f < 55:                                   # he notices: pupils slide to the dusty fingers
            t = ease((f - 50) / 3)
            pose.update(arm=(0, 0, 0), lid=lerp(0.64, 0.42, t), gaze=(26 * t, 4 * t), mouth='flat')
            sy = breath(f); tilt = lerp(1.6, 0, t)
        elif f < 66:                                   # cute surprise: eyes pop open, brows up, little 'o', quick stretch
            k = f - 55
            pose.update(arm=(0, 0, 0), lid=0.06, gaze=(22, -2), brow_y=-26, mouth='o')
            sy, sx = {0: (1.035, 0.98), 1: (1.02, 0.99), 2: (0.995, 1.005)}.get(k, (breath(f), 1.0))
            if k == 0: events.append(('s_pop.mp3', f, 0.8))
        elif f < 68:
            if f == 66:
                events.append(('s_scratch.mp3', f - 1, 1.0)); events.append(('CUT_SWELL', f, 0))
                frames.append(Image.new('RGB', (W, H), (255, 252, 235))); continue
            fr = Image.new('RGB', (W, H), (255, 196, 70))
            sil = to_frame(deform(lick, 1.04, 0.95), Image.new('RGB', (W, H), (0, 0, 0))).split()[3]
            fr.paste((120, 60, 10), mask=sil); frames.append(fr); continue
        else:
            k = f - 68
            cyc = [(1.04, 0.95, -1.5), (1.02, 0.98, -0.5), (0.98, 1.03, 1.5), (0.99, 1.02, 1.0), (1.0, 1.0, 0.0), (1.03, 0.96, -1.0)]
            sx, sy, tilt = cyc[(k // 2) % len(cyc)]
            page = deform(lick, sx, sy, tilt)
            if k < 14:
                page.alpha_composite(crumbs(page.size, (k % 7) / 7 * 0.55, (1000, 1080), seed=k // 7))
            if k in (0, 7): events.append(('s_pop.mp3', f, 0.6))
            fr = to_frame(page, cheesy)
            tl = cv.title_layer(1.0); fr.alpha_composite(tl, ((W - tl.width) // 2, 236))
            frames.append(fr.convert('RGB')); continue
        page = deform(character(base, arm, pose), sx, sy, tilt)
        fr = to_frame(page, bg)
        tl = cv.title_layer(1.25 if f == 0 else 1.1 if f == 1 else 1.0)
        fr.alpha_composite(tl, ((W - tl.width) // 2, 236 - (tl.height - 300) // 2))
        frames.append(fr.convert('RGB'))
    return frames, events


def main():
    frames, events = render()
    tmp = HERE + '_v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in frames: ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    cut = next(f for n, f, _ in events if n == 'CUT_SWELL')
    inputs, parts, labels = [], [], []
    for name, f, vol in events:
        if name == 'CUT_SWELL': continue
        i = len(inputs) // 2; inputs += ['-i', A + name]; ms = int(f / FPS * 1000)
        ch = f'[{i + 1}:a]'
        if name == 's_salute_swell.mp3':
            e = cut / FPS; ch += f'atrim=0:{e:.3f},afade=t=out:st={e - 0.05:.3f}:d=0.05,'
        ch += f'adelay={ms}|{ms},volume={vol}[e{i}]'; parts.append(ch); labels.append(f'[e{i}]')
    filt = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + inputs + ['-filter_complex', filt, '-map', '0:v',
                    '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
    os.remove(tmp)
    print('wrote', OUT, len(frames), 'frames', len(frames) / FPS, 's')


if __name__ == '__main__':
    main()
