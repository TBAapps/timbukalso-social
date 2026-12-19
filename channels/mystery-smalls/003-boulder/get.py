"""get.py SUBMITREPLY HISTORY name=index ...: save the result of job <index> of a submit reply as new/<name>.png (the drawing in art/ is not
touched: redos wait in new/ until Nick has approved them). Logs name and id in art/redo_jobs.txt; prints the picture's fal link."""
import sys, json, subprocess
D = json.JSONDecoder().raw_decode
j = D(open(sys.argv[1]).read().lstrip())[0]; ids = {x['index']: x['request_id'] for x in j['jobs']}
raw = D(open(sys.argv[2]).read().lstrip())[0]
rows = {r['request_id']: r for r in (json.loads(raw[0]['text']) if isinstance(raw, list) else raw)['results']}
for a in sys.argv[3:]:
    n, i = a.split('='); rid = ids[int(i)]; o = (rows.get(rid) or {}).get('json_output') or {}
    if not o.get('images'): print('NOT READY', n, rid, (rows.get(rid) or {}).get('status_code')); continue
    u = o['images'][0]['url']; subprocess.run(['curl', '-s', '-f', '-o', f'new/{n}.png', u], check=True)
    open('art/redo_jobs.txt', 'a').write(f'{n} {rid} {u}\n'); print(n, u)
