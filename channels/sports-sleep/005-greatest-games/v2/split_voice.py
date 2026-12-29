"""005 video 2: split script-video-2.md into voice pieces (<= LIMIT chars), at paragraph breaks.
Piece 0 = intro only; the close = its own last piece; each game starts a new piece when the current one is over 60% full.
Writes voice_pieces.json [{n, text, tts, arts:[[art_id, char_offset]], team_start}]"""
import re, json
LIMIT = 4800
src = open('../script-video-2.md').read()
src = src[src.index('## '):]  # skip header
PR = json.load(open('../pronounce.json'))
paras = []  # (text, arts, sec_kind) sec_kind: None / 'game' / 'intro' / 'close'
pend = []; sec = None; pause_next = False
for block in src.split('\n\n'):
    b = block.strip()
    if not b: continue
    if b.startswith('## '):
        t = b[3:]
        sec = 'intro' if t == 'The fireplace' else ('close' if t.startswith('Back by the fire') else 'game'); continue
    if b.startswith('<#2.0#>'):
        pause_next = True; b = b[len('<#2.0#>'):].strip()
        if not b: continue
    arts = re.findall(r'\[art (\w+):', b)
    spoken = re.sub(r'\[.*?\]', '', b, flags=re.S).strip()
    pend += arts
    if spoken:
        paras.append([' '.join(spoken.split()), pend, sec, pause_next]); pend = []; sec = None; pause_next = False
pieces = []; cur = []
def flush():
    if cur: pieces.append(cur[:]); cur.clear()
for p in paras:
    size = sum(len(x[0]) + 9 for x in cur)
    force = p[2] in ('close',) or (p[2] == 'game' and pieces == [] )
    if cur and (size + len(p[0]) > LIMIT or force or (p[2] == 'game' and size > LIMIT * 0.6)):
        flush()
    cur.append(p)
flush()
out = []
for i, pc in enumerate(pieces):
    text = ''; tts = ''; arts = []
    for j, (t, a, s, pz) in enumerate(pc):
        for x in a: arts.append([x, len(text)])
        if j: text += '\n\n'; tts += ' <#2.0#> ' if (s == 'game' or pz) else ' <#0.8#> '
        text += t; tts += t
    for a_, b_ in PR.items():
        tts = re.sub(r'\b' + re.escape(a_) + r'\b', b_, tts)
    out.append({'n': i, 'text': text, 'tts': tts, 'arts': arts, 'team_start': pc[0][2] == 'game'})
json.dump(out, open('voice_pieces.json', 'w'), indent=1)
print(len(out), 'pieces', [len(o['tts']) for o in out])
print('chars', sum(len(o['tts']) for o in out), 'art cues', sum(len(o['arts']) for o in out))
print('starts:', [(o['n'], o['text'][:30]) for o in out if o['team_start']])
