"""Vertical Shorts (1080x1920) for Twistories 003, adapted from 002 short.py. Each one is cut from the long video's own narration
(audio/<chunk>.mp3 + .json) and drawings (plan.py), optionally after a new spoken hook (HOOKS, recorded as audio/hook_short<name>).
Layout: handwritten heading at the top, the drawing in a wide window, word captions under it (kept above the Shorts buttons).
Camera (Nick, Dec 15): the window sits on the drawing's focus point and only drifts, PAN pixels a second at most.
Child-case rules hold here too: no Short tells the attack; neither girl's face; the two cases are never said to be linked.
python3 short.py <name>            render it
python3 short.py <name> tiktok     same Short with the end card pointing to YouTube
python3 short.py <name> sheet [n]  contact sheet of n frames to /tmp/short_<name>.jpg
python3 short.py list              names, headings and lengths"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
ART = HERE + 'art/'; FONT = HERE + '../../fonts/ArchitectsDaughter.ttf'
W, H, FPS = 1080, 1920, 30
PAPER = (240, 243, 248); GRAPH = (66, 62, 62); RED = (48, 44, 196)             # BGR
WY0, WH = 400, 980                                                            # drawing window: top and height (full width)
HOOKS = {'10': 'A retired detective named Lou Smit believed a stranger got into the Ramsey house through a basement window. The Boulder police had a problem with that.',
         '11': 'In 1997, a girl was attacked in her own bedroom, two miles from the JonBenét Ramsey house. Reporters call her Amy. Three years later, the Boulder police ran one test to see if the two cases were linked.'}   # spoken hooks (voice text spells the name "John Benay"); q_what = Nick's closing line for Short 4
# name: (hook line or None, [(phrase in the hook, drawing)], heading (2 lines), [(voice chunk, first phrase or None, phrase it stops before or None)], output file)
SHORTS = {
 '1': (None, [], ('Nine months after JonBenet,', 'two miles away'), [('s01', None, None)], 'Twistories 003 short 1 the other house.mp4'),
 '3': (None, [], ('JonBenet case:', 'the ransom letter'), [('s04', 'Most ransom notes', 'So put yourself')], 'Twistories 003 short 3 the letter.mp4'),
 '4': (None, [], ('JonBenet case:', 'the bowl of pineapple'), [('s05a', 'When the coroner examined', None), ('s05b', 'And a six-year-old slipping', 'No witness'), ('q_what', None, None)], 'Twistories 003 short 4 the pineapple.mp4'),
 '5': (None, [], ('JonBenet case:', 'the open basement window'), [('s07a', 'In March of 1997', 'Then there was the room itself')], 'Twistories 003 short 5 the window.mp4'),
 '6': (None, [], ('JonBenet case:', 'the secret grand jury vote'), [('s09', None, None)], 'Twistories 003 short 6 the grand jury.mp4'),
 '7': (None, [], ('JonBenet case:', 'the other names'), [('s08', None, None)], 'Twistories 003 short 7 the other names.mp4'),
 '8': (None, [], ('JonBenet and the', 'other Boulder girl'), [('s13', 'Both families lived', 'That is what Lou Smit'), ('s16', 'Was there one man', 'Tell me in the comments')], 'Twistories 003 short 8 two nights.mp4'),
 '9': (None, [], ('JonBenet case:', 'where it stands today'), [('s15', 'The Boulder police say', "In Amy's case")], 'Twistories 003 short 9 where it stands.mp4'),
 '10': (True, [('A retired', 's_smit'), ('through a basement', 'm_window')], ('JonBenet case:', 'the spider web'), [('s07b', 'Start with that window', 'The police also said')], 'Twistories 003 short 10 the spider web.mp4'),
 '11': (True, [('In 1997', 'm_ahouse'), ('Three years later', 'd_chief')], ('Were the two cases linked?', 'The palm print test'), [('s14', 'The police had a palm print', 'Chief Beckner said')], 'Twistories 003 short 11 the palm print.mp4'),
}
GAPS = {}                                                                     # pause after a chunk (default 0.4)
PAN = 9.0                                                                     # most the window may drift, in pixels a second
NAME = next((a for a in sys.argv[1:] if a in SHORTS), '1')
HOOK, HIMG, HEAD, SEGS, OUT = SHORTS[NAME]
TIKTOK = 'tiktok' in sys.argv                                                # TikTok copy: the end card points to YouTube
ENDLINE = 'Twistories on YouTube' if TIKTOK else 'on Twistories'
ENDTOP = 'Watch the full story'
if TIKTOK: OUT = OUT.replace('.mp4', ' TikTok.mp4')
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
ease = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)

# ---- clock: the hook (if any), then each stretch of the long video's narration
HOOKF = HERE + f'audio/hook_short{NAME}.mp3'; HDUR = dur(HOOKF) if HOOK else 0.0
WORDS = []; HTIMES = []
if HOOK:                                                                      # hook captions and drawing changes from the recording's own timings
    raw = json.load(open(HERE + f'audio/hook_short{NAME}.json'))
    HT = ''.join(c for x in raw for c in x['characters']); HS = [t for x in raw for t in x['character_start_times_seconds']]
    i = 0
    while i < len(HT):
        if HT[i] == ' ': i += 1; continue
        j = HT.find(' ', i); j = len(HT) if j < 0 else j
        WORDS.append((HT[i:j], HS[i])); i = j
    HTIMES = [(max(0.0, HS[HT.index(p)] - 0.25), im) for p, im in HIMG]
_argv = sys.argv; sys.argv = sys.argv[:1] + ['x']
from plan import PLAN
import video as V
sys.argv = _argv
SHOTS = [(k, cue, n, tags, o) for k, cue, n, _s, tags, o in PLAN if k not in ('title', 'end')]; FOCUS = {}
SFOC = {'s_smit': 0.76}; SFIT = {}                                                          # Shorts only: where the subject sits in the tall window / shown smaller

SH = [(t, im, SFOC.get(im) or (FOCUS.get(im) or (0.5,))[0]) for t, im in HTIMES]; PLAN = []; _t = HDUR + 0.35 if HOOK else 0.25
for k, a, b in SEGS:
    raw = json.load(open(HERE + f'audio/{k}.json'))
    TEXT = ''.join(c for s in raw for c in s['characters']); STARTS = [t for s in raw for t in s['character_start_times_seconds']]
    i0 = TEXT.index(a) if a else 0; i1 = TEXT.index(b, i0) if b else len(TEXT)
    t0 = max(0.0, STARTS[i0] - 0.12); t1 = STARTS[i1] - 0.25 if b else dur(HERE + f'audio/{k}.mp3')
    PLAN.append((k, t0, t1, _t)); loc = lambda i: _t + STARTS[i] - t0
    rows = [(TEXT.find(r[1]), r) for r in SHOTS if r[0] == k]; assert all(i >= 0 for i, _ in rows)
    first = True
    for n, (i, r) in enumerate(rows):
        nxt = rows[n + 1][0] if n + 1 < len(rows) else len(TEXT)
        if nxt <= i0 or i >= i1: continue
        fx = SFOC.get(r[2]) or (r[4].get('focus') or FOCUS.get(r[2]) or (0.5,))[0]
        SH.append((_t if first else loc(i) - 0.25, r[2], fx)); first = False
    i = i0
    while i < i1:
        if TEXT[i] == ' ': i += 1; continue
        j = TEXT.find(' ', i); j = len(TEXT) if j < 0 else j
        WORDS.append((TEXT[i:j], loc(i))); i = j
    _t += t1 - t0 + GAPS.get(k, 0.4); _last = GAPS.get(k, 0.4)
VOEND = _t - _last; END = VOEND + 0.5 + 4.0
SH.append((VOEND + 0.5, 'ch_wave', 0.5))
ENDS = [b[0] for b in SH[1:]] + [END]

# ---- captions: a few words at a time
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
        a = V.trim(cv2.imread(ART + name + '.png')); sc = (WH * 1.06) / a.shape[0] * SFIT.get(name, 1.0)
        a = cv2.resize(a, (round(a.shape[1] * sc), round(a.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        pad = max(0, round(WH * 1.06) - a.shape[0])                             # a drawing shown smaller is mirrored a little at the bottom to fill the window
        _ic[name] = cv2.copyMakeBorder(a, 0, pad, 0, 0, cv2.BORDER_REFLECT) if pad else a
    return _ic[name]

def window(n, t):
    """the drawing window of shot n at time t: centred on the drawing's focus, drifting sideways at PAN px/s at most"""
    t0, name, fx = SH[n]; a = img(name); ih, iw = a.shape[:2]; d = max(ENDS[n] - t0 + 0.3, 0.1); p = min(1.0, max(0.0, (t - t0 + 0.3) / d))
    slack = iw - W; drift = min(60.0, PAN * d / 2)                           # half-travel either side of the focus
    c = min(max((0.5 if fx is None else fx) * iw - W / 2, drift), slack - drift)
    x = min(max(c + (p - 0.5) * 2 * drift * (1 if n % 2 else -1), 0), slack)
    y = (ih - WH) * (0.5 + 0.3 * (p - 0.5) * min(1.0, d / 6))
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
    put(f, HEAD[0], 205, 96); x0, w = put(f, HEAD[1], 305, 96)
    u = ease((t - 0.4) / 0.6)
    if u > 0: cv2.line(f, (x0 + 6, 362), (x0 + 6 + int((w - 12) * u), 356), RED, 7, cv2.LINE_AA)
    # captions / end card
    if t < VOEND + 0.4:
        for c0, s, c1 in CAPS:
            if c0 - 0.05 <= t < c1: put(f, s, WY0 + WH + 105, 78, GRAPH, ease((t - c0 + 0.05) / 0.12)); break
    else:
        a = ease((t - VOEND - 0.6) / 0.4)
        put(f, ENDTOP, WY0 + WH + 80, 80, GRAPH, a); put(f, ENDLINE, WY0 + WH + 175, 80, RED, ease((t - VOEND - 1.1) / 0.4))
    if t < 0.35: f = cv2.addWeighted(BASE, 1 - t / 0.35, f, t / 0.35, 0)
    if t > END - 0.6: k = max(0.0, (END - t) / 0.6); f = cv2.addWeighted(BASE, 1 - k, f, k, 0)
    return f

