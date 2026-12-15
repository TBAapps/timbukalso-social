"""pull2.py <saved search_request_history result file (include_payloads=true)>
Download finished drawings into art/<name>.png. A history row is used ONLY when its prompt starts with this video's wrapper text and
is a 93% match for the prompt of a drawing that is still missing (the fal history is shared with other sessions, so nothing is matched loosely).
Writes /tmp/art_sheet_<n>.jpg contact sheets (6 per sheet, big) and appends job ids to art/jobs.txt."""
import json, os, sys, subprocess, math
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(HERE); sys.path.insert(0, HERE)
import prompts
d = json.load(open(sys.argv[1])); d = json.loads(d[0]['text']) if isinstance(d, list) else d
rows = d.get('results') or d.get('requests') or d.get('items') or []
import difflib
def norm(x): return ' '.join(x.lower().split())
need = {n: norm(prompts.request(n)['input']['prompt']) for n in prompts.needed() if not os.path.exists(f'art/{n}.png')}
KEY = norm(prompts.WRAP)[:60]; KEYZ = norm(prompts.WRAPZ)[:60]
DONE = open('art/jobs.txt').read() if os.path.exists('art/jobs.txt') else ''
got = []; fail = []
for r in sorted(rows, key=lambda r: r.get('sent_at') or r.get('created_at') or '', reverse=True):   # newest first, so a redo wins over an older try
    p = norm((r.get('json_input') or r.get('input') or {}).get('prompt', ''))
    if not (p.startswith(KEY) or p.startswith(KEYZ)) or not need: continue          # only this video's prompts
    if r.get('request_id') in DONE: continue                                         # already downloaded once (kept or rejected)
    sc, n = max((difflib.SequenceMatcher(None, p, q).ratio(), n) for n, q in need.items())
    if sc < 0.93: continue
    out = r.get('json_output') or r.get('output') or {}
    url = (out.get('images') or [{}])[0].get('url') or ((r.get('media') or [{}])[0].get('url') if r.get('media') else None)
    if url and 'fal.media' not in url: url = None
    if not url: fail.append((n, r.get('status_code'), str(out)[:100])); continue
    subprocess.run(['curl', '-s', '-o', f'art/{n}.png', url], check=True)
    open('art/jobs.txt', 'a').write(f"{n} {r.get('request_id')}\n"); got.append(n); need.pop(n)
print('GOT', len(got), ' '.join(got))
for f in fail: print('NO IMAGE', f)
for i in range(0, len(got), 6):
    part = got[i:i + 6]; S = Image.new('RGB', (960 * 2, 540 * 3), (40, 40, 40))
    for j, n in enumerate(part): S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((960, 540), Image.LANCZOS), ((j % 2) * 960, (j // 2) * 540))
    S.save(f'/tmp/art_sheet_{i // 6}.jpg', quality=85)
print('sheets', math.ceil(len(got) / 6), [got[i:i+6] for i in range(0, len(got), 6)])
print('still missing', len([n for n in prompts.needed() if not os.path.exists(f'art/{n}.png')]))
