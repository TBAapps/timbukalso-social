"""get_from_result.py <wait_for_jobs result file>: download every finished drawing in it (index = position in sketch/names.json)."""
import json,sys,subprocess
raw=json.loads(open(sys.argv[1]).read())
d=json.loads(raw[0]['text']) if isinstance(raw,list) else raw
args=[];bad=[]
for j in d['jobs']:
    r=j.get('result') or {}
    if r.get('images'): args.append(f"{j['index']}={r['images'][0]['url']}")
    else: bad.append((j['index'],j.get('status'),(j.get('error') or '')[:60]))
out=subprocess.run([sys.executable,'get_sketches.py']+args,capture_output=True,text=True)
print(len(args),'saved;',out.stderr[-300:],'not done:',bad)
