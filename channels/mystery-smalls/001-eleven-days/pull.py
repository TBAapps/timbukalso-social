"""pull.py <saved search_request_history result file> [name=request_id ...]
Download finished drawings listed in a saved fal request-history result (include_payloads=true) into art/<name>.png.
Each history row is matched to a drawing in plan.py by comparing its prompt with the plan's scene text (word overlap); rows whose
drawing already exists are skipped. Prints the matches, anything doubtful, and writes /tmp/art_sheet_<n>.jpg contact sheets (16 per sheet).
name=request_id forces a match. Job ids are appended to art/jobs.txt."""
import json, os, re, sys, subprocess, math
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(HERE); sys.path.insert(0, HERE)
import prompts
d = json.load(open(sys.argv[1])); d = json.loads(d[0]['text']) if isinstance(d, list) else d
force = dict(a.split('=')[::-1] for a in sys.argv[2:])
def words(s): return set(w for w in re.findall(r'[a-z]+', s.lower()) if len(w) > 3)
need = {n: words(prompts.request(n)['input']['prompt'].split('Scene: ')[-1]) for n in prompts.needed() if not os.path.exists(f'art/{n}.png')}
done = open('art/jobs.txt').read() if os.path.exists('art/jobs.txt') else ''
got = []; doubt = []
rows = sorted(d['results'], key=lambda r: r.get('sent_at', ''))
for r in rows:
    rid = r['request_id']
    if rid in done or str(r.get('status_code')) != '200' or not r.get('media'): continue
    p = (r.get('json_input') or r.get('input') or {}).get('prompt', '')
    if 'Scene:' not in p and 'Pose:' not in p: continue
    w = words(re.split(r'Scene: |Pose: ', p)[-1])
    if rid in force: name, sc = force[rid], 9
    else:
        cand = sorted(((len(w & nw) / max(1, len(w | nw)), n) for n, nw in need.items()), reverse=True)
        if not cand: continue
        sc, name = cand[0]
        if sc < 0.34 or (len(cand) > 1 and cand[1][0] > sc - 0.08): doubt.append((rid, round(sc, 2), name, cand[1][1] if len(cand) > 1 else '', p.split(': ')[-1][:70])); continue
    subprocess.run(['curl', '-s', '-o', f'art/{name}.png', r['media'][0]['url']], check=True)
    open('art/jobs.txt', 'a').write(f'{name} {rid}\n'); need.pop(name, None); got.append(name)
print('GOT', len(got), ' '.join(got))
for x in doubt: print('DOUBT', x)
for i in range(0, len(got), 16):
    part = got[i:i + 16]; S = Image.new('RGB', (480 * 4, 270 * math.ceil(len(part) / 4)), (40, 40, 40))
    for j, n in enumerate(part): S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((480, 270), Image.LANCZOS), ((j % 4) * 480, (j // 4) * 270))
    S.save(f'/tmp/art_sheet_{i // 16}.jpg', quality=85)
print('sheets', math.ceil(len(got) / 16), '| still missing', len(need))
