"""Finish a Pritters short: optional gameplay intro + rendered guessing segment + music and sound effects.

  python3 compose.py which --pritter Shrimpington --choices Peartle,Shrimpington,Gillzard --intro REC_DIR --out final.mp4
  python3 compose.py tiles --pritter Thuddie --choices Plotter,Belboggan,Thuddie --order 2157634 --out final.mp4

REC_DIR is a realrec.js output folder (raw.mp4 is built from it). The intro runs from just before CAST to the bite.
"""
import argparse, json, os, subprocess, tempfile
import os
PRITTERS_DIR = os.environ.get('PRITTERS_DIR', '/home/claude/pritters-v2')
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw
import render

SFX = PRITTERS_DIR + '/assets/audio/sfx/'
MUSIC = PRITTERS_DIR + '/assets/audio/music/'
W, H = 1080, 1920

def run(cmd):
    subprocess.run(cmd, check=True)

def build_raw(rec):
    d = json.load(open(f'{rec}/info.json')); t = d['times']
    with open(f'{rec}/list.txt', 'w') as f:
        for i in range(len(t)):
            dur = (t[i + 1] - t[i]) if i + 1 < len(t) else 0.033
            f.write(f"file 'fr/{i:05d}.jpg'\nduration {dur:.4f}\n")
        f.write(f"file 'fr/{len(t) - 1:05d}.jpg'\n")
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{rec}/list.txt', '-vf', 'fps=30,format=yuv420p',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', f'{rec}/raw.mp4'])
    ev = {k: v - t[0] for k, v in d['ev'].items()}
    return ev

