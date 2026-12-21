"""vjobs2.py save <file> -> append request handles to voice_jobs.txt, verify text; vjobs2.py wait [n...] -> wait JSON"""
import json,sys,os
a=sys.argv[1:]; P=json.load(open('voice_pieces.json'))
def load(f):
    t=open(f).read(); return json.loads(t[:t.rfind('}')+1])
if a[0]=='save':
    d=load(a[1])
    with open('voice_jobs.txt','a') as f:
        for j in d['jobs']:
            n=j['index']; sent=(j.get('recipe') or {}).get('input',{}).get('text')
            f.write(json.dumps({k:j[k] for k in ('index','endpoint_id','request_id','status_url','response_url') if k in j})+'\n')
            print(n,j.get('status'),'TEXT OK' if sent==P[n]['tts'] else ('TEXT ?' if sent is None else 'TEXT DIFFERS'))
else:
    L=[json.loads(l) for l in open('voice_jobs.txt')]
    L={j['index']:j for j in L}
    want=[int(x) for x in a[1:]] or sorted(L)
    print(json.dumps([L[n] for n in want if n in L and not os.path.exists(f'/home/claude/sports-sleep/002-voice/p{n:02d}.mp3')],separators=(',',':')))
