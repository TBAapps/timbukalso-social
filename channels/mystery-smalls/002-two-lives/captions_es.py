"""Spanish subtitles for Twistories 002: one Spanish line per narrated sentence (es_text.py), timed to the English voice.
Run: python3 captions_es.py   (writes captions-es.srt)."""
import math, re, sys
sys.argv = sys.argv[:1] + ['x']
import video as V
from es_text import ES


def fmt(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def split(t, k):
    if k <= 1: return [t]
    words = t.split(); target = len(t) / k; best = None
    for i in range(1, len(words)):
        pos = len(' '.join(words[:i])); prev = words[i - 1]
        cost = abs(pos - target) + (-8 if prev[-1] in ',:;.»' else 0) + (8 if len(prev.strip('«»,.:;')) <= 3 else 0)
        if best is None or cost < best[0]: best = (cost, i)
    i = best[1]; return [' '.join(words[:i])] + split(' '.join(words[i:]), k - 1)


def two(p):
    a = split(p, 2)
    if max(len(x) for x in a) <= 42: return a
    w = p.split(); i = min(range(1, len(w)), key=lambda q: max(len(' '.join(w[:q])), len(' '.join(w[q:]))))   # too long: balance instead
    return [' '.join(w[:i]), ' '.join(w[i:])]


out = []
for k in V.CLIPS:
    text, st = V.SEC[k]['text'], V.SEC[k]['starts']
    ms = list(re.finditer(r'[^.!?]+[.!?]+["\']?\s*', text)); assert len(ms) == len(ES[k]), (k, len(ms), len(ES[k]))
    for n, (m, es) in enumerate(zip(ms, ES[k])):
        a = V.OFF[k] + st[m.start()]; b = V.OFF[k] + (st[ms[n + 1].start()] if n + 1 < len(ms) else V.DUR[k])
        parts = split(es, max(1, math.ceil(len(es) / 80))); tot = sum(len(p) for p in parts); c = a
        for p in parts:
            d = (b - a) * len(p) / tot
            out.append((c, c + d, '\n'.join([p] if len(p) <= 42 else two(p)))); c += d
open(V.HERE + 'captions-es.srt', 'w', encoding='utf-8').write('\n\n'.join(f'{i + 1}\n{fmt(a)} --> {fmt(b)}\n{s}' for i, (a, b, s) in enumerate(out)) + '\n')
print(len(out), 'cues, ends', fmt(out[-1][1]))
