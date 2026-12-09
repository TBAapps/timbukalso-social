"""Build captions-en.srt for a video folder from its narration timestamps.
Usage: python3 tools/captions.py 002-purple      (run from channels/small-histories)
Lines break at sentence ends first, then at commas, then at spaces; max ~42 characters; timed to the voice."""
import importlib.util, os, re, sys
folder = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0]]; sys.path.insert(0, folder)
spec = importlib.util.spec_from_file_location('video', folder + '/video.py'); V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
MAX = 42


def fmt(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def pieces(text):
    """(start_index, string) chunks of at most MAX characters"""
    out = []
    for m in re.finditer(r'[^.!?]+[.!?]+["\']?\s*', text):
        s, i0 = m.group(), m.start()
        while len(s.strip()) > MAX:
            cut = max([j + 1 for j in range(MAX // 2, MAX) if s[j] in ',:;'] or [0]) or s.rfind(' ', 0, MAX + 1)
            out.append((i0, s[:cut].strip())); i0 += cut; s = s[cut:]
            while s.startswith(' '): s = s[1:]; i0 += 1
        if s.strip(): out.append((i0, s.strip()))
    return out


cues = []
for k in V.CLIPS:
    text, st = V.SEC[k]['text'], V.SEC[k]['starts']; ps = pieces(text)
    for n, (i, s) in enumerate(ps):
        a = V.OFF[k] + st[i]; b = V.OFF[k] + (st[ps[n + 1][0]] if n + 1 < len(ps) else V.DUR[k])
        cues.append((a, min(b, a + 7), s))
for n in range(len(cues) - 1, 0, -1):                 # never leave a one-word cue on its own
    a, b, s = cues[n]
    if ' ' not in s and len(cues[n - 1][2]) + len(s) < MAX + 8 and a - cues[n - 1][1] < 0.3:
        cues[n - 1] = (cues[n - 1][0], b, cues[n - 1][2] + ' ' + s); del cues[n]
open(folder + '/captions-en.srt', 'w', encoding='utf-8').write('\n\n'.join(f'{n + 1}\n{fmt(a)} --> {fmt(b)}\n{s}' for n, (a, b, s) in enumerate(cues)) + '\n')
print(len(cues), 'cues, last ends', fmt(cues[-1][1]))
