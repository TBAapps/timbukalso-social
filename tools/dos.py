"""DOS Horse Racing vertical short: "Pick your horse!" (draft, Dec 3 2026).

    python3 dos.py --race 13 --label 1 [--fall] --out race.mp4 [--seed 12]
(--race is the running ID that picks the field and winner, never reused; --label is the race number shown that day, 1-4)

Built from the game's own pieces (TBAapps/dos-horses): the 6 horse sprite palettes (2 run frames), lane tag colors,
CRT palette, VT323 font, scanlines + vignette, and a port of src/engine (odds 2-20 to 1, odds-weighted finish order,
the same surge/taper race ticks). Phases: pick your horse (field + FAVORITE tag, no odds shown, + countdown) -> the race -> results -> ending.
Everything important stays in the Shorts/TikTok safe area (x 60-900, y 230-1470). Audio is synthesized 8-bit.
"""
import argparse, math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
DOS_DIR = os.environ.get('DOS_DIR', '/home/claude/dos-horses')
W, H, FPS = 1080, 1920, 30
SAFE_TOP, SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT = 230, 1470, 60, 900
VT = HERE + '/fonts/VT323_400Regular.ttf'
NAVY, PANEL, WHITE, DIM, YELLOW, RED, TRACK, GREEN = (18, 24, 43), (27, 36, 64), (255, 255, 255), (170, 170, 170), (255, 255, 85), (255, 85, 85), (204, 122, 51), (51, 255, 51)
LANE_TAGS = [(51, 85, 221), (255, 214, 51), (204, 122, 51), (221, 102, 34), (255, 153, 51), (51, 170, 51)]
PLACE = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]
PALETTES = ['BrownRedOrange', 'BrownGreenOrange', 'WhitePinkOrange', 'GrayPurple', 'BlackBlue', 'WhiteBlueRed']
CXS = (SAFE_LEFT + SAFE_RIGHT) / 2  # center of the safe area
SKIP_NAMES = {'Hoof Arted', 'French Kiss', 'American Gangster', 'Miss Corona'}  # keep the shorts family friendly


def font(sz):
    return ImageFont.truetype(VT, sz)


def names_pool():
    src = open(DOS_DIR + '/src/engine/horseNames.ts').read()
    block = src[src.index('['):src.index('];')]
    import re
    return [n for n in re.findall(r'"([^"]+)"', block) if n not in SKIP_NAMES]


_SPR = {}


def sprite(i, frame, w):
    key = (i, frame, w)
    if key not in _SPR:
        im = Image.open(f'{DOS_DIR}/assets/horses/{PALETTES[i]}{frame + 1}-removebg-preview.png').convert('RGBA')
        im = im.crop(im.getbbox())
        _SPR[key] = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    return _SPR[key]


# ---- the game's race engine (src/engine/oddsGenerator.ts + raceEngine.ts), seeded ----
def make_field(rnd, n=6):
    names = rnd.sample(names_pool(), n)
    odds = [max(1, round(rnd.uniform(1.5, 20.0))) for _ in names]
    tot = sum(1 / o for o in odds)
    return [dict(id=i, name=nm, odds=o, p=(1 / o) / tot) for i, (nm, o) in enumerate(zip(names, odds))]


def resolve(rnd, field):
    rem, order = field[:], []
    while rem:
        roll = rnd.random() * sum(h['p'] for h in rem)
        pick = rem[-1]
        for h in rem:
            roll -= h['p']
            if roll <= 0:
                pick = h; break
        order.append(pick['id']); rem.remove(pick)
    return order


def race_ticks(rnd, field, order, dur=7.0, fps=12, fallen=None):
    """fallen: {horse id: fall progress 0-1} (the game: pace as if finishing at 85%, then frozen at the fall point)."""
    fallen = fallen or {}
    total = round(dur * fps)
    fin = {hid: total * (0.72 + i * 0.045) + rnd.random() * total * 0.02 for i, hid in enumerate(order)}
    for hid, fp in fallen.items():
        fin[hid] = total * 0.85
    lo, hi = min(h['odds'] for h in field), max(h['odds'] for h in field)
    rng_ = max(hi - lo, 0.01)
    ph = {h['id']: (rnd.random() * 6.283, rnd.random() * 6.283, 0.025 + rnd.random() * 0.02, 0.06 + rnd.random() * 0.03) for h in field}
    ticks = []
    for f in range(total + 1):
        pos = {}
        for h in field:
            ff = min(f, fallen[h['id']] * total) if h['id'] in fallen else f
            base = ff / fin[h['id']]
            amp = 0.035 + (h['odds'] - lo) / rng_ * 0.11
            taper = min(min(1, base / 0.1), 1 if base < 0.85 else max(0, (1 - base) / 0.15))
            p1, p2, f1, f2 = ph[h['id']]
            var = (math.sin(ff * f1 + p1) * 0.65 + math.sin(ff * f2 + p2) * 0.35) * amp * taper
            pos[h['id']] = 1.0 if (h['id'] not in fallen and f >= fin[h['id']]) else max(0, min(0.995, base + var))
        ticks.append(pos)
    return ticks, fps