def intro_overlay(path, lines):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # soft dark band behind the title so it reads over the trees
    band = Image.new("RGBA", (W, 640), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    for y in range(640):
        bd.line((0, y, W, y), fill=(8, 20, 16, int(170 * (1 - y / 640) ** 1.4)))
    im.alpha_composite(band)
    render.title(im, lines)
    im.save(path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['which', 'tiles', 'tier', 'versus', 'lore', 'color'])
    ap.add_argument('--pritter', default='')
    ap.add_argument('--topic')
    ap.add_argument('--ranks')
    ap.add_argument('--yesterday-label')
    ap.add_argument('--choices', default='')
    ap.add_argument('--order')
    ap.add_argument('--intro')
    ap.add_argument('--yesterday')
    ap.add_argument('--art'); ap.add_argument('--display'); ap.add_argument('--heading'); ap.add_argument('--tag')
    ap.add_argument('--line', action='append')
    ap.add_argument('--seconds', help='color: how long the coloring takes (match it to the voiceover)')
    ap.add_argument('--voice', help="Nick's voiceover (m4a/mp3/wav); music drops under it")
    ap.add_argument('--voice-at', type=float, default=0.6, help='seconds into the video the voiceover starts')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='short_')
    seg = f'{tmp}/seg.mp4'
    cmd = ['python3', os.path.join(HERE, 'render.py'), a.mode, '--pritter', a.pritter, '--out', seg]
    if a.order:
        cmd += ['--order', a.order]
    if a.yesterday:
        cmd += ['--yesterday', a.yesterday]
    if a.yesterday_label:
        cmd += ['--yesterday-label', a.yesterday_label]
    if a.mode == 'tier':
        cmd += ['--topic', a.topic, '--ranks', a.ranks]
    for k in ('art', 'display', 'heading', 'tag'):
        if getattr(a, k):
            cmd += ['--' + k, getattr(a, k)]
    if a.seconds:
        cmd += ['--seconds', a.seconds]
    for ln in a.line or []:
        cmd += ['--line', ln]
    run(cmd)
    info = json.load(open(seg + '.json'))
    sfx = []  # (time, file, volume)
    off = 0.0
    parts = []
    if a.intro:
        ev = build_raw(a.intro)
        # Just a natural cast (Nick, Dec 2): the slow pull-back during the game's three STOPs is sped up into
        # one quick draw, then the whip and the lure's flight at normal speed, cut as the lure hits the water.
        a0, a1 = ev['cast'], ev['stop2']
        pull = 0.4
        speed = (a1 - a0) / pull
        hold = 0.28  # most of the game's pause between the last STOP and the whip
        b1 = a1 + float(os.environ.get('LAND_AFTER', '1.75'))
        intro = f'{tmp}/intro.mp4'
        ov = f'{tmp}/title.png'
        intro_overlay(ov, ['WHICH PRITTER', 'IS THAT?'] if a.mode == 'which' else ['CAN YOU NAME', 'THIS PRITTER?'])
        look = f'crop=301:535:18:128,scale={W}:{H}:flags=lanczos,setsar=1'
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{a.intro}/raw.mp4', '-i', ov, '-filter_complex',
             f'[0:v]trim={a0:.3f}:{a1:.3f},setpts=(PTS-STARTPTS)/{speed:.4f}[p];'
             f'[0:v]trim={a1 + hold:.3f}:{b1:.3f},setpts=PTS-STARTPTS[w];'
             f'[p][w]concat=n=2:v=1:a=0,fps=30,{look}[g];[g][1:v]overlay=0:0,format=yuv420p[v]',
             '-map', '[v]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', intro])
        parts.append(intro)
        sfx += [(pull + 0.05, 'cast.wav', 1.0)]
        off = pull + (b1 - a1 - hold)
    if a.mode == 'which' and not a.intro:
        # Nick, Dec 3: the cast drawn on the full pond scene (castanim.py, a port of the game's rod), no screen recording
        import castanim
        bg = render.background()
        frames, ci = castanim.cast_frames(bg, overlay=lambda fr, t: render.title(fr, ['WHICH PRITTER', 'IS THAT?']))
        intro = f'{tmp}/intro.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', intro], stdin=subprocess.PIPE)
        for fr in frames:
            ff.stdin.write(fr.convert('RGB').tobytes())
        ff.stdin.close(); ff.wait()
        parts.append(intro)
        sfx += [(ci['whip'], 'cast.wav', 1.0)]
        off = ci['total']
    parts.append(seg)
    if a.mode == 'which':
        sfx.append((off + 0.05, 'catch_common.wav', 0.8))
        sfx += [(off + t, 'tap.wav', 0.8) for t in info['ticks']]
        sfx.append((off + info['reveal'], 'catch_rare.wav', 1.0))
    elif a.mode == 'tier':
        sfx += [(off + t, 'tap.wav', 0.8) for t in info['pops']]
        sfx += [(off + t, 'stop_hit.wav', 0.7) for t in info['drops']]
        sfx += [(off + t, 'tap.wav', 0.5) for t in info.get('calls', [])]
        sfx.append((off + info['done'], 'celebrate.wav', 0.8))
    elif a.mode == 'versus':
        sfx += [(off + t, 'tap.wav', 0.8) for t in info['pops']]
        sfx.append((off + info['reveal'], 'catch_rare.wav', 0.9))
    elif a.mode == 'color':
        sfx.append((off + info['reveal'], 'catch_rare.wav', 0.9))
    elif a.mode == 'lore':
        sfx += [(off + t, 'tap.wav', 0.7) for t in info['pops']]
    else:
        sfx += [(off + t, 'flip.wav', 0.8) for t in info['flips']]
        sfx.append((off + info['reveal'], 'catch_rare.wav', 1.0))
    total = off + info['total']
    # join video
    lst = f'{tmp}/parts.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    video = f'{tmp}/video.mp4'
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])
    # audio: music bed + effects
    # color-in = the cozy, satisfying one: its own calm spa track (spa_music.py), and no game sound effects
    track = MUSIC + 'pond.mp3'  # Nick, Dec 3: the pond scene music is the calmest, also for color-in
    if a.mode == 'color':
        sfx = []
    inputs = ['-i', video, '-stream_loop', '-1', '-i', track]
    music_vol = (0.25 if a.voice else 0.6) if a.mode == 'color' else (0.12 if a.voice else 0.32)
    soft = ',lowpass=f=1500,lowpass=f=1500' if a.mode == 'color' else ''  # Nick: the track's squeaky highs aren't relaxing
    filt = [f'[1:a]volume={music_vol}{soft},atrim=0:{total:.2f},afade=t=out:st={total - 0.8:.2f}:d=0.8[m]']
    labels = ['[m]']
    for i, (t, f, vol) in enumerate(sfx):
        inputs += ['-i', SFX + f]
        ms = max(0, int(t * 1000))
        filt.append(f'[{i + 2}:a]volume={vol},adelay={ms}|{ms}[s{i}]')
        labels.append(f'[s{i}]')
    if a.voice:
        k = len(sfx) + 2
        inputs += ['-i', a.voice]
        ms = int((off + a.voice_at) * 1000)
        filt.append(f'[{k}:a]aresample=44100,volume=1.6,adelay={ms}|{ms}[vo]')
        labels.append('[vo]')
    filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95[a]")
    run(['ffmpeg', '-loglevel', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', a.out])
    print(json.dumps({'out': a.out, 'seconds': round(total, 2)}))

if __name__ == '__main__':
    main()
