"""Vertical Shorts (1080x1920) for Twistories 001, adapted from History Smalls 008 short.py. None of them says her name.
1 = the whole cold open (s01), no added hook: the opening is the hook.
2 = the husband finds her (new spoken hook, then s12).
3 = she reads about herself at breakfast (new spoken hook, then the end of s06a and s06b).
Layout: handwritten heading at the top, the drawing in a wide window that pans across it, word captions under it (kept above the Shorts buttons).
python3 short.py <1|2|3>          render that Short
python3 short.py full              the whole story condensed for one TikTok (narration_tiktok.py, voice chunks k01 to k10)
python3 short.py <1|2|3> tiktok   same Short with the end card pointing to YouTube
python3 short.py <1|2|3> sheet    contact sheet of frames to /tmp/short.jpg"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
ART = HERE + 'art/'; FONT = HERE + '../../fonts/ArchitectsDaughter.ttf'
W, H, FPS = 1080, 1920, 30
PAPER = (240, 243, 248); GRAPH = (66, 62, 62); RED = (48, 44, 196)             # BGR
WY0, WH = 400, 980                                                            # drawing window: top and height (full width)
# name: (hook line or None, [(sentence start, end) in the hook recording], [(time, hook drawing)], heading (2 lines),
#        [(voice chunk, first phrase or None, phrase it stops before or None)], output file)
SHORTS = {
 '1': (None, [], [], ('A famous woman', 'drove into the night'), [('s01', None, None)], 'Twistories 001 short 1 the drive.mp4'),
 '2': ("A famous woman had vanished, and thousands of people were searching the English hills for her body. The newspapers suspected her husband, Archie.",
       [(0.0, 6.2), (6.96, 9.9)], [(0.0, 'g_crowd'), (6.7, 'h_archie')], ('Missing for 11 days.', 'Then he saw her.'), [('s12', None, None)],
       'Twistories 001 short 2 the staircase.mp4'),
 'full': (None, [], [], ('A famous woman', 'vanished for 11 days'), [('k01', None, 'On the seat beside her'), ('k01', 'The road climbs', None)] + [(f'k{i:02d}', None, None) for i in range(2, 11)],   # Nick, Dec 14: the fur coat lines and their two drawings are cut
          'Twistories 001 full story TikTok.mp4'),
 '3': ("In December 1926, thousands of people were searching the English hills for a missing woman's body. Two hundred miles away, she was staying in a hotel under another name.",
       [(0.0, 6.85), (7.52, 12.0)], [(0.0, 'g_crowd'), (7.25, 't_look')], ('Everyone was', 'looking for her'), [('s06a', 'After dinners', None), ('s06b', None, None)],
       'Twistories 001 short 3 breakfast.mp4'),
}
NAME = next((a for a in sys.argv[1:] if a in SHORTS), '1')
HOOK, HSENT, HIMG, HEAD, SEGS, OUT = SHORTS[NAME]
TIKTOK = 'tiktok' in sys.argv                                                # TikTok copy: the end card points to YouTube
ENDLINE = 'Twistories on YouTube' if TIKTOK or NAME == 'full' else 'on Twistories'
ENDTOP = 'The full 22 minute version:' if NAME == 'full' else 'Watch the full story'
if TIKTOK: OUT = OUT.replace('.mp4', ' TikTok.mp4')
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
ease = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)

# ---- clock: the hook (if any), then each stretch of the long video's narration
HOOKF = HERE + f'audio/hook_short{NAME}.mp3'; HDUR = dur(HOOKF) if HOOK else 0.0
WORDS = []
if HOOK:                                                                      # hook captions: words spread over each sentence by length
    for sent, (s0, s1) in zip([s.strip() + '.' for s in HOOK.split('.') if s.strip()], HSENT):
        ws = sent.split(); tot = sum(len(w) + 1 for w in ws); acc = 0
        for w in ws: WORDS.append((w, s0 + (s1 - s0) * acc / tot)); acc += len(w) + 1
from shots import SHOTS, FOCUS
# drawings for the condensed telling (narration_tiktok.py): (voice chunk, first words, drawing, notes, options)
TSHOTS = [(k, c, n, [], {}) for k, c, n in [
 ('k01', 'England.', 'o_night'), ('k01', 'A woman is driving', 'o_grip'), ('k01', 'On the seat beside her', 'o_seat'), ('k01', 'She has not put it on', 'o_face'),
 ('k01', 'The road climbs', 'o_hill'), ('k01', 'And there, she turns', 'o_turn'), ('k01', 'Then she lets go', 'o_letgo'), ('k01', 'The car pitches down', 'o_plunge'),
 ('k01', 'and slams to a stop', 'o_stuck'), ('k01', 'at the very edge', 'o_edge'), ('k01', 'Only a few hours ago', 'o_kiss'), ('k01', 'Now she climbs out', 'o_sway'), ('k01', 'and stumbles away', 'o_away'),
 ('k02', 'The car was found', 'c_dawn'), ('k02', 'The headlights were', 'c_lights'), ('k02', 'There was nobody', 'c_empty'), ('k02', 'On the seat lay', 'c_coat'), ('k02', 'and a small case', 'c_case'),
 ('k02', 'The police were sure', 's_chief'), ('k02', 'She was dead', 's_map'), ('k02', 'So they searched', 's_hounds'), ('k02', 'and they dragged', 's_pool'), ('k02', 'They found nothing', 's_drag'),
 ('k02', 'The newspapers printed', 's_frontpage'), ('k02', 'day after day', 's_photo'),
 ('k03', 'That same evening', 't_town'), ('k03', 'a taxi stopped', 't_taxi'), ('k03', 'A woman stepped out', 't_step'), ('k03', 'carrying a handbag', 't_bags'), ('k03', 'She had come over', 't_cape'),
 ('k03', 'She signed the register', 't_sign'), ('k03', 'For the next ten days', 'l_parcels'), ('k03', 'took the hot baths', 't_baths'), ('k03', 'played billiards', 'l_billiards'), ('k03', 'and danced after dinner', 'l_charleston'),
 ('k03', 'And every morning', 'l_papers'), ('k03', 'and read about', 'l_read'), ('k03', 'Some of the other guests', 'l_likeness'), ('k03', 'It was a joke', 'l_joke'), ('k03', 'She laughed too', 'l_she'),
 ('k04', 'In Surrey, people', 'h_stares'), ('k04', 'His name was Archie', 'h_archie'), ('k04', 'On the night his wife', 'h_friends'), ('k04', 'She had left him a letter', 'h_letters'), ('k04', 'Archie read it', 'h_burn'),
 ('k04', 'On the second Sunday', 'g_crowd'), ('k04', 'spread out across', 'g_hats'), ('k04', 'And the question', 'r_question'), ('k04', 'It was what the Colonel', 'r_colonel'),
 ('k05', 'That same Sunday', 'g_two'), ('k05', 'walked down', 'g_coats'), ('k05', 'Night after night', 'g_stand'), ('k05', 'And every morning they', 'g_face'), ('k05', 'The police sent', 'm_phone'),
 ('k06', 'On the evening of Tuesday', 'x_eve'), ('k06', 'Archie sat', 'x_view'), ('k06', 'At about half past seven', 'x_she'), ('k06', 'Archie nodded', 'x_nod'), ('k06', 'He crossed the room', 'x_cross'), ('k06', 'And she looked at him', 'x_look'),
 ('k07', 'So what had happened?', 'b_outside'), ('k07', 'That April', 'w_grave'), ('k07', 'In August, Archie told her', 'w_told'), ('k07', "The other woman's name", 'w_nancy'), ('k07', 'On the third of December', 'f_quarrel'),
 ('k07', 'and Archie left', 'f_bag'), ('k07', 'at a house where Nancy', 'f_nancy'), ('k07', 'That night, his wife', 'c_gone'),
 ('k08', 'Two doctors examined', 'p_doctors'), ('k08', 'and said she was', 'p_verdict'), ('k08', 'A great many people', 'p_doubt'), ('k08', 'In Parliament', 'p_parl'), ('k08', 'called the whole thing', 'p_angry'),
 ('k08', 'The marriage did not', 'q_court'), ('k08', 'One week after', 'q_wed'),
 ('k09', 'After losing her husband', 'a_road'), ('k09', 'she went back', 'a_desk'), ('k09', 'writing detective', 'a_books'), ('k09', 'Her name was Agatha', 'a_name'), ('k09', 'She spoke about', 'a_once'),
 ('k09', 'She said she had left', 'o_wind'), ('k09', 'and at the top of that hill', 'o_turn'), ('k09', 'I left the wheel', 'o_letgo'), ('k09', 'She went on to write', 'z_sixty'), ('k09', 'and became the best-selling', 'z_old'),
 ('k09', 'Late in her life', 'y_auto'), ('k09', 'The eleven days', 'y_blank'),
 ('k10', 'It is the one', 'e_nolast'), ('k10', 'Memory loss?', 'e_three'), ("k10", "I'm Charles", 'ch_guy')]]
SHOTS = list(SHOTS) + TSHOTS
SFOC = {'o_kiss': 0.70}                                                     # Shorts only: keep the window on the subject instead of panning off it

SH = [(t, im, None) for t, im in HIMG]; PLAN = []; _t = HDUR + 0.35 if HOOK else 0.25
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
        fx = SFOC.get(r[2]) or (r[4].get('focus') or FOCUS.get(r[2]) or (None,))[0]
        SH.append((_t if first else loc(i) - 0.25, r[2], fx)); first = False
    i = i0
    while i < i1:
        if TEXT[i] == ' ': i += 1; continue
        j = TEXT.find(' ', i); j = len(TEXT) if j < 0 else j
        WORDS.append((TEXT[i:j], loc(i))); i = j
    _t += t1 - t0 + 0.3
VOEND = _t - 0.3; END = VOEND + 0.5 + 4.0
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
    ins = ['-i', HOOKF if HOOK else HERE + 'audio/s15b.mp3']; f = ['[0:a]anull[h]' if HOOK else '[0:a]volume=0[h]']; lab = ['[h]']
    for n, (k, t0, t1, at) in enumerate(PLAN):
        ins += ['-i', HERE + f'audio/{k}.mp3']
        f.append(f'[{n + 1}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={t1 - t0 - 0.06:.3f}:d=0.06,adelay={int(at * 1000)}|{int(at * 1000)}[s{n}]'); lab.append(f'[s{n}]')
    M0 = 0 if END > 270 else 20                                               # the track is 300 s: a long video starts it at 0 and loops it
    ins += ['-stream_loop', '-1', '-i', HERE + 'audio/music.mp3']
    f.append(f'[{len(PLAN) + 1}:a]atrim={M0}:{M0 + END:.2f},asetpts=PTS-STARTPTS,volume=0.12,afade=t=in:d=1,afade=t=out:st={END - 2:.2f}:d=2[m]'); lab.append('[m]')
    f.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0:duration=longest,volume=8.5dB,alimiter=limit=0.80:attack=4:release=60:level=disabled[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)

if __name__ == '__main__':
    os.chdir(HERE)
    if 'sheet' in sys.argv:
        ts = [0.2, 3.0] + [HDUR + 1 + (VOEND - HDUR - 2) * i / 11 for i in range(12)] + [VOEND + 2.5]
        S = np.concatenate([cv2.resize(frame(t), (270, 480)) for t in ts], axis=1); cv2.imwrite('/tmp/short.jpg', S, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print('END', round(END, 1), 'shots', len(SH), 'captions', len(CAPS)); print(CAPS[:6], CAPS[-3:])
    else:
        audio('/tmp/short_a.m4a')
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/short_a.m4a',
                              '-c:v', 'libx264', '-crf', '20', '-preset', 'faster', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print('wrote', OUT, round(END, 1), 's')