def audio(out):
    ins = ['-i', HOOKF if HOOK else HERE + 'audio/s15.mp3']; f = ['[0:a]anull[h]' if HOOK else '[0:a]volume=0[h]']; lab = ['[h]']
    for n, (k, t0, t1, at) in enumerate(PLAN):
        ins += ['-i', HERE + f'audio/{k}.mp3']
        f.append(f'[{n + 1}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={t1 - t0 - 0.06:.3f}:d=0.06,adelay={int(at * 1000)}|{int(at * 1000)}[s{n}]'); lab.append(f'[s{n}]')
    M0 = 20                                               # the track is 300 s: a long video starts it at 0 and loops it
    ins += ['-stream_loop', '-1', '-i', HERE + 'audio/music.mp3']
    f.append(f'[{len(PLAN) + 1}:a]atrim={M0}:{M0 + END:.2f},asetpts=PTS-STARTPTS,volume=0.12,afade=t=in:d=1,afade=t=out:st={END - 2:.2f}:d=2[m]'); lab.append('[m]')
    f.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0:duration=longest,volume=8.5dB,alimiter=limit=0.80:attack=4:release=60:level=disabled[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)

if __name__ == '__main__':
    os.chdir(HERE)
    if 'sheet' in sys.argv:
        n = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24
        ts = [0.5] + [1.5 + (VOEND - 2.5) * i / (n - 3) for i in range(n - 2)] + [VOEND + 2.5]
        rows = [np.concatenate([cv2.resize(frame(t), (270, 480)) for t in ts[i:i + 8]] + [np.full((480, 270 * (8 - len(ts[i:i + 8])), 3), 255, np.uint8)] * (len(ts[i:i + 8]) < 8), axis=1) for i in range(0, len(ts), 8)]
        cv2.imwrite(f'/tmp/short_{NAME}.jpg', np.concatenate(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print('END', round(END, 1), 'shots', len(SH), 'captions', len(CAPS), 'longest shot', round(max(e - s[0] for s, e in zip(SH, ENDS)), 1)); print(CAPS[:5], CAPS[-3:])
    else:
        audio('/tmp/short_a.m4a')
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/short_a.m4a',
                              '-c:v', 'libx264', '-crf', '20', '-preset', 'faster', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print('wrote', OUT, round(END, 1), 's')
