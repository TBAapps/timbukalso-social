"""vget2.py <wait_result_file> -> download finished pieces to /home/claude/sports-sleep/002-voice/pNN.mp3"""
import json,sys,urllib.request,os
t=open(sys.argv[1]).read(); d=json.loads(t[:t.rfind('}')+1])
U=json.load(open('voice_urls.json')) if os.path.exists('voice_urls.json') else {}
items=d.get('jobs') or d.get('results') or []
for j in items:
    r=(j.get('result') or {}).get('audio') if isinstance(j.get('result'),dict) else None
    if r:
        urllib.request.urlretrieve(r['url'],f"/home/claude/sports-sleep/002-voice/p{j['index']:02d}.mp3"); U[str(j['index'])]=r['url']; print('got',j['index'])
    else: print('NOT DONE',j.get('index'),j.get('status'))
json.dump(U,open('voice_urls.json','w'),indent=0)
