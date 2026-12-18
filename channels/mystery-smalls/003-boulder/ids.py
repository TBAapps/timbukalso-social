"""ids.py SUBMITREPLY name=index ...: print name=request_id for edits.py"""
import sys, json
j = json.JSONDecoder().raw_decode(open(sys.argv[1]).read().lstrip())[0]; m = {x['index']: x['request_id'] for x in j['jobs']}
print(' '.join(f"{a.split('=')[0]}={m[int(a.split('=')[1])]}" for a in sys.argv[2:]))
