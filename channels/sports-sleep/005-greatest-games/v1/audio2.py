"""audio2.py -> video 1 narration, take 2 (Nick's Dec 27 notes).
  python3 audio2.py OUT.m4a [first_piece last_piece]
Per piece: pick the take (remade in ../005v1-voice2/p4NN.mp3, else the kept ../005v1-voice/pNN.mp3),
shape its pauses by the script (tools/shape_pauses.py: mid-sentence <=0.12 s, comma <=0.30 s, sentence +0.20 s),
cut off the read-in line of a remade piece (everything up to the 1.6 s marker pause), trim edge silence.
Joins: 0.95 s (same as a paragraph pause inside a piece); 2.0 s before a piece that starts a game.
Voice leveled slowly (dynaudnorm, ~15 s window) so a piece never starts louder or quieter than the last one ended.
Mix: 1.0 s of fire before the first word (Nick: at most 1 s), fire under everything, 20% lower once the story starts,
embers from the start of the close."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/home/claude/timbukalso-social/channels/sports-sleep/tools')
from shape_pauses import shape, silences, SR
V1 = '/home/claude/sports-sleep/005v1-voice'; V2 = '/home/claude/sports-sleep/005v1-voice2'; WD = '/home/claude/sports-sleep/005v1-words'
P = json.load(open('voice_pieces.json')); S = json.load(open('take2_send.json'))
OUT = sys.argv[1]; A, B = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(P) - 1)
PICK = json.load(open('take2_pick.json'))  # piece -> file index of the chosen take ("400" style) or "old"
LEAD, GAP, GAME_GAP, HOLD = 1.0, 0.95, 2.0, 20.0

def load(fn):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).copy()
def trim(a):
    s = silences(a, db=-45, mind=0.05); st, en = 0, len(a)
    if s and s[0][0] <= 0.01: st = int(max(0, s[0][1] - 0.03) * SR)
    if s and s[-1][1] >= len(a) / SR - 0.02: en = int(min(len(a) / SR, s[-1][0] + 0.08) * SR)
    return a[st:en]

# sentences remade on their own and swapped in (offense said "awfence", Nick Dec 27): offense_fix.json
FIX = [f for f in json.load(open('offense_fix.json')) if 'file' in f]
# names said naturally, no hyphens (Nick Dec 28): name_fix.json; where a sentence is in both, the name version wins
NAMES = [f for f in json.load(open('name_fix.json')) if 'file' in f]
FIX = [f for f in FIX if (f['piece'], f['old']) not in {(g['piece'], g['old']) for g in NAMES}] + NAMES
def rms(x):
    fr = x[:len(x) // 2400 * 2400].reshape(-1, 2400); r = np.sqrt((fr ** 2).mean(1)); r = r[r > 0.01]
    return np.sqrt((r ** 2).mean()) if len(r) else 0.05
def splice(n, a):
    T = shape.tokens; M = shape.bmap
    todo = []
    for f in [f for f in FIX if f['piece'] == n]:
        words = f['old'].split(); hit = [i for i in range(len(T) - len(words) + 1) if [t[0] for t in T[i:i + len(words)]] == words]
        if not hit: print('  SPLICE: sentence not found', f['old'][:50]); continue
        todo.append((hit[0], hit[0] + len(words) - 1, f))
    for i0, i1, f in sorted(todo, key=lambda x: -x[0]):  # last first, so earlier positions stay right
        def near(k):  # a boundary the pause matching missed: the pause nearest its estimated time
            if k < 0: return (0.0, 0.0)  # the sentence starts the piece
            if k in M: return M[k]
            t = shape.tshaped[k]; c = [x for x in silences(a, mind=0.15) if abs((x[0] + x[1]) / 2 - t) < 1.0]
            if not c: return None
            x = min(c, key=lambda x: abs((x[0] + x[1]) / 2 - t)); print(f'  SPLICE: pause found by time for boundary {k} ({x[1]-x[0]:.2f} s, {abs((x[0]+x[1])/2-t):.2f} s off)'); return x
        b0, b1 = near(i0 - 1), ((len(a) / SR, len(a) / SR) if i1 == len(T) - 1 else near(i1))  # a sentence that ends the piece runs to the end
        if b0 is None or b1 is None: print('  SPLICE: no pause found around', f['old'][:50]); continue
        r0, r1 = int(b0[1] * SR), int(b1[0] * SR)
        c = load(f['file']); d = len(c) / SR
        cut = max([x for x in silences(c, mind=0.6) if x[1] < d - 0.3], key=lambda x: x[1] - x[0])  # the read-in pause
        c = trim(c[int(cut[1] * SR):]); parts_, pos = [], 0
        for s0, e0 in silences(c, mind=0.3):  # pauses inside the new sentence: commas at most 0.3 s
            if s0 < 0.02 or e0 > len(c) / SR - 0.02: continue
            si, ei = int(s0 * SR), int(e0 * SR); h = int(0.15 * SR); parts_.append(c[pos:si + h]); pos = ei - h
        parts_.append(c[pos:]); c = np.concatenate(parts_)
        c = c * (rms(np.concatenate([a[max(0, r0 - 6 * SR):r0], a[r1:r1 + 6 * SR]])) / rms(c))
        a = np.concatenate([a[:r0], c, a[r1:]]); print(f'  swapped in: {f["new"][:60]}')
    return a

# Pieces go straight to disk one at a time (a whole video in memory is several GB and got killed).
TMP = OUT + '.work'; import os; os.makedirs(TMP, exist_ok=True)
def db(x):
    fr = x[:len(x) // 2400 * 2400].reshape(-1, 2400); r = np.sqrt((fr ** 2).mean(1) + 1e-12); r = r[r > 10 ** (-40 / 20)]
    return 20 * np.log10(np.sqrt((r ** 2).mean())) if len(r) else -60
vraw = open(f'{TMP}/voice.f32', 'wb'); vraw.write(np.zeros(int(LEAD * SR), np.float32).tobytes())
pos = int(LEAD * SR); starts = []; prev_tail = None; last_len = 0
for n in range(A, B + 1):
    k = PICK.get(str(n), 'old')
    if k == 'old':
        a = load(f'{V1}/p{n:02d}.mp3'); text = json.load(open('voice_pieces_take1.json'))[n]['tts']; w = f'{WD}/w{400 + n}.json'
    else:
        a = load(f'{V2}/p{k}.mp3'); text = S[str(n)]['text']; w = f'{WD}/w{k}.json'
    a, rep = shape(a, text, json.load(open(w))['chunks'])
    a = splice(n, a)
    if k != 'old' and S[str(n)]['warm']:
        cut = [e for s, e in silences(a, mind=1.3) if s < 30][0]; a = a[int(cut * SR):]
    a = trim(a)
    # loudness match at the join: the start is brought to the level the last piece ended on, easing back over 20 s
    g = 0.0
    if prev_tail is not None:
        g = float(np.clip(db(prev_tail) - db(a[:8 * SR]), -5, 5))
        L = min(len(a), 20 * SR); a[:L] *= (10 ** (np.linspace(g, 0, L) / 20)).astype(np.float32)
        gap = GAME_GAP if P[n]['team_start'] else GAP
        vraw.write(np.zeros(int(gap * SR), np.float32).tobytes()); pos += int(gap * SR)
    starts.append(pos / SR); vraw.write(a.astype(np.float32).tobytes()); pos += len(a)
    prev_tail = a[-8 * SR:].copy(); last_len = len(a)
    print(f'p{n:02d} take {k}: {len(a) / SR / 60:.2f} min, join {g:+.1f} dB, pauses fixed {rep}', flush=True)
    del a
vraw.close()
# Nick, Dec 28: whole video at 142 words a minute overall, slowed evenly (never by adding pauses)
TARGET_WPM = 142
words = sum(len(P[n]['text'].split()) for n in range(A, B + 1))
talk = starts[-1] + last_len / SR - starts[0]
wpm1 = words / (talk / 60); TEMPO = TARGET_WPM / wpm1   # below 1 = slower
print(f'pace before slowing: {wpm1:.1f} wpm -> tempo {TEMPO:.4f} -> {TARGET_WPM} wpm')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', f'{TMP}/voice.f32',
                '-af', f'rubberband=tempo={TEMPO}:pitchq=quality,dynaudnorm=f=1000:g=15:p=0.9:m=3:s=0',
                '-f', 'f32le', f'{TMP}/voice2.f32'], check=True)
starts = [x / TEMPO for x in starts]; talk_end = starts[-1] + last_len / SR / TEMPO
voice = np.memmap(f'{TMP}/voice2.f32', np.float32, 'r')
if len(sys.argv) > 4: subprocess.run(['cp', f'{TMP}/voice2.f32', sys.argv[4]])
N = len(voice) + int((HOLD if B == len(P) - 1 else 3) * SR)

def load_clip(fn, lufs=-33.0):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-af', f'loudnorm=I={lufs}:TP=-6:LRA=11', '-ac', '1',
                                         '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
def chain(clips, n, path, xf=2.0):
    X = int(xf * SR); out = np.memmap(path, np.float32, 'w+', shape=(n + max(len(c) for c in clips),)); p = 0; k = 0
    r = np.linspace(0, 1, X, dtype=np.float32)
    while p < n:
        c = clips[k % len(clips)].copy(); c[:X] *= r; c[-X:] *= r[::-1]
        e = min(len(out), p + len(c)); out[p:e] += c[:e - p]; p += len(c) - X; k += 1
    out.flush(); return out
T = '/home/claude/sports-sleep/tests/'
fire = chain([load_clip(T + f) for f in ['Fire sound 2.mp3', 'fire_extra_20.mp3', 'Fire sound 1.mp3', 'fire_extra_22.mp3', 'fire_extra_21.mp3', 'fire_extra_23.mp3']], N, f'{TMP}/fire.f32')
close = B == len(P) - 1
if close: emb = chain([load_clip(T + 'Fire sound 3.mp3')], N, f'{TMP}/embers.f32'); e0 = starts[-1] - 0.5
story = starts[1] - 1.0 if A == 0 and len(starts) > 1 else 0.0
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '96k', OUT],
                       stdin=subprocess.PIPE)
CH = 60 * SR
for c0 in range(0, N, CH):
    c1 = min(N, c0 + CH); t = np.arange(c0, c1, dtype=np.float64) / SR
    lvl = np.interp(t, [0, 1.0, max(story, 1.0), max(story, 1.0) + 4, talk_end, talk_end + 4, N / SR - 1, N / SR],
                    [0, 1, 1, 0.8, 0.8, 1, 1, 0]).astype(np.float32)
    f = np.asarray(fire[c0:c1])
    if close:
        wv = np.clip((t - e0) / 6.0, 0, 1).astype(np.float32); f = f * (1 - wv) + np.asarray(emb[c0:c1]) * wv
    v = np.zeros(c1 - c0, np.float32); vv = np.asarray(voice[c0:min(c1, len(voice))]); v[:len(vv)] = vv
    enc.stdin.write((v + f * lvl).astype(np.float32).tobytes())
enc.stdin.close(); enc.wait()
json.dump({'pieces': list(range(A, B + 1)), 'starts': starts, 'lead': LEAD, 'tempo': TEMPO}, open(OUT + '.starts.json', 'w'))
subprocess.run(['rm', '-rf', TMP])
print('length %.1f min; piece starts (min):' % (N / SR / 60), ' '.join('%d:%02d' % (s // 60, s % 60) for s in starts))
