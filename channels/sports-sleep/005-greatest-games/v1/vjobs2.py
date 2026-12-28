"""Take-2 remakes. vjobs2.py save <file> | handles | get <file>. index = 400+piece (extra takes 500+, 600+)."""
import json,sys,os,urllib.request
a=sys.argv[1:]; S=json.load(open('take2_send.json')); D='/home/claude/sports-sleep/005v1-voice2'; os.makedirs(D,exist_ok=True)
def load(f):
    t=open(f).read(); return json.loads(t[t.find('{'):t.rfind('}')+1])
if a[0]=='save':
    with open('voice_jobs2.txt','a') as f:
        for j in load(a[1])['jobs']:
            n=j['index']%100; sent=j['recipe']['input']['text']
            f.write(json.dumps({k:j[k] for k in ('index','endpoint_id','request_id')})+'\n')
            print(j['index'],j['status'],'TEXT OK' if sent==S[str(n)]['text'] else 'TEXT DIFFERS')
elif a[0]=='handles':
    L=[json.loads(l) for l in open('voice_jobs2.txt')]
    print(json.dumps([j for j in L if not os.path.exists(f"{D}/p{j['index']}.mp3")]))
else:
    for j in load(a[1])['jobs']:
        r=(j.get('result') or {}).get('audio')
        if r: urllib.request.urlretrieve(r['url'],f"{D}/p{j['index']}.mp3"); open(f"{D}/p{j['index']}.url",'w').write(r['url']); print('got',j['index'])
        else: print('NOT DONE',j['index'],j.get('status'))
