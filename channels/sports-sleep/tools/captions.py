"""Burned-in captions (Dec 28: long phrases split into balanced lines, no one-word orphans) for the sleep videos. captions.py WORDS.json SCRIPT.txt OUT.ass [offset_s]
WORDS.json: fal whisper result with chunk_level word. SCRIPT.txt: the spoken script text (real spellings).
The words shown are always the script's; whisper only supplies the timing. Lines end at a sentence end, or at a comma
once a line has 40 characters, or before 68 characters."""
import json, re, sys, difflib, bisect
W_, S_, OUT = sys.argv[1:4]; OFF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
START = 0 if len(sys.argv) > 5 and sys.argv[5].startswith('from0') else None
LEAD = float(sys.argv[5].split(':')[1]) if START is not None and ':' in sys.argv[5] else None  # from0:1.0 = the voice starts at 1.0 s  # from0: caption the script from its first word even if whisper missed it
S = open(S_).read().split()
d = json.load(open(W_)); ch = (d.get('result') or d['jobs'][0]['result'])['chunks']
W = [(re.sub(r'[^a-z0-9]', '', c['text'].lower()), c['timestamp']) for c in ch if c['timestamp'][0] is not None]
n = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
sm = difflib.SequenceMatcher(None, [n(w) for w in S], [w for w, _ in W], autojunk=False)
t = {}
for b in sm.get_matching_blocks():
    for k in range(b.size): t[b.a + k] = W[b.b + k][1]
idx = sorted(t)
def tm(i):
    if i in t: return t[i]
    j = bisect.bisect(idx, i); lo, hi = idx[max(j - 1, 0)], idx[min(j, len(idx) - 1)]
    if hi == lo: return t[lo]
    a, b = t[lo][1], t[hi][0]; d = (b - a) / (hi - lo)  # unmatched words (e.g. numbers heard as digits) share the gap evenly
    return (a + d * (i - lo - 1), a + d * (i - lo))
phr, cur = [], []
for i in range(idx[0] if START is None else START, idx[-1] + 1):
    cur.append(i); L = len(' '.join(S[k] for k in cur))
    initial = re.fullmatch(r'[A-Z]\.', S[i])  # D. D. Lewis is not a sentence end
    if (re.search(r'[.?!]["\')]*$', S[i]) and not initial) or (re.search(r'[,;:]$', S[i]) and L > 40): phr.append(cur); cur = []
if cur: phr.append(cur)
mg = []  # a one-word sentence ("Seven.", "Chuck.") joins the line before it when it fits, so nothing flashes by alone
for P in phr:
    if mg and len(P) == 1 and len(' '.join(S[k] for k in mg[-1] + P)) <= 68: mg[-1] = mg[-1] + P
    else: mg.append(P)
phr = mg
lines = []
for P in phr:  # a phrase longer than 68 characters is split into balanced lines (no one-word orphans)
    L = len(' '.join(S[k] for k in P)); n = -(-L // 68)
    if n == 1: lines.append(P); continue
    cuts, acc, tgt = [], 0, L / n
    for j, k in enumerate(P[:-1]):
        acc += len(S[k]) + 1
        if acc >= tgt * (len(cuts) + 1) and len(cuts) < n - 1: cuts.append(j + 1)
    b = [0] + cuts + [len(P)]
    lines += [P[b[q]:b[q + 1]] for q in range(len(b) - 1) if b[q + 1] > b[q]]
def ts(x): x = max(0, x + OFF); return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
ev = []
for k, L in enumerate(lines):
    a = tm(L[0])[0]; b = tm(L[-1])[1] + 0.35
    if k == 0 and START is not None and LEAD is not None: a = LEAD  # whisper often misses the very first words
    if k == 0 and b <= a + 0.5 and len(lines) > 1: b = tm(lines[1][0])[0] - 0.05
    if k + 1 < len(lines): b = min(b, tm(lines[k + 1][0])[0] - 0.05)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(180,180)}}{' '.join(S[i] for i in L)}")
HDR = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Lora,60,&H0094A8BE,&H0094A8BE,&H00080A0C,&H90000000,0,0,0,0,100,100,0.5,0,1,3.2,2.5,2,90,90,95,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(OUT, 'w').write(HDR + '\n'.join(ev) + '\n'); print(len(ev), 'lines')
