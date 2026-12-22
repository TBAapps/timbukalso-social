"""split script parts into spoken pieces <= LIMIT chars at paragraph breaks (section breaks preferred).
writes voice_pieces.json: [{n, text, arts:[(art_id, char_offset_in_piece)]}]"""
import re, glob, json
LIMIT = 4800
paras = []  # (text, arts_before, is_section_start)
for f in sorted(glob.glob('parts/*.md')):
    pend = []; sec = False
    for block in open(f).read().split('\n\n'):
        b = block.strip()
        if not b: continue
        if b.startswith('## '): sec = True; continue
        arts = re.findall(r'\[art (\w+):', b)
        spoken = re.sub(r'\[.*?\]', '', b, flags=re.S).strip()
        pend += arts
        if spoken:
            paras.append((' '.join(spoken.split()), pend, sec)); pend = []; sec = False
pieces = []; cur = []
def flush():
    if cur: pieces.append(cur[:]); cur.clear()
for p in paras:
    size = sum(len(x[0]) + 2 for x in cur)
    if cur and (size + len(p[0]) > LIMIT or (p[2] and size > LIMIT * 0.6) or (p[2] and not pieces)):
        flush()
    cur.append(p)
flush()
out = []
for i, pc in enumerate(pieces):
    text = ''; arts = []
    for t, a, s in pc:
        for x in a: arts.append([x, len(text)])
        text += ('\n\n' if text else '') + t
    out.append({'n': i, 'text': text, 'arts': arts})
json.dump(out, open('voice_pieces.json', 'w'), indent=1)
print(len(out), 'pieces', [len(o['text']) for o in out])
print(sum(len(o['arts']) for o in out), 'art cues')