# ---- drawing helpers ----
def center(d, cx, y, s, sz, fill, shadow=True):
    fo = font(sz); w = d.textlength(s, font=fo)
    if shadow:
        d.text((cx - w / 2 + 5, y + 5), s, font=fo, fill=(0, 0, 0))
    d.text((cx - w / 2, y), s, font=fo, fill=fill)


def fit(s, max_w, sz):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while d.textlength(s, font=font(sz)) > max_w and sz > 20:
        sz -= 4
    return sz


def tag(d, x, y, s, n, col):
    d.rectangle((x, y, x + s, y + s), fill=col, outline=WHITE, width=4)
    fo = font(int(s * 0.9)); w = d.textlength(str(n), font=fo)
    d.text((x + s / 2 - w / 2 + 3, y + s * 0.02 + 3), str(n), font=fo, fill=(0, 0, 0))
    d.text((x + s / 2 - w / 2, y + s * 0.02), str(n), font=fo, fill=WHITE)


_CRT = None


def crt():
    global _CRT
    if _CRT is None:
        o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        for y in range(0, H, 7):
            d.rectangle((0, y, W, y + 2), fill=(0, 0, 0, 55))
        v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
        vd.ellipse((-W * 0.35, -H * 0.2, W * 1.35, H * 1.2), fill=255)
        v = v.filter(ImageFilter.GaussianBlur(160))
        vig = Image.new('RGBA', (W, H), (0, 0, 0, 150)); vig.putalpha(v.point(lambda a: int((255 - a) * 0.6)))
        o.alpha_composite(vig)
        _CRT = o
    return _CRT


