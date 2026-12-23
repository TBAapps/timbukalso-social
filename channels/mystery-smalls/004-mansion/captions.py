"""captions.py (copied from 003): write captions-en.srt from the voice timings (one or two lines of up to 42 characters, cut at sentence ends and commas where possible)."""
import sys, os
sys.argv = [sys.argv[0], 'x']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video as V, json
HERE = V.HERE


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}'


out = []; n = 0
for k in V.CLIPS:
    raw = json.load(open(HERE + f'audio/{k}.json'))
    ch = ''.join(c for s in raw for c in s['characters']); st = [t for s in raw for t in s['character_start_times_seconds']]; en = [t for s in raw for t in s['character_end_times_seconds']]
    words = []; i = 0
    while i < len(ch):
        if ch[i].isspace(): i += 1; continue
        j = i
        while j < len(ch) and not ch[j].isspace(): j += 1
        words.append((ch[i:j], st[i], en[j - 1])); i = j
    cue = []
    def flush():
        global n
        if not cue: return
        text = ' '.join(w for w, _, _ in cue).replace('a.m..', 'a.m.'); a = V.OFF[k] + cue[0][1]; b = V.OFF[k] + cue[-1][2] + 0.15
        if len(text) > 42:                                   # split into two balanced lines
            ws = text.split(); best = min(range(1, len(ws)), key=lambda q: abs(len(' '.join(ws[:q])) - len(' '.join(ws[q:]))))
            text = ' '.join(ws[:best]) + '\n' + ' '.join(ws[best:])
        n += 1; out.append(f'{n}\n{ts(a)} --> {ts(b)}\n{text}\n'); cue.clear()
    for w in words:
        ln = len(' '.join(x for x, _, _ in cue)) + len(w[0]) + 1
        if cue and (ln > 78 or (cue[-1][0][-1] in '.?!"' and ln > 30) or (cue[-1][0][-1] in ',:;' and ln > 56)): flush()
        cue.append(w)
    flush()
# no caption may run past the start of the next one
import re as _re
def _sec(x): h, m, r = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(r.replace(',', '.'))
for i in range(len(out) - 1):
    a = out[i].split('\n'); b0 = out[i + 1].split('\n')[1].split(' --> ')[0]; s0, e0 = a[1].split(' --> ')
    if _sec(e0) > _sec(b0) - 0.02: a[1] = s0 + ' --> ' + ts(_sec(b0) - 0.02); out[i] = '\n'.join(a)
open(HERE + 'captions-en.srt', 'w').write('\n'.join(out)); print(n, 'captions; last ends', out[-1].split('\n')[1])
