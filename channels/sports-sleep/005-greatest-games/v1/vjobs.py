"""vjobs.py save <file> | vjobs.py wait | vjobs.py get <file>  (005 video 1 voice)"""
import json,sys,os,urllib.request
a=sys.argv[1:]; P=json.load(open('voice_pieces.json')); D='/home/claude/sports-sleep/005v1-voice'
def load(f):
    t=open(f).read(); return json.loads(t[t.find('{'):t.rfind('}')+1])
if a[0]=='save':
    d=load(a[1])
    with open('voice_jobs.txt','a') as f:
        for j in d['jobs']:
            n=j['index']; sent=(j.get('recipe') or {}).get('input',{}).get('text')
            f.write(json.dumps({k:j[k] for k in ('index','endpoint_id','request_id','status_url','response_url') if k in j})+'\n')
            print(n,j.get('status'),'TEXT OK' if sent==P[n]['tts'] else 'TEXT DIFFERS')
elif a[0]=='wait':
    L={j['index']:j for j in map(json.loads,open('voice_jobs.txt'))}
    print(json.dumps([L[n] for n in sorted(L) if not os.path.exists(f'{D}/p{n:02d}.mp3')],separators=(',',':')))
else:
    d=load(a[1])
    for j in d.get('jobs',[]):
        r=(j.get('result') or {}).get('audio')
        if r: urllib.request.urlretrieve(r['url'],f"{D}/p{j['index']:02d}.mp3"); print('got',j['index'])
        else: print('NOT DONE',j.get('index'),j.get('status'))
