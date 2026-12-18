"""url.py HISTORYFILE name ...: the fal image URL of a drawing (by its job id in art/jobs.txt), for edit requests."""
import sys, json
raw = json.JSONDecoder().raw_decode(open(sys.argv[1]).read().lstrip())[0]
rows = {r['request_id']: r for r in (json.loads(raw[0]['text']) if isinstance(raw, list) else raw)['results']}
ids = {}
for l in open('art/jobs.txt'):
    if l.strip(): ids[l.split()[0]] = l.split()[1]
for n in sys.argv[2:]:
    r = rows.get(ids.get(n)); print(n, (r or {}).get('json_output', {}).get('images', [{}])[0].get('url'))
