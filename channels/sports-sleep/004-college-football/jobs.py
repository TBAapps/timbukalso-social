"""jobs.py save <submit_result_file> <jobsfile> names...   |   jobs.py wait <jobsfile>"""
import json, sys, re
a = sys.argv[1:]
if a[0] == 'save':
    t = open(a[1]).read(); t = t[:t.rfind('}') + 1]
    d = json.loads(t); names = a[3:]
    ok = [j for j in d['jobs'] if j.get('request_id')]
    lo = min(j['index'] for j in d['jobs'])
    with open(a[2], 'w') as f:
        for j in ok: f.write(f"{names[j['index']-lo]} {j['index']} {j['request_id']} {j['endpoint_id']}\n")
    print(d.get('status'), len(ok), 'accepted of', len(d['jobs']))
else:
    L = [l.split() + ['google/nano-banana-2.1'] for l in open(a[1])]
    print(json.dumps([{'index': int(x[1]), 'endpoint_id': x[3], 'request_id': x[2]} for x in L], separators=(',', ':')))
