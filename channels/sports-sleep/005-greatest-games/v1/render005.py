"""Video 1 render (Dec 28 night). python3 render005.py A B OUT.mp4  -> video only, seconds A..B of the timeline.

timeline.json: {"total": s, "pics": [[key, start_s], ...]} in video time (the audio's time). Each picture is leveled to the
video's dark look (look.py), holds until the next picture starts, then a 2 s dissolve. While it holds it drifts slowly:
a 4% zoom in or out (alternating) over the whole hold, centered, so the camera never moves fast. The bottom gradient sits
under the burned-in captions (caps.ass, shifted to this chunk). 2 s fade from black at the very start, 4 s fade out at the end.
"""
import cv2, numpy as np, json, sys, subprocess, os
from PIL import Image
V = os.path.dirname(os.path.abspath(__file__))
R = '/home/claude/sports-sleep/005v1-render'
sys.path.insert(0, V)
from look import level
FPS = int(os.environ.get('FPS', '12')); W, H = 1920, 1080; XF = 2.0; ZOOM = 0.04
TL = json.load(open(f'{R}/timeline.json')); PICS = TL['pics']; END = TL['total']
SW, SH = int(W * (1 + ZOOM)) + 2, int(H * (1 + ZOOM)) + 2
GRAD = np.asarray(Image.open(f'{R}/grad.png'))[:, :, 3:4].astype(np.float32) / 255.0
cache = {}
def src(k):
    if k not in cache:
        if len(cache) > 3: cache.pop(next(iter(cache)))
        p = f'{R}/lv/{k}.png'
        if not os.path.exists(p):
            os.makedirs(f'{R}/lv', exist_ok=True); level(k).save(p)
        im = cv2.cvtColor(np.asarray(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)
        cache[k] = cv2.resize(im, (SW, SH), interpolation=cv2.INTER_AREA)
    return cache[k]
def view(i, t):
    k, s = PICS[i]; e = PICS[i + 1][1] + XF if i + 1 < len(PICS) else END
    p = min(1, max(0, (t - s) / max(e - s, 1))); p = p * p * (3 - 2 * p)
    z = 1 + ZOOM * (p if i % 2 == 0 else 1 - p)
    sc = W * z / SW
    M = np.float32([[sc, 0, W / 2 - sc * SW / 2], [0, sc, H / 2 - sc * SH / 2]])
    return cv2.warpAffine(src(k), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shift_ass(a, out):
    def ts(x): x = max(0, x); return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
    def pt(s): h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + float(x)
    L = []
    for line in open(f'{R}/caps.ass'):
        if line.startswith('Dialogue:'):
            f = line.split(',', 9); s, e = pt(f[1]) - a, pt(f[2]) - a
            if e < 0 or s > B - A + 1: continue
            f[1], f[2] = ts(s), ts(e); line = ','.join(f)
        L.append(line)
    open(out, 'w').write(''.join(L))
if __name__ == '__main__':
    A, B, OUT = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    ass = OUT + '.ass'; shift_ass(A, ass)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', f"ass={ass}", '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'veryfast'), '-tune', 'stillimage',
        '-crf', os.environ.get('CRF', '28'), '-pix_fmt', 'yuv420p', '-g', str(FPS * 60), '-x264-params', 'scenecut=0', OUT + '.tmp.mp4'],
        stdin=subprocess.PIPE)
    starts = [s for _, s in PICS]
    for fi in range(round(A * FPS), round(B * FPS)):
        t = fi / FPS
        i = max([j for j in range(len(PICS)) if starts[j] <= t] or [0])
        fr = view(i, t)
        if i > 0 and t < starts[i] + XF:
            m = (t - starts[i]) / XF; m = m * m * (3 - 2 * m)
            fr = cv2.addWeighted(view(i - 1, t), 1 - m, fr, m, 0)
        fr = (fr.astype(np.float32) * (1 - GRAD)).astype(np.uint8)
        if t < 2.0: fr = cv2.convertScaleAbs(fr, alpha=t / 2.0)
        if t > END - 4.0: fr = cv2.convertScaleAbs(fr, alpha=max(0, (END - t) / 4.0))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); os.replace(OUT + '.tmp.mp4', OUT); os.remove(ass); print('done', OUT, flush=True)
