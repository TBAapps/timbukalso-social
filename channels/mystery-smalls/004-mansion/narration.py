"""Narration for Twistories 004 (Spreckels Mansion). Voice Bill, eleven-v4, stability 0.35, timestamps.
Text of record = script.md narration sections (draft 6c, content settled by Nick Dec 22 2026, 10:00 pm).
Chunks are whole paragraphs packed to 2,000-2,900 characters (long texts are sent to the voice as files).
tts/cNN.txt = text sent to the voice; tts/chunks.json = which script paragraphs each chunk holds."""
import re, json, hashlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
def paragraphs():
    s = open(os.path.join(HERE, 'script.md')).read()
    body = s[s.index('## 0. NOTE'):s.index('## Where each part comes from')]
    out = []; sec = None
    for block in body.split('\n\n'):
        b = block.strip()
        if not b or b == '---': continue
        if b.startswith('## '): sec = b[3:].split('.')[0].strip(); continue
        if b.startswith('(Written by Nick'): continue
        out.append((sec, b))
    return out
def tts(t):
    t = t.replace('7am.', '7 a.m.').replace('7am', '7 a.m.').replace('call or text 988', 'call or text nine eight eight')
    return t
def chunks(maxc=2900, minc=2000):
    ps = paragraphs(); res = []; cur = []; n = 0
    for sec, p in ps:
        if cur and n + len(p) + 2 > maxc and n >= minc: res.append(cur); cur = []; n = 0
        cur.append((sec, p)); n += len(p) + 2
    if cur:
        if n < minc and res: res[-1] += cur
        else: res.append(cur)
    return res
if __name__ == '__main__':
    cs = chunks(); meta = []
    for i, c in enumerate(cs):
        txt = '\n\n'.join(tts(p) for _, p in c); f = os.path.join(HERE, 'tts', 'c%02d.txt' % i); open(f, 'w').write(txt)
        h = hashlib.sha256(txt.encode()).hexdigest()
        meta.append({'chunk': 'c%02d' % i, 'chars': len(txt), 'words': len(txt.split()), 'sections': sorted(set(s for s, _ in c), key=lambda x: (len(x), x)), 'sha256': h, 'first': txt[:60]})
        print('c%02d' % i, len(txt), meta[-1]['sections'], 'sha256:%s:%s' % (h, f))
    json.dump(meta, open(os.path.join(HERE, 'tts', 'chunks.json'), 'w'), indent=1)
    print(len(cs), 'chunks', sum(m['chars'] for m in meta), 'chars', sum(m['words'] for m in meta), 'words')
