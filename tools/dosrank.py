"""DOS Horse Racing vertical short: "Rank these horse names!" (Nick's flow, Dec 3 2026).

    python3 dosrank.py --names "Best,Second,Third,Fourth,Fifth" --out rank.mp4 [--seed 3]

--names is NICK'S ranking, best first (the Social Media Manager sends Nick the 5 names; Nick sends back the order).
Names must be in the game (src/engine/horseNames.ts in TBAapps/dos-horses); the family-unfriendly ones are refused.
Same look as dos.py: VT323, navy, CRT scanlines, the game's horse sprites, 8-bit audio. Safe area x 60-900, y 230-1470.

Flow (about 29 s):
  hook 1.6 s "RANK THESE HORSE NAMES!"
  10 s: the five names, big and shuffled, "WHICH NAME IS BEST? COMMENT YOUR #1!" (time to read them)
  the names shrink and drop into a tray at the bottom while the empty ranking board pops up
  #5, #4, #3 fly up into their slots one at a time; then #1 and #2 fly up TOGETHER and land at the same moment
  6.5 s: the header turns into a flashing cyan "WHERE DID WE GO WRONG?" and a boxed "ARE THERE ANY OTHER GOOD RACE HORSE
  NAMES WE SHOULD ADD TO THE GAME?" sits under the board (Nick, Dec 3: no "comment it", people know to comment)
  3 s ending card.
"""
import argparse, math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw

from dos import (W, H, FPS, SAFE_TOP, SAFE_LEFT, SAFE_RIGHT, NAVY, WHITE, DIM, YELLOW, GREEN, LANE_TAGS, PLACE,
                 DOS_DIR, font, fit, center, tag, crt, sprite, names_pool, sq, SR, SKIP_NAMES)

GRAY = (150, 150, 170)
CYAN = (85, 255, 255)  # DOS cyan, used only for the closing question
CX = (SAFE_LEFT + SAFE_RIGHT) / 2  # center of the safe area (the right edge is covered by buttons)

T_HOOK = 1.6
T_LIST_END = T_HOOK + 10.0            # 10 s to read the names
T_SHRINK = 0.9                        # names drop to the tray, board pops up
T_MOVES = T_LIST_END + T_SHRINK + 0.5 # first move (#5)
STEP, FLY = 1.6, 0.6
T_TOP2 = T_MOVES + 3 * STEP + 0.5     # #1 and #2 together (a beat of suspense first)
T_CTA = T_TOP2 + FLY + 1.4
T_END = T_CTA + 6.5
TOTAL = T_END + 3.0

LIST_T, LIST_ROW = 470, 150           # the big reading list
BOARD_T, ROW = 400, 128               # the ranking board (5 rows: 400..1064)
TRAY_T = 1130                         # the tray of small name chips (1130..1450)
CHIP_S = 0.68


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def item(d, fr, t, x, y, s, name, pal, max_w):
    """A sprite + name at scale s (1.0 = ranking-board size). (x, y) is the item's left edge and vertical center."""
    sp = sprite(pal, int(t * 6 + pal) % 2, max(20, round(150 * s)))
    fr.alpha_composite(sp, (round(x), round(y - sp.height / 2)))
    nm = name.upper()
    tx = x + 166 * s
    sz = fit(nm, max(40, max_w - 166 * s), max(20, round(72 * s)))
    d.text((tx, y - sz * 0.56), nm, font=font(sz), fill=WHITE)


def medal(d, x, cy, rank, filled):
    r = 40
    col = (PLACE[rank - 1] if rank <= 3 else GRAY)
    if filled:
        d.ellipse((x, cy - r, x + 2 * r, cy + r), fill=col, outline=(0, 0, 0), width=4)
    else:
        d.ellipse((x, cy - r, x + 2 * r, cy + r), outline=GRAY, width=4)
    s = f'#{rank}'; fo = font(50); w_ = d.textlength(s, font=fo)
    d.text((x + r - w_ / 2, cy - 30), s, font=fo, fill=(0, 0, 0) if filled else GRAY)