def render(label, seed, writer, fall=False):
    rnd = random.Random(seed)
    field = make_field(rnd)
    order = resolve(rnd, field)
    fallen = {}
    if fall:  # Nick, Dec 3: one race a day has a jockey fall (never the winner; the game's DNF)
        frnd = random.Random(seed * 31 + 7)
        fid = frnd.choice(order[1:])
        fallen[fid] = 0.3 + frnd.random() * 0.3
        order = [o for o in order if o != fid]
    ticks, tfps = race_ticks(rnd, field, order, fallen=fallen)
    fall_t = {hid: 8.0 + fp * (len(ticks) - 1) / tfps for hid, fp in fallen.items()}
    win = field[order[0]]
    fav_id = min(field, key=lambda h: (h['odds'], h['id']))['id']  # the race favorite (lowest odds), shown only as a FAVORITE tag
    T_PICK, T_RACE = 0.0, 8.0  # Nick, Dec 3: 2 more seconds to read the names
    RACE_LEN = len(ticks) / tfps
    T_RES = T_RACE + RACE_LEN + 0.6
    T_END = T_RES + 5.2  # Nick, Dec 3: one more second on the winners circle
    total = T_END + 3.2
    icon = Image.open(DOS_DIR + '/assets/icon.png').convert('RGBA').resize((300, 300), Image.LANCZOS)
    m = Image.new('L', icon.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 299, 299), 66, fill=255); icon.putalpha(m)
    lanes_y0, lane_h = 470, 140
    tx0, tx1 = 150, 880  # track x (finish line at tx1)
    spr_w = 136  # Nick, Dec 3: horses at 80% so the race feels longer (track unchanged)
    cues = dict(beeps=[T_RACE - 5.0 + i for i in range(5)], gate=T_RACE, finish=T_RACE + RACE_LEN * 0.76, win=T_RES, falls=list(fall_t.values()))
    INTRO = 1.5  # Nick, Dec 3 (after a TikTok "misinformation" flag): open on a clear "this is a video game" card
    for f in range(int((total + INTRO) * FPS)):
        t = f / FPS
        fr = Image.new('RGBA', (W, H), NAVY + (255,)); d = ImageDraw.Draw(fr)
        if t < INTRO:  # ---- intro card: DOS HORSE RACING / GAMEPLAY
            s_ = min(1, t / 0.25)
            ic = icon.resize((max(1, round(300 * (0.7 + 0.3 * s_))),) * 2, Image.LANCZOS)
            fr.alpha_composite(ic, (round(CXS) - ic.width // 2, 400 + (300 - ic.height) // 2))
            center(d, CXS, 760, 'DOS HORSE RACING', fit('DOS HORSE RACING', 820, 110), WHITE)
            center(d, CXS, 890, 'GAMEPLAY', 150, YELLOW)
            center(d, CXS, 1080, 'A retro horse racing game for iPhone', fit('A retro horse racing game for iPhone', 800, 52), GREEN, shadow=False)
            center(d, CXS, 1150, 'Simulated races. Not real horses or bets.', fit('Simulated races. Not real horses or bets.', 800, 44), DIM, shadow=False)
            fr.alpha_composite(crt())
            writer(fr)
            continue
        t -= INTRO
        if t < T_RACE:  # ---- pick your horse
            blink = (int(t * 2) % 2 == 0)
            center(d, CXS, SAFE_TOP, 'PICK YOUR HORSE!', fit('PICK YOUR HORSE!', 820, 128), YELLOW)
            center(d, CXS, SAFE_TOP + 120, f'RACE {label}', 60, WHITE)
            d.rectangle((SAFE_LEFT, 440, SAFE_RIGHT, 440 + 6 * 128 + 24), fill=(0, 0, 0), outline=WHITE, width=5)
            for i, h in enumerate(field):
                y = 452 + i * 128
                pop = min(1, max(0, (t - 0.15 * i) / 0.25))
                if pop <= 0:
                    continue
                tag(d, SAFE_LEFT + 22, y + 22, 84, i + 1, LANE_TAGS[i])
                sp = sprite(i, int(t * 6) % 2, 150)
                fr.alpha_composite(sp, (SAFE_LEFT + 124, y + 64 - sp.height // 2))
                nm = h['name'].upper()
                # no betting odds on screen (Nick, Dec 3); a small FAVORITE tag marks the race favorite
                fav = h['id'] == fav_id
                d.text((SAFE_LEFT + 290, y + (4 if fav else 14)), nm, font=font(fit(nm, SAFE_RIGHT - 24 - (SAFE_LEFT + 290), 64)), fill=WHITE)
                if fav:
                    d.text((SAFE_LEFT + 292, y + 70), 'FAVORITE', font=font(40), fill=GREEN)
            n = max(1, 5 - int(max(0, t - (T_RACE - 5.0)))) if t >= T_RACE - 5.0 else 5
            msg = f'GATE OPENS IN {n}'
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1255, msg, 88, YELLOW if blink else WHITE)
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1360, 'COMMENT YOUR HORSE #!', 64, WHITE)
        elif t < T_RES:  # ---- the race
            rt = t - T_RACE
            k = min(len(ticks) - 1.0001, rt * tfps)
            i0 = int(k); fr_ = k - i0
            pos = {hid: ticks[i0][hid] * (1 - fr_) + ticks[i0 + 1][hid] * fr_ for hid in ticks[0]}
            ttl = "AND THEY'RE OFF!" if rt < 3.5 else 'DOWN THE STRETCH!'
            center(d, CXS, SAFE_TOP, ttl, fit(ttl, 820, 104), YELLOW)
            d.rectangle((SAFE_LEFT, lanes_y0 - 10, SAFE_RIGHT, lanes_y0 + 6 * lane_h + 10), fill=TRACK, outline=WHITE, width=5)
            crossed = [hid for hid in order if pos[hid] >= 0.999]
            for i, h in enumerate(field):
                y = lanes_y0 + i * lane_h
                if i < 5:
                    d.line((SAFE_LEFT + 5, y + lane_h, SAFE_RIGHT - 5, y + lane_h), fill=(255, 255, 255, 110), width=2)
                tag(d, SAFE_LEFT + 14, y + lane_h / 2 - 34, 68, i + 1, LANE_TAGS[i])
                p = pos[h['id']]
                x = tx0 + p * (tx1 - tx0 - spr_w)
                down = h['id'] in fall_t and t >= fall_t[h['id']]
                if down:
                    sp = sprite(i, 2, spr_w)  # the game's riderless "fallen" pose
                    fr.alpha_composite(sp, (round(x), round(y + lane_h / 2 - sp.height / 2)))
                    fo = font(56); bx = max(tx0, x - 110); by = y + lane_h / 2 - 32
                    d.rectangle((bx - 6, by + 2, bx + d.textlength('DNF', font=fo) + 6, by + 58), fill=(0, 0, 0), outline=RED, width=3)
                    d.text((bx, by), 'DNF', font=fo, fill=RED)
                    continue
                nm = h['name'].upper(); fo = font(44)
                nw = d.textlength(nm, font=fo)
                if x - nw - 8 >= tx0:  # the name trails its horse once there's room, and stays up after the finish (Nick, Dec 3)
                    d.text((x - nw - 8, y + lane_h / 2 - 26), nm, font=fo, fill=WHITE)
                sp = sprite(i, 0 if p >= 0.999 else int(rt * 10 + i) % 2, spr_w)
                fr.alpha_composite(sp, (round(x), round(y + lane_h / 2 - sp.height / 2)))
                if h['id'] in crossed[:3]:
                    pl = crossed.index(h['id']); cx, cy = x + spr_w / 2, y + 26
                    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=PLACE[pl], outline=(0, 0, 0), width=3)
                    fo = font(56); s_ = str(pl + 1); w_ = d.textlength(s_, font=fo)
                    d.text((cx - w_ / 2, cy - 33), s_, font=fo, fill=(0, 0, 0))
            d.rectangle((tx1, lanes_y0 - 5, tx1 + 8, lanes_y0 + 6 * lane_h + 5), fill=WHITE)
            runners = [h for h in field if h['id'] in order]
            lead = max(runners, key=lambda h: (pos[h['id']], -order.index(h['id'])))
            li = lead['id']
            msg = f"#{li + 1} {lead['name'].upper()} LEADS!" if not crossed else f"#{crossed[0] + 1} {field[crossed[0]]['name'].upper()} WINS IT!"
            for fid_, ft in fall_t.items():
                if ft <= t < ft + 2.2 and not crossed:
                    msg = f"OH NO! #{fid_ + 1} {field[fid_]['name'].upper()} HAS FALLEN!"
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1340, msg, fit(msg, 780, 72), RED if msg.startswith('OH NO') else WHITE)
        elif t < T_END:  # ---- results
            rt = t - T_RES
            center(d, CXS, SAFE_TOP, f"#{win['id'] + 1} WINS!", 150, YELLOW)
            nm = win['name'].upper()
            center(d, CXS, SAFE_TOP + 150, nm, fit(nm, 820, 96), WHITE)
            sp = sprite(win['id'], int(t * 6) % 2, 420)
            bob = math.sin(t * 6) * 8
            fr.alpha_composite(sp, (round(CXS - sp.width / 2), round(560 + bob)))
            d.rectangle((SAFE_LEFT, 900, SAFE_RIGHT, 1180), fill=(0, 0, 0), outline=WHITE, width=5)
            for j in range(3):
                h = field[order[j]]
                y = 922 + j * 84
                d.ellipse((SAFE_LEFT + 28, y + 6, SAFE_LEFT + 88, y + 66), fill=PLACE[j], outline=(0, 0, 0), width=3)
                w_ = d.textlength(str(j + 1), font=font(56)); d.text((SAFE_LEFT + 58 - w_ / 2, y + 3), str(j + 1), font=font(56), fill=(0, 0, 0))
                tag(d, SAFE_LEFT + 110, y + 8, 56, h['id'] + 1, LANE_TAGS[h['id']])
                s_ = h['name'].upper()
                d.text((SAFE_LEFT + 190, y + 4), s_, font=font(fit(s_, 560, 64)), fill=WHITE)
            for fid_ in fall_t:
                s_ = f"#{fid_ + 1} {field[fid_]['name'].upper()}: DNF"
                center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1192, s_, fit(s_, 780, 52), RED, shadow=False)
            if rt > 0.8:
                center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1262, 'DID YOU PICK', 84, YELLOW)
                center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1340, 'THE WINNER TODAY?', 84, YELLOW)
        else:  # ---- ending
            e = min(1, (t - T_END) / 0.4)
            center(d, CXS, SAFE_TOP, 'SUBSCRIBE FOR A', 100, YELLOW)
            center(d, CXS, SAFE_TOP + 100, 'RACE EVERY DAY!', 100, YELLOW)
            ic = icon.resize((max(1, round(300 * (0.6 + 0.4 * e))),) * 2, Image.LANCZOS)
            fr.alpha_composite(ic, (480 - ic.width // 2, 560 + (300 - ic.height) // 2))
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 920, 'DOS HORSE RACING', 92, WHITE)
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1030, 'Play free on the App Store', 64, GREEN)
            center(d, (SAFE_LEFT + SAFE_RIGHT) / 2, 1110, 'Simulated money. Just for fun.', 48, DIM, shadow=False)
        if t < T_END:  # a gameplay tag on every frame until the ending card
            center(d, CXS, 1428, 'DOS HORSE RACING GAMEPLAY', 40, DIM, shadow=False)
        fr.alpha_composite(crt())
        writer(fr)
    cues = {k: ([x + INTRO for x in v] if isinstance(v, list) else v + INTRO) for k, v in cues.items()}
    return dict(total=total + INTRO, cues=cues, winner=win['name'], winner_no=win['id'] + 1, odds=win['odds'],
                field=[(h['id'] + 1, h['name'], h['odds']) for h in field], order=[o + 1 for o in order],
                fallen=[(fid_ + 1, field[fid_]['name']) for fid_ in fall_t])


