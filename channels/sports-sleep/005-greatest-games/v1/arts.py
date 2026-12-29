"""Video 1 drawings. arts.py req KEY [KEY...] [--ref KEY]  -> submit_jobs requests (index = position)
   arts.py save <tool result file>   -> records request ids;  arts.py get <file> -> downloads to ART/<key>.png
Same coloured-pencil look as 004. Drawings in one stadium are made as edits of that game's stadium anchor, so the stadium stays the same."""
import re, json, sys, os, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ART = '/home/claude/sports-sleep/005v1-art'; DB = 'arts_jobs.json'
WRAP = ('Warm soft coloured-pencil drawing on cream paper, rich warm muted vintage colours filling the frame, calm cosy bedtime mood, wide view. '
        'No text, numbers or logos anywhere (blank signs, plain jerseys and helmets, plain grass with only white yard lines and no yard numbers). No close-up faces. Scene: ')
DARK = ('Dark, low-key coloured-pencil drawing on deep charcoal-brown paper for a bedtime video: evening or night light, the whole picture dim and gentle, '
        'deep muted warm colours, soft warm glows from lamps and lights, nothing bright or white. Wide view. No text, numbers or logos anywhere '
        '(blank signs, plain jerseys and helmets, plain grass with only white yard lines and no yard numbers). No close-up faces. Scene: ')
REFW = ('Use this picture only as the reference for what this stadium looks like (its stands, roof, walls and surroundings) and for the '
        'coloured-pencil style. Draw a completely new picture from a new viewpoint, exactly as the scene below describes; do not copy '
        'this picture\'s framing. No numbers painted on the field. ')
KEEP = ('Keep exactly the same camera position, framing, stadium, stands, roof, buildings, field, white yard lines and goal posts as '
        'this picture, and the same coloured-pencil style, so it is clearly the same view of the same stadium. Change only the players, '
        'the light and the sky to show the scene below. No numbers painted on the field, plain jerseys and helmets, no close-up faces. Scene: ')
S = open('../script-video-1.md').read()
CUES = {k: ' '.join(d.split()) for k, d in re.findall(r'\[art (\w+): (.*?)\]', S, re.S)}
db = json.load(open(DB)) if os.path.exists(DB) else {}
def load(f):
    t = open(f).read(); return json.loads(t[t.find('{'):t.rfind('}') + 1])
a = sys.argv[1:]
if a[0] == 'req':
    ref = a[a.index('--ref') + 1] if '--ref' in a else None; keep = a[a.index('--keep') + 1] if '--keep' in a else None
    note = a[a.index('--note') + 1] + ' ' if '--note' in a else ''
    keys = [k for k in a[1:] if k not in ('--ref', '--keep', '--note', '--dark', ref, keep) and not k.startswith(note.strip() or '\0')]
    out = []
    for i, k in enumerate(keys):
        if keep:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': KEEP + note + CUES[k], 'image_urls': [db[keep]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}})
        elif ref:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': REFW + WRAP + CUES[k], 'image_urls': [db[ref]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}})
        else:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1', 'input': {'prompt': (DARK if '--dark' in a else WRAP) + CUES[k], 'aspect_ratio': '16:9', 'resolution': '2K'}})
    json.dump({'keys': keys, 'ref': ref or keep}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
elif a[0] == 'batch':  # arts.py batch GAME [GAME...]: the new drawings for those games from picks.py
    from picks import PICKS
    items = [p for g in a[1:] for p in PICKS[g if g == 'close' else int(g)] if p[1] in ('D', 'K') and p[0] not in db]
    out = []
    for i, it in enumerate(items):
        if it[1] == 'D':
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1', 'input': {'prompt': DARK + CUES[it[0]], 'aspect_ratio': '16:9', 'resolution': '2K'}})
        else:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': KEEP + it[3] + ' Keep the whole picture as dark and dim as this one: the field only softly lit, never bright.', 'image_urls': [db[it[2]]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}})
    json.dump({'keys': [it[0] for it in items], 'ref': 'picks'}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
elif a[0] == 'fix':  # arts.py fix NEWKEY SRCKEY "instruction": same picture, one change
    out = [{'index': 0, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': 'Keep this drawing exactly the same in every way (camera, stadium, crowd, field, players, colours, style). Change only this: ' + a[3], 'image_urls': [db[a[2]]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}]
    json.dump({'keys': [a[1]], 'ref': a[2]}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
elif a[0] == 'save':
    L = json.load(open('/tmp/arts_last.json'))
    for j in load(a[1])['jobs']:
        k = L['keys'][j['index']]; db[k] = {'request_id': j['request_id'], 'endpoint_id': j['endpoint_id'], 'ref': L['ref']}; print(k, j['status'])
    json.dump(db, open(DB, 'w'), indent=1)
elif a[0] == 'handles':
    print(json.dumps([{'index': i, 'endpoint_id': v['endpoint_id'], 'request_id': v['request_id'], 'read_mode': 'result'} for i, (k, v) in enumerate(db.items()) if 'url' not in v]))
elif a[0] == 'get':
    rid = {v['request_id']: k for k, v in db.items()}
    for j in load(a[1])['jobs']:
        k = rid[j['request_id']]; im = ((j.get('result') or {}).get('images') or [None])[0]
        if im: urllib.request.urlretrieve(im['url'], f'{ART}/{k}.png'); db[k]['url'] = im['url']; print('got', k)
        else: print('NOT DONE', k, j.get('status'))
    json.dump(db, open(DB, 'w'), indent=1)

