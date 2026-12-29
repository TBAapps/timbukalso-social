"""Burned-in captions for the sleep videos. captions.py WORDS.json SCRIPT.txt OUT.ass [offset_s]
WORDS.json: fal whisper result with chunk_level word. SCRIPT.txt: the spoken script text (real spellings).
The words shown are always the script's; whisper only supplies the timing. Lines end at a sentence end, or at a comma
once a line has 40 characters, or before 68 characters."""
import json, re, sys, difflib, bisect
W_, S_, OUT = sys.argv[1:4]; OFF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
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
    j = bisect.bisect(idx, i); a = t[idx[max(j - 1, 0)]]; b = t[idx[min(j, len(idx) - 1)]]; return (a[1], b[0])
lines, cur = [], []
for i in range(idx[0], idx[-1] + 1):
    nxt = len(' '.join(S[k] for k in cur + [i]))
    if cur and nxt > 68: lines.append(cur); cur = []
    cur.append(i); L = len(' '.join(S[k] for k in cur))
    if re.search(r'[.?!]["\')]*$', S[i]) or (re.search(r'[,;:]$', S[i]) and L > 40): lines.append(cur); cur = []
if cur: lines.append(cur)
def ts(x): x = max(0, x + OFF); return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
ev = []
for k, L in enumerate(lines):
    a = tm(L[0])[0]; b = tm(L[-1])[1] + 0.35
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
