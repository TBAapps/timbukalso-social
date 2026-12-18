"""pull.py HISTORYFILE [...]: download finished drawings and voice clips of THIS video from saved fal search_request_history replies.
 - drawings: a history row is ours only if its reference images come from 003-boulder/art/ref/; it is matched to the plan drawing whose
   scene prompt it resembles most (fuzzy, at least 0.55) among drawings that are still wanted (missing, or listed in art/redo.txt).
   Newest row wins. Saved to new/<name>.png to be looked at; job ids are logged in art/jobs.txt so nothing is fetched twice.
 - voice: by request id from audio/jobs.txt.
Writes /tmp/n_<k>.jpg contact sheets (6 per sheet, 960x540 each)."""
import sys, json, subprocess, os, difflib, re
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
import prompts
rows = {}
for f in sys.argv[1:]:
    raw = json.JSONDecoder().raw_decode(open(f).read().lstrip())[0]; res = json.loads(raw[0]['text'])['results'] if isinstance(raw, list) else raw['results']
    for r in res: rows[r['request_id']] = r
done = open('art/jobs.txt').read() if os.path.exists('art/jobs.txt') else ''
redo = {l.strip() for l in open('art/redo.txt')} if os.path.exists('art/redo.txt') else set()
MARK = ('appear. ', 'appears. ', 'No people. ', 'drawing style. ', 'draw a different scene. ', 'town and mountains. ', 'numbers. ')
def norm(x):
    """the scene part of a prompt (after the style wrapper), without the '(reference)' asides"""
    if 'every edge. ' in x: x = x.split('every edge. ', 1)[1]
    x = x.split(' To say the scene once more: ')[0]
    cut = max((x.find(m, 0, 420) + len(m) for m in MARK if x.find(m, 0, 420) >= 0), default=0)
    x = re.sub(r'\((first |second |third )?reference\)', ' ', x[cut:])
    return ' '.join(re.sub(r'[^a-z ]', ' ', x.lower()).split())
want = {n: norm(prompts.request(n)['input']['prompt']) for n in prompts.needed() if n in redo or not prompts.have(n)}
got = []
for r in sorted(rows.values(), key=lambda r: r.get('sent_at') or '', reverse=True):
    i = r.get('json_input') or {}
    if '003-boulder/art/ref/' not in ' '.join(i.get('image_urls') or []) or r['request_id'] in done or not want: continue
    p = norm(i.get('prompt', ''))
    rank = sorted(((difflib.SequenceMatcher(None, p, q).ratio(), n) for n, q in want.items()), reverse=True)
    sc, n = rank[0]
    if sc < 0.6 or (len(rank) > 1 and sc - rank[1][0] < 0.08): print('unmatched row', r['request_id'], round(sc, 2), n, '|', p[:70]); continue
    o = r.get('json_output') or {}
    if not o.get('images'): print('NO IMAGE YET', n, r.get('status_code')); continue
    subprocess.run(['curl', '-s', '-f', '-o', f'new/{n}.png', o['images'][0]['url']], check=True)
    open('art/jobs.txt', 'a').write(f"{n} {r['request_id']}\n"); got.append((n, round(sc, 2))); want.pop(n); redo.discard(n)
open('art/redo.txt', 'w').write('\n'.join(sorted(redo)))
if os.path.exists('audio/jobs.txt'):
    for line in open('audio/jobs.txt'):
        n, i = line.split()[:2]; r = rows.get(i); o = (r or {}).get('json_output') or {}
        if o.get('audio') and (not os.path.exists(f'audio/raw/{n}.id') or open(f'audio/raw/{n}.id').read() != i):
            os.makedirs('audio/raw', exist_ok=True)
            subprocess.run(['curl', '-s', '-f', '-o', f'audio/{n}.mp3', o['audio']['url']], check=True); json.dump(o.get('timestamps'), open(f'audio/{n}.json', 'w'))
            open(f'audio/raw/{n}.id', 'w').write(i); print('audio', n)
got.reverse(); names = [n for n, _ in got]
print('GOT', len(got), ' '.join(f'{n}({s})' for n, s in got)); print('still wanted', len(want), ' '.join(want)[:400])
for k in range(0, len(names), 6):
    g = names[k:k + 6]; S = Image.new('RGB', (1920, 540 * ((len(g) + 1) // 2)), (40, 40, 40))
    for j, n in enumerate(g): S.paste(Image.open(f'new/{n}.png').convert('RGB').resize((960, 540), Image.LANCZOS), ((j % 2) * 960, (j // 2) * 540))
    S.save(f'/tmp/n_{k // 6}.jpg', quality=85); print(f'/tmp/n_{k // 6}.jpg', g)