# ---- 8-bit audio ----
SR = 44100


def sq(freq, dur, vol=0.25, duty=0.5, decay=6.0):
    t = np.arange(int(dur * SR)) / SR
    w = np.where((t * freq) % 1 < duty, 1.0, -1.0)
    return w * vol * np.exp(-t * decay)


def audio(info, path):
    total = info['total']; n = int(total * SR) + SR
    mix = np.zeros(n)
    def put(t, x):
        i = int(t * SR); mix[i:i + len(x)] += x[:max(0, n - i)]
    # quiet chiptune bed: an arpeggio loop
    notes = [57, 61, 64, 69, 64, 61, 59, 62, 66, 71, 66, 62]
    step, tt, k = 0.15, 0.0, 0
    while tt < total:
        f = 440 * 2 ** ((notes[k % len(notes)] - 69) / 12)
        put(tt, sq(f, 0.14, 0.05, 0.25, 8))
        if k % 4 == 0:
            put(tt, sq(f / 4, 0.3, 0.06, 0.5, 4))
        tt += step; k += 1
    for b in info['cues']['beeps']:
        put(b, sq(880, 0.12, 0.18, 0.5, 10))
    put(info['cues']['gate'], sq(1320, 0.5, 0.22, 0.5, 3))
    g = info['cues']['gate'] + 0.3
    while g < info['cues']['win'] - 0.4:  # hoofbeats
        put(g, sq(110, 0.05, 0.12, 0.5, 40)); put(g + 0.11, sq(98, 0.05, 0.1, 0.5, 40))
        g += 0.26
    for ft in info['cues'].get('falls', []):
        put(ft, sq(70, 0.25, 0.3, 0.5, 10)); put(ft + 0.05, sq(55, 0.3, 0.25, 0.5, 8))
        for j, m in enumerate([67, 63, 60, 55]):
            put(ft + 0.15 + j * 0.13, sq(440 * 2 ** ((m - 69) / 12), 0.12, 0.16, 0.5, 6))
    w0 = info['cues']['win']
    for j, m in enumerate([72, 76, 79, 84, 79, 84]):
        put(w0 + j * 0.12, sq(440 * 2 ** ((m - 69) / 12), 0.25 if j < 5 else 0.6, 0.2, 0.5, 4))
    mix = mix[:int(total * SR)]
    fade = int(0.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.clip(mix, -0.95, 0.95)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--race', type=int, default=1)
    ap.add_argument('--seed', type=int)
    ap.add_argument('--fall', action='store_true', help="a jockey falls (one race a day; Nick, Dec 3)")
    ap.add_argument('--label', type=int, help='race number shown on screen that day (1-4); defaults to --race')
    ap.add_argument('--out', required=True)
    ap.add_argument('--still', type=float, nargs='*')
    a = ap.parse_args()
    seed = a.seed if a.seed is not None else a.race * 7919
    label = a.label if a.label is not None else a.race
    if a.still:
        want = {round(s * FPS): s for s in a.still}; c = [0]
        def writer(fr):
            if c[0] in want:
                fr.convert('RGB').save(f'{a.out}_{want[c[0]]:.1f}.png')
            c[0] += 1
        print(render(label, seed, writer, a.fall)); return
    vid = a.out + '.video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    info = render(label, seed, lambda fr: ff.stdin.write(fr.convert('RGB').tobytes()), a.fall)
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
