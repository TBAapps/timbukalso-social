"""Rebuild narration.py from script.md: one voice chunk per ~1200 characters, split at paragraphs.
Chunk names: s<section>, or s<section><letter> when a section needs more than one chunk; 'close' = Charles's closing lines."""
import re
t = open('script.md').read().split('# SOURCES AND CHECKS')[0]
body = t[t.index('## 1. COLD OPEN'):]
out = []
for sec in re.split(r'^## ', body, flags=re.M)[1:]:
    h, _, b = sec.partition('\n'); num = int(h.split('.')[0])
    paras = [p.strip().replace('\n', ' ') for p in b.strip().split('\n\n') if p.strip() and not p.startswith('TITLE CARD') and p.strip() != '---']
    close = None
    if num == 15: close = paras.pop()                      # Charles's closing lines are their own chunk
    chunks = []; cur = ''
    for p_ in paras:
        if cur and len(cur) + len(p_) > 1200: chunks.append(cur); cur = p_
        else: cur = (cur + ' ' + p_).strip()
    if cur: chunks.append(cur)
    for i, c in enumerate(chunks):
        out.append((f's{num:02d}' if len(chunks) == 1 else f's{num:02d}{"abcdef"[i]}', c))
    if close: out.append(('close', close))
with open('narration.py', 'w') as f:
    f.write('"""Narration for 008, split into chunks for the voice (text of record). Voice Bill, eleven-v4, stability 0.35."""\nSECTIONS = [\n')
    for k, c in out: f.write(f'({k!r}, {c!r}),\n')
    f.write(']\n')
for k, c in out: print(k, len(c), c[:50].replace('\n', ' '), '...', c[-40:])
