"""fetch_audio.py <result.json>: save each finished voice job as audio/full/<chunk>.mp3 + .json timings."""
import json,sys,urllib.request,subprocess,narration
keys=[k for k,_ in narration.SECTIONS]
raw=json.loads(open(sys.argv[1]).read())
d=json.loads(raw[0]['text']) if isinstance(raw,list) else raw
for j in d['jobs']:
    r=j.get('result') or {}; n=keys[j['index']]
    if 'audio' not in r: print(n,'NO AUDIO',j.get('status'),j.get('error')); continue
    urllib.request.urlretrieve(r['audio']['url'],f'audio/full/{n}.mp3')
    json.dump(r.get('timestamps'),open(f'audio/full/{n}.json','w'))
    print(n,subprocess.run(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',f'audio/full/{n}.mp3'],capture_output=True,text=True).stdout.strip())
