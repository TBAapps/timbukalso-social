"""pull.py HISTORYFILE [...]: download every drawing or voice clip listed in art/pending.txt / audio/jobs.txt (name request_id) that is
finished in the saved fal search_request_history replies. Drawings go to new/<name>.png (looked at before they move to art/), voice to
audio/<name>.mp3 + .json. Results are taken ONLY by request id (the fal history is shared with Nick's other sessions).
Writes /tmp/n_<k>.jpg contact sheets, 6 drawings each at 960x540."""
import sys, json, subprocess, os
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
by = {}
for f in sys.argv[1:]:
    raw = json.load(open(f)); res = json.loads(raw[0]['text'])['results'] if isinstance(raw, list) else raw['results']
    for r in res: by[r['request_id']] = r
got = []
for listf, kind in (('art/pending.txt', 'img'), ('audio/jobs.txt', 'aud')):
    if not os.path.exists(listf): continue
    for line in open(listf):
        if not line.strip(): continue
        n, i = line.split()[:2]; r = by.get(i)
        dst = f'new/{n}.png' if kind == 'img' else f'audio/{n}.mp3'
        if os.path.exists(dst) or os.path.exists(f'art/{n}.png') and kind == 'img' and not os.environ.get('REDO'): continue
        if not r: continue
        o = r.get('json_output') or {}
        if kind == 'img' and o.get('images'):
            subprocess.run(['curl', '-s', '-f', '-o', dst, o['images'][0]['url']], check=True); got.append(n)
        elif kind == 'aud' and o.get('audio'):
            subprocess.run(['curl', '-s', '-f', '-o', dst, o['audio']['url']], check=True); json.dump(o.get('timestamps'), open(f'audio/{n}.json', 'w')); print('audio', n)
        else: print('NO OUTPUT YET', n, r.get('status_code'), str(o)[:80])
print('GOT', len(got), ' '.join(got))
for k in range(0, len(got), 6):
    g = got[k:k + 6]; S = Image.new('RGB', (1920, 540 * ((len(g) + 1) // 2)), (40, 40, 40))
    for j, n in enumerate(g): S.paste(Image.open(f'new/{n}.png').convert('RGB').resize((960, 540), Image.LANCZOS), ((j % 2) * 960, (j // 2) * 540))
    S.save(f'/tmp/n_{k // 6}.jpg', quality=85); print(f'/tmp/n_{k // 6}.jpg', g)
