"""Video 1 drawings. arts.py req KEY [KEY...] [--ref KEY]  -> submit_jobs requests (index = position)
   arts.py save <tool result file>   -> records request ids;  arts.py get <file> -> downloads to ART/<key>.png
Same coloured-pencil look as 004. Drawings in one stadium are made as edits of that game's stadium anchor, so the stadium stays the same."""
import re, json, sys, os, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ART = '/home/claude/sports-sleep/005v1-art'; DB = 'arts_jobs.json'
WRAP = ('Warm soft coloured-pencil drawing on cream paper, rich warm muted vintage colours filling the frame, calm cosy bedtime mood, wide view. '
        'No text, numbers or logos anywhere (blank signs, plain jerseys and helmets, plain grass with only white yard lines and no yard numbers). No close-up faces. Scene: ')
REFW = ('Use this picture only as the reference for what this stadium looks like (its stands, roof, walls and surroundings) and for the '
        'coloured-pencil style. Draw a completely new picture from a new viewpoint, exactly as the scene below describes; do not copy '
        'this picture\'s framing. No numbers painted on the field. ')
S = open('../script-video-1.md').read()
CUES = {k: ' '.join(d.split()) for k, d in re.findall(r'\[art (\w+): (.*?)\]', S, re.S)}
db = json.load(open(DB)) if os.path.exists(DB) else {}
def load(f):
    t = open(f).read(); return json.loads(t[t.find('{'):t.rfind('}') + 1])
a = sys.argv[1:]
if a[0] == 'req':
    ref = a[a.index('--ref') + 1] if '--ref' in a else None; keys = [k for k in a[1:] if k != '--ref' and k != ref]
    out = []
    for i, k in enumerate(keys):
        if ref:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': REFW + WRAP + CUES[k], 'image_urls': [db[ref]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}})
        else:
            out.append({'index': i, 'endpoint_id': 'google/nano-banana-2.1', 'input': {'prompt': WRAP + CUES[k], 'aspect_ratio': '16:9', 'resolution': '2K'}})
    json.dump({'keys': keys, 'ref': ref}, open('/tmp/arts_last.json', 'w')); print(json.dumps(out))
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
