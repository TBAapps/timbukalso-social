"""fetch_art.py <saved wait/result file> ...: download every finished drawing in the file, naming it by request id via art/pending.txt; logs to art/jobs.txt; contact sheet /tmp/art_sheet.jpg of what was fetched."""
import json, sys, os, subprocess, math
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pend = dict(l.split()[::-1] for l in open('art/pending.txt') if l.strip())
got = []
for f in sys.argv[1:]:
    d = json.loads(open(f).read())
    if isinstance(d, list): d = json.loads(d[0]['text'])
    for j in d['jobs']:
        n = pend.get(j['request_id']); r = j.get('result') or {}
        if not n: continue
        if r.get('images'):
            subprocess.run(['curl', '-s', '-o', f'art/{n}.png', r['images'][0]['url']], check=True)
            open('art/jobs.txt', 'a').write(f"{n} {j['request_id']}\n"); got.append(n)
        else: print('NOT DONE', n, j.get('status'), str(j.get('error'))[:100])
S = Image.new('RGB', (480 * 4, 270 * max(1, math.ceil(len(got) / 4))), (40, 40, 40))
for i, n in enumerate(got): S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
S.save('/tmp/art_sheet.jpg', quality=85); print('GOT', len(got), ' '.join(got))
