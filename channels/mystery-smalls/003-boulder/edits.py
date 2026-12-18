"""edits.py HISTORYFILE name=request_id ...: fetch a fixed-up drawing (an edit of one of ours, sent by me with a known id) into new/<name>.png;
the version it replaces is kept in art/rejected/."""
import sys, json, subprocess, os, shutil
raw = json.JSONDecoder().raw_decode(open(sys.argv[1]).read().lstrip())[0]
rows = {r['request_id']: r for r in (json.loads(raw[0]['text']) if isinstance(raw, list) else raw)['results']}
for a in sys.argv[2:]:
    n, i = a.split('='); o = (rows.get(i) or {}).get('json_output') or {}
    if not o.get('images'): print('not ready', n); continue
    for d in ('new', 'art'):
        if os.path.exists(f'{d}/{n}.png'): shutil.move(f'{d}/{n}.png', f'art/rejected/{n}_{len(os.listdir("art/rejected"))}.png')
    subprocess.run(['curl', '-s', '-f', '-o', f'new/{n}.png', o['images'][0]['url']], check=True); open('art/jobs.txt', 'a').write(f'{n} {i}\n'); print('got', n)
