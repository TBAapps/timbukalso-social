"""Vertical Short (1080x1920) for 008: a new spoken hook (audio/hook_short1.mp3), then the long video's cold open (voice chunk s01), then an end card.
It never names the thing: it ends on "You just probably never knew the story behind how it all started" and sends people to the full video.
Layout: handwritten heading at the top, the drawing in a wide window that pans across it, word captions under it (kept above the Shorts buttons).
python3 short.py            render "The Saddest Christmas Story short 1.mp4"
python3 short.py sheet      contact sheet of frames to /tmp/short.jpg"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
ART = HERE + 'art/'; FONT = HERE + '../../fonts/ArchitectsDaughter.ttf'
W, H, FPS = 1080, 1920, 30
PAPER = (240, 243, 248); GRAPH = (66, 62, 62); RED = (48, 44, 196)             # BGR
WY0, WH = 400, 980                                                            # drawing window: top and height (full width)
OUT = 'The Saddest Christmas Story short 1.mp4'
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
ease = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)

# ---- clock
HOOKF = HERE + 'audio/hook_short1.mp3'; HDUR = dur(HOOKF)
HOOK_WORDS = [('You', 0.0), ('have', .32), ('known', .48), ('this', .84), ('Christmas', 1.16), ('story', 1.44), ('your', 1.92), ('whole', 2.4), ('life.', 2.64),
              ('But', 3.6), ('you', 3.76), ('have', 3.96), ('never', 4.16), ('heard', 4.64), ('how', 4.88), ('it', 5.04), ('was', 5.2), ('written.', 5.56)]
raw = json.load(open(HERE + 'audio/s01.json'))
TEXT = ''.join(c for s in raw for c in s['characters']); STARTS = [t for s in raw for t in s['character_start_times_seconds']]
T1 = HDUR + 0.35                                                              # where s01 starts
VOEND = T1 + dur(HERE + 'audio/s01.mp3'); END = VOEND + 0.5 + 4.0

# ---- shots: (start, drawing, focus x or None); the cold-open rows of shots.py
from shots import SHOTS
SH = [(0.0, 'x_carol', None)]; pos = 0
for row in SHOTS:
    if row[0] != 's01': continue
    i = TEXT.find(row[1], pos); assert i >= 0, row[1]; pos = i
    fx = (row[4] if len(row) > 4 else {}).get('focus', (None,))[0]
    SH.append((T1 if len(SH) == 1 else T1 + STARTS[i] - 0.25, row[2], fx))
SH.append((VOEND + 0.5, 'ch_point', 0.5))
ENDS = [b[0] for b in SH[1:]] + [END]

# ---- captions: a few words at a time
WORDS = list(HOOK_WORDS); i = 0
while i < len(TEXT):
    if TEXT[i] == ' ': i += 1; continue
    j = TEXT.find(' ', i); j = len(TEXT) if j < 0 else j
    WORDS.append((TEXT[i:j], T1 + STARTS[i])); i = j
CAPS = []; cur = []
for n, (w, t) in enumerate(WORDS):
    cur.append((w, t))
    nxt = WORDS[n + 1][1] if n + 1 < len(WORDS) else t + 0.6
    if w[-1] in '.?!' or len(' '.join(x for x, _ in cur)) > 22 or (w[-1] == ',' and len(cur) >= 2) or nxt - t > 0.9:
        CAPS.append((cur[0][1], ' '.join(x for x, _ in cur))); cur = []
if cur: CAPS.append((cur[0][1], ' '.join(x for x, _ in cur)))
CAPS = [(t, s, CAPS[k + 1][0] if k + 1 < len(CAPS) else min(t + 2.5, VOEND + 0.3)) for k, (t, s) in enumerate(CAPS)]
CAPS = [(t, s, min(e, t + 3.2)) for t, s, e in CAPS if t < VOEND]

_tc = {}
def text_layer(s, size, col):
    """(alpha, colour) of a handwritten line, drawn once"""
    if (s, size, col) not in _tc:
        f = ImageFont.truetype(FONT, size); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); w = int(d0.textlength(s, font=f)) + 12; h = int(size * 1.5)
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): d.text((6 + dx, int(size * 0.1) + dy), s, font=f, fill=255)
        _tc[(s, size, col)] = (np.array(im).astype(np.float32)[..., None] / 255 * 0.95, np.array(col, np.float32))
    return _tc[(s, size, col)]

def put(f, s, cy, size, col=GRAPH, a=1.0, x=None):
    al, c = text_layer(s, size, col); h, w = al.shape[:2]
    while w > W - 60: size -= 6; al, c = text_layer(s, size, col); h, w = al.shape[:2]
    x0 = (W - w) // 2 if x is None else x; y0 = int(cy - h / 2)
    r = f[y0:y0 + h, x0:x0 + w].astype(np.float32); r[:] = r * (1 - al * a) + c * (al * a); f[y0:y0 + h, x0:x0 + w] = r.astype(np.uint8)
    return x0, w

_ic = {}
def img(name):
    if name not in _ic:
        if len(_ic) > 3: _ic.pop(next(iter(_ic)))
        a = cv2.imread(ART + name + '.png'); sc = (WH * 1.06) / a.shape[0]
        _ic[name] = cv2.resize(a, (round(a.shape[1] * sc), round(a.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    return _ic[name]

def window(n, t):
    """the drawing window of shot n at time t: pans across the drawing (or sits near its focus), with a slow push"""
    t0, name, fx = SH[n]; a = img(name); ih, iw = a.shape[:2]; p = min(1.0, max(0.0, (t - t0 + 0.3) / max(ENDS[n] - t0 + 0.3, 0.1)))
    slack = iw - W
    if fx is None: x = slack * (0.08 + 0.84 * p) if n % 2 == 0 else slack * (0.92 - 0.84 * p)
    else: x = min(max(fx * iw - W / 2 + (p - 0.5) * 120 * (1 if n % 2 else -1), 0), slack)
    y = (ih - WH) * (0.5 + 0.4 * (p - 0.5))
    return a[int(y):int(y) + WH, int(x):int(x) + W]

BASE = np.full((H, W, 3), PAPER, np.uint8)
def frame(t):
    f = BASE.copy()
    n = max(k for k, s in enumerate(SH) if s[0] - 0.3 <= t) if t >= 0 else 0
    win = window(n, t); p = (t - (SH[n][0] - 0.3)) / 0.3
    if n and p < 1: win = cv2.addWeighted(window(n - 1, t), 1 - ease(p), win, ease(p), 0)
    f[WY0:WY0 + WH] = win
    cv2.line(f, (0, WY0 - 2), (W, WY0 - 2), GRAPH, 3, cv2.LINE_AA); cv2.line(f, (0, WY0 + WH + 1), (W, WY0 + WH + 1), GRAPH, 3, cv2.LINE_AA)
    # heading
    put(f, 'The saddest', 205, 96); x0, w = put(f, 'Christmas story', 305, 96)
    u = ease((t - 0.4) / 0.6)
    if u > 0: cv2.line(f, (x0 + 6, 362), (x0 + 6 + int((w - 12) * u), 356), RED, 7, cv2.LINE_AA)
    # captions / end card
    if t < VOEND + 0.4:
        for c0, s, c1 in CAPS:
            if c0 - 0.05 <= t < c1: put(f, s, WY0 + WH + 105, 78, GRAPH, ease((t - c0 + 0.05) / 0.12)); break
    else:
        a = ease((t - VOEND - 0.6) / 0.4)
        put(f, 'Watch the full story', WY0 + WH + 80, 80, GRAPH, a); put(f, 'on History Smalls', WY0 + WH + 175, 80, RED, ease((t - VOEND - 1.1) / 0.4))
    if t < 0.35: f = cv2.addWeighted(BASE, 1 - t / 0.35, f, t / 0.35, 0)
    if t > END - 0.6: k = max(0.0, (END - t) / 0.6); f = cv2.addWeighted(BASE, 1 - k, f, k, 0)
    return f

def audio(out):
    fc = (f'[0:a]anull[h];[1:a]adelay={int(T1 * 1000)}|{int(T1 * 1000)}[v];[2:a]atrim=20:{20 + END:.2f},asetpts=PTS-STARTPTS,volume=0.12,afade=t=in:d=1,afade=t=out:st={END - 2:.2f}:d=2[m];'
          '[h][v][m]amix=inputs=3:normalize=0:duration=longest,volume=8.5dB,alimiter=limit=0.89:attack=4:release=60:level=disabled[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HOOKF, '-i', HERE + 'audio/s01.mp3', '-i', HERE + 'audio/music.mp3', '-filter_complex', fc, '-map', '[a]',
                    '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)

if __name__ == '__main__':
    os.chdir(HERE)
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        ts = [0.2, 3.0, T1 + 1, T1 + 12, T1 + 22, T1 + 33, T1 + 45, T1 + 58, T1 + 68, VOEND + 2.5]
        S = np.concatenate([cv2.resize(frame(t), (270, 480)) for t in ts], axis=1); cv2.imwrite('/tmp/short.jpg', S, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print('END', round(END, 1), 'shots', len(SH), 'captions', len(CAPS)); print(CAPS[:6], CAPS[-3:])
    else:
        audio('/tmp/short_a.m4a')
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/short_a.m4a',
                              '-c:v', 'libx264', '-crf', '20', '-preset', 'faster', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print('wrote', OUT, round(END, 1), 's')
