"""Name-fix sentence remakes (Dec 28). nfjobs.py save <file> | texts a b | handles | get <file>. index = 700 + row of name_fix.json."""
import json,sys,os,urllib.request
a=sys.argv[1:]; F=json.load(open('name_fix.json')); D='/home/claude/sports-sleep/005v1-names'; os.makedirs(D,exist_ok=True)
def load(f):
    t=open(f).read(); return json.loads(t[t.find('{'):t.rfind('}')+1])
if a[0]=='save':
    with open('name_jobs.txt','a') as f:
        for j in load(a[1])['jobs']:
            f.write(json.dumps({k:j[k] for k in ('index','endpoint_id','request_id','response_url','status_url')})+'\n')
            print(j['index'],j['status'],'TEXT OK' if j['recipe']['input']['text']==F[j['index']-700]['text'] else 'TEXT DIFFERS')
elif a[0]=='texts':
    for i in range(int(a[1]),min(int(a[2]),len(F))): print(json.dumps({'i':700+i,'t':F[i]['text']}))
elif a[0]=='handles':
    L=[json.loads(l) for l in open('name_jobs.txt')]
    print(json.dumps([dict(j,read_mode='result') for j in L if not os.path.exists(f"{D}/n{j['index']}.mp3")][:int(a[1]) if len(a)>1 else 99]))
else:
    for j in load(a[1])['jobs']:
        r=(j.get('result') or {}).get('audio')
        if r: urllib.request.urlretrieve(r['url'],f"{D}/n{j['index']}.mp3"); F[j['index']-700]['file']=f"{D}/n{j['index']}.mp3"; F[j['index']-700]['url']=r['url']; print('got',j['index'])
        else: print('NOT DONE',j['index'],j.get('status'))
    json.dump(F,open('name_fix.json','w'),indent=1)
