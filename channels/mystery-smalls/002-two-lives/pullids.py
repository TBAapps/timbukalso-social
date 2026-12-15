"""pullids.py HISTORYFILE name=request_id ... : download results by request id from a saved search_request_history reply.
Images go to new/<name>.png (to be looked at before they replace anything in art/); TTS goes to audio/<name>.mp3 + .json timings."""
import sys, json, subprocess, os
raw = json.load(open(sys.argv[1])); res = json.loads(raw[0]['text'])['results'] if isinstance(raw, list) else raw['results']
by = {r['request_id']: r for r in res}; os.makedirs('new', exist_ok=True)
for a in sys.argv[2:]:
    n, i = a.split('='); r = by.get(i)
    if not r: print('NOT IN FILE', n); continue
    o = r.get('json_output') or {}
    if o.get('images'):
        subprocess.run(['curl', '-s', '-f', '-o', f'new/{n}.png', o['images'][0]['url']], check=True); print('img', n)
    elif o.get('audio'):
        subprocess.run(['curl', '-s', '-f', '-o', f'audio/{n}.mp3', o['audio']['url']], check=True)
        ts = o.get('timestamps'); json.dump(ts, open(f'audio/{n}.json', 'w')); print('audio', n, o['audio']['url'])
    else: print('NO OUTPUT', n, r.get('status_code'), str(o)[:120])
