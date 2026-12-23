"""Fetch finished drawings for Twistories 004 by request id (never by guesswork: the fal history is shared with other sessions).
  python3 getart.py reg <saved submit reply> name0 name1 ...   record ids (index order) in new/pending.json; also saves the prompts
  python3 getart.py pull <saved history file>                   download every pending id found in the history into new/<name>.png
  python3 getart.py sheet name ...                              8-up check sheets at /tmp/s_<k>.jpg (640x360 each)
  python3 getart.py big name                                    one drawing at 1600 wide at /tmp/big.jpg"""
import json, os, sys, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
PEND = HERE + 'new/pending.json'; PROMPTS = HERE + 'art-prompts.json'
def load(f, d): return json.load(open(f)) if os.path.exists(f) else d
def jread(f):
    t = open(f).read()
    try: return json.loads(t)
    except Exception: return json.loads(t[t.index('{'):t.rindex('}') + 1])
if sys.argv[1] == 'reg':
    d = jread(sys.argv[2]); names = sys.argv[3:]; pend = load(PEND, {}); pr = load(PROMPTS, {})
    jobs = sorted(d['jobs'], key=lambda j: j['index']); assert len(jobs) == len(names), (len(jobs), len(names))
    base = jobs[0]['index']
    for j in jobs:
        n = names[j['index'] - base]; pend[n] = j['request_id']
    json.dump(pend, open(PEND, 'w'), indent=1); print(len(names), 'registered;', d.get('rejected_count'), 'rejected')
elif sys.argv[1] == 'pull':
    t = open(sys.argv[2]).read(); pend = load(PEND, {}); pr = load(PROMPTS, {}); got = 0
    d = jread(sys.argv[2]); rows = d.get('results') or d.get('requests') or d.get('items') or []
    byid = {}
    for r in rows:
        rid = r.get('request_id') or r.get('id'); byid[rid] = r
    for n, rid in list(pend.items()):
        r = byid.get(rid)
        if not r: continue
        out = r.get('json_output') or {}; imgs = (out.get('images') or [])
        url = imgs[0]['url'] if imgs else next((m.get('url') for m in (r.get('media') or r.get('media_urls') or []) if isinstance(m, dict)), None)
        if not url:
            print('NO IMAGE', n, r.get('status_code') or r.get('http_status'), str(r)[:200]); continue
        subprocess.run(['curl', '-sS', '-m', '120', '-o', HERE + 'new/%s.png' % n, url], check=True)
        pr[n] = (r.get('json_input') or {}).get('prompt', pr.get(n, '')); del pend[n]; got += 1
    json.dump(pend, open(PEND, 'w'), indent=1); json.dump(pr, open(PROMPTS, 'w'), indent=1)
    print('got', got, 'still pending', list(pend))
elif sys.argv[1] in ('sheet', 'big'):
    from PIL import Image, ImageDraw
    def find(n):
        for d in ('new/', 'art/', 'art/ref/'):
            for e in ('.png', '.jpg'):
                if os.path.exists(HERE + d + n + e): return HERE + d + n + e
        raise SystemExit('missing ' + n)
    if sys.argv[1] == 'big':
        im = Image.open(find(sys.argv[2])).convert('RGB'); im.thumbnail((1600, 900)); im.save('/tmp/big.jpg', quality=88)
    else:
        names = sys.argv[2:]; W, H = 640, 360
        for k in range(0, len(names), 8):
            grp = names[k:k + 8]; sh = Image.new('RGB', (4 * W, 2 * (H + 22)), 'white'); dr = ImageDraw.Draw(sh)
            for i, n in enumerate(grp):
                im = Image.open(find(n)).convert('RGB').resize((W, H)); x = (i % 4) * W; y = (i // 4) * (H + 22); sh.paste(im, (x, y)); dr.text((x + 6, y + H + 4), n, fill='black')
            sh.save('/tmp/s_%d.jpg' % (k // 8), quality=82); print('/tmp/s_%d.jpg' % (k // 8), grp)