def render(ranked, seed, writer):
    rnd = random.Random(seed)
    shown = ranked[:]
    while shown == ranked or shown == ranked[::-1] or shown[0] == ranked[0] or shown[-1] == ranked[-1]:
        rnd.shuffle(shown)
    pal = {n: p for n, p in zip(ranked, rnd.sample(range(6), 5))}
    icon = Image.open(DOS_DIR + '/assets/icon.png').convert('RGBA').resize((300, 300), Image.LANCZOS)
    m = Image.new('L', icon.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 299, 299), 66, fill=255); icon.putalpha(m)

    # where each name sits in each phase (left x, center y, scale, max width)
    list_pos = {n: (SAFE_LEFT + 120, LIST_T + 12 + i * LIST_ROW + LIST_ROW / 2, 1.0, SAFE_RIGHT - 24 - (SAFE_LEFT + 120)) for i, n in enumerate(shown)}
    tray_pos = {}
    for i, n in enumerate(shown):  # one readable column under the board
        tray_pos[n] = (SAFE_LEFT + 150, TRAY_T + 30 + i * 62, CHIP_S, SAFE_RIGHT - 20 - (SAFE_LEFT + 150))
    slot_pos = {n: (SAFE_LEFT + 120, BOARD_T + 12 + j * ROW + ROW / 2, 1.0, SAFE_RIGHT - 24 - (SAFE_LEFT + 120)) for j, n in enumerate(ranked)}
    starts = {ranked[4]: T_MOVES, ranked[3]: T_MOVES + STEP, ranked[2]: T_MOVES + 2 * STEP, ranked[1]: T_TOP2, ranked[0]: T_TOP2}
    cues = dict(moves=[T_MOVES + k * STEP for k in range(3)], top2=T_TOP2, land=T_TOP2 + FLY, shrink=T_LIST_END)

    for f in range(int(TOTAL * FPS)):
        t = f / FPS
        fr = Image.new('RGBA', (W, H), NAVY + (255,)); d = ImageDraw.Draw(fr)
        if t < T_HOOK:  # ---- hook
            s = min(1, t / 0.25)
            wig = math.sin(t * 14) * 10 * (1 - min(1, t / 1.4))
            center(d, CX + wig, 620, 'RANK THESE', round(fit('RANK THESE', 820, 150) * (0.6 + 0.4 * s)), YELLOW)
            center(d, CX - wig, 800, 'HORSE NAMES!', round(fit('HORSE NAMES!', 820, 150) * (0.6 + 0.4 * s)), YELLOW)
            center(d, CX, 1040, 'FROM DOS HORSE RACING', 60, WHITE if int(t * 4) % 2 == 0 else DIM)
        elif t < T_LIST_END:  # ---- 10 s to read the names
            rt = t - T_HOOK
            center(d, CX, SAFE_TOP, 'WHICH NAME', 108, YELLOW)
            center(d, CX, SAFE_TOP + 96, 'IS THE BEST?', 108, YELLOW)
            d.rectangle((SAFE_LEFT, LIST_T, SAFE_RIGHT, LIST_T + 5 * LIST_ROW + 24), fill=(0, 0, 0), outline=WHITE, width=5)
            for i, n in enumerate(shown):
                if rt < 0.18 * i:
                    continue
                x, y, s_, mw = list_pos[n]
                tag(d, SAFE_LEFT + 22, y - 40, 80, i + 1, LANE_TAGS[pal[n]])
                item(d, fr, t, x, y, s_, n, pal[n], mw)
            center(d, CX, 1300, 'COMMENT YOUR #1!', 88, YELLOW if int(t * 2) % 2 == 0 else WHITE)
            left = math.ceil(T_LIST_END - t)
            if left <= 5:
                center(d, CX, 1400, f'OUR RANKING IN {left}', 60, WHITE)
        elif t < T_END:  # ---- board, tray, moves, then the CTA
            k = ease((t - T_LIST_END) / T_SHRINK)
            pop = ease((t - T_LIST_END - 0.3) / 0.5)
            if t < T_CTA:
                center(d, CX, SAFE_TOP + 20, 'OUR RANKING', round(120 * (0.5 + 0.5 * pop)) if pop > 0 else 1, YELLOW)
            else:  # the question replaces the header: a new color so it's obvious it's being asked
                ct = t - T_CTA
                zoom = 1 + 0.12 * max(0, 1 - ct / 0.3)
                col = CYAN if ct > 1.2 or int(ct * 6) % 2 == 0 else WHITE
                center(d, CX, SAFE_TOP + 4, 'WHERE DID WE', round(84 * zoom), col)
                center(d, CX, SAFE_TOP + 80, 'GO WRONG?', round(84 * zoom), col)
            if pop > 0:  # the board pops up
                bw = (SAFE_RIGHT - SAFE_LEFT) * (0.85 + 0.15 * pop); bx = CX - bw / 2
                d.rectangle((bx, BOARD_T, bx + bw, BOARD_T + 5 * ROW + 24), fill=(0, 0, 0), outline=WHITE, width=5)
                for j in range(5):
                    cy = BOARD_T + 12 + j * ROW + ROW / 2
                    landed = t >= starts[ranked[j]] + FLY
                    medal(d, SAFE_LEFT + 22, cy, j + 1, landed)
                    if not landed and pop >= 1:
                        d.text((SAFE_LEFT + 140, cy - 40), '? ? ?', font=font(72), fill=GRAY)
            flying = []
            for n in shown:
                st = starts[n]
                if t < T_LIST_END + T_SHRINK:  # shrinking from the list into the tray
                    a, b = list_pos[n], tray_pos[n]
                    x, y, s_, mw = (lerp(a[i], b[i], k) for i in range(4))
                elif t < st:  # waiting in the tray
                    x, y, s_, mw = tray_pos[n]
                else:  # flying up to its slot, then sitting there
                    q = ease((t - st) / FLY)
                    a, b = tray_pos[n], slot_pos[n]
                    x, y, s_, mw = (lerp(a[i], b[i], q) for i in range(4))
                    y -= math.sin(q * math.pi) * 60  # a little arc
                j = ranked.index(n)
                if j == 0 and T_TOP2 + FLY <= t < T_TOP2 + FLY + 1.2 and int((t - T_TOP2) * 8) % 2 == 0:
                    yy = BOARD_T + 12 + ROW / 2
                    d.rectangle((SAFE_LEFT + 8, yy - ROW / 2 + 4, SAFE_RIGHT - 8, yy + ROW / 2 - 4), fill=(60, 52, 0))
                if st <= t < st + FLY:
                    flying.append((x, y, s_, mw, n))
                else:
                    item(d, fr, t, x, y, s_, n, pal[n], mw)
            for x, y, s_, mw, n in flying:
                hh = 70 * s_ + 14
                d.rectangle((x - 10, y - hh, x + mw + 10, y + hh), fill=(0, 0, 0), outline=YELLOW, width=3)
                item(d, fr, t, x, y, s_, n, pal[n], mw)
            if t >= T_CTA:  # ---- CTA
                ct = t - T_CTA
                if ct > 0.8:  # one color, boxed, plain wording
                    d.rectangle((SAFE_LEFT + 30, 1150, SAFE_RIGHT - 30, 1400), fill=(0, 0, 0), outline=WHITE, width=4)
                    for k_, ln in enumerate(['ARE THERE ANY OTHER GOOD', 'RACE HORSE NAMES WE SHOULD', 'ADD TO THE GAME?']):
                        center(d, CX, 1176 + k_ * 72, ln, fit('RACE HORSE NAMES WE SHOULD', 740, 66), WHITE, shadow=False)
        else:  # ---- ending (same as the race videos)
            e = min(1, (t - T_END) / 0.4)
            center(d, CX, SAFE_TOP, 'SUBSCRIBE FOR', 100, YELLOW)
            center(d, CX, SAFE_TOP + 100, 'MORE HORSE NAMES!', fit('MORE HORSE NAMES!', 820, 100), YELLOW)
            ic = icon.resize((max(1, round(300 * (0.6 + 0.4 * e))),) * 2, Image.LANCZOS)
            fr.alpha_composite(ic, (480 - ic.width // 2, 560 + (300 - ic.height) // 2))
            center(d, CX, 920, 'DOS HORSE RACING', 92, WHITE)
            center(d, CX, 1030, 'Play free on the App Store', 64, GREEN)
        fr.alpha_composite(crt())
        writer(fr)
    return dict(total=TOTAL, cues=cues, ranked=ranked, shown=shown)


def audio(info, path):
    total = info['total']; n = int(total * SR) + SR
    mix = np.zeros(n)
    def put(t, x):
        i = int(t * SR); mix[i:i + len(x)] += x[:max(0, n - i)]
    notes = [57, 61, 64, 69, 64, 61, 59, 62, 66, 71, 66, 62]
    step, tt, k = 0.15, 0.0, 0
    while tt < total:  # quiet chiptune bed
        f = 440 * 2 ** ((notes[k % len(notes)] - 69) / 12)
        put(tt, sq(f, 0.14, 0.045, 0.25, 8))
        if k % 4 == 0:
            put(tt, sq(f / 4, 0.3, 0.055, 0.5, 4))
        tt += step; k += 1
    c = info['cues']
    put(0.0, sq(660, 0.35, 0.2, 0.5, 4)); put(0.12, sq(990, 0.45, 0.2, 0.5, 4))
    for i in range(5):
        put(T_HOOK + 0.18 * i, sq(520 + 60 * i, 0.08, 0.12, 0.5, 12))
    for t0 in range(int(math.ceil(T_LIST_END)) - 3, int(math.ceil(T_LIST_END))):
        put(t0 - (math.ceil(T_LIST_END) - T_LIST_END), sq(880, 0.1, 0.14, 0.5, 10))
    for j in range(8):  # shrink: a falling arpeggio
        put(c['shrink'] + j * 0.06, sq(440 * 2 ** ((84 - 3 * j - 69) / 12), 0.07, 0.1, 0.5, 14))
    for k, m0 in zip(c['moves'], [60, 62, 64]):  # whoosh up + land
        for j in range(5):
            put(k + j * 0.08, sq(440 * 2 ** ((m0 + 2 * j - 69) / 12), 0.06, 0.09, 0.5, 14))
        put(k + FLY, sq(440 * 2 ** ((m0 + 12 - 69) / 12), 0.2, 0.18, 0.5, 6))
    g = c['top2'] - 0.5
    while g < c['land']:  # drum roll
        put(g, sq(98, 0.04, 0.12, 0.5, 40)); g += 0.06
    for j, m in enumerate([72, 76, 79, 84, 79, 84]):
        put(c['land'] + j * 0.12, sq(440 * 2 ** ((m - 69) / 12), 0.25 if j < 5 else 0.6, 0.2, 0.5, 4))
    mix = mix[:int(total * SR)]
    fade = int(0.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.clip(mix, -0.95, 0.95)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--names', required=True, help="five names from the game in Nick's order, best first (comma separated)")
    ap.add_argument('--seed', type=int, default=1, help='shuffles the reading order and sprite colors')
    ap.add_argument('--out', required=True)
    ap.add_argument('--still', type=float, nargs='*')
    a = ap.parse_args()
    pool = names_pool()
    ranked = [s.strip() for s in a.names.split(',')]
    bad = [s for s in ranked if s not in pool or s in SKIP_NAMES]
    if len(ranked) != 5 or len(set(ranked)) != 5 or bad:
        raise SystemExit(f'need 5 different names from the game; not usable: {bad}')
    if a.still:
        want = {round(s * FPS): s for s in a.still}; c = [0]
        def writer(fr):
            if c[0] in want:
                fr.convert('RGB').save(f'{a.out}_{want[c[0]]:.1f}.png')
            c[0] += 1
        print(render(ranked, a.seed, writer)); return
    vid = a.out + '.video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    info = render(ranked, a.seed, lambda fr: ff.stdin.write(fr.convert('RGB').tobytes()))
    ff.stdin.close(); ff.wait()
    wav = a.out + '.wav'
    audio(info, wav)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                    '-movflags', '+faststart', a.out], check=True)
    os.remove(vid); os.remove(wav)
    import json
    print(json.dumps({k: v for k, v in info.items() if k != 'cues'}))


if __name__ == '__main__':
    main()
