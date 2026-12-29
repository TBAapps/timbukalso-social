"""Split a script into sections with art cues shortened to [[id]]; expand back. Usage: sections.py split SCRIPT OUTDIR | join SCRIPT OUTDIR NEWSCRIPT"""
import re,sys,os,json
cmd,src,d=sys.argv[1:4]; S=open(src).read()
head=S[:S.index('## ')]; body=S[S.index('## '):]
arts=dict(re.findall(r'\[art (\w+):([^\]]*)\]',S))
parts=[p for p in re.split(r'(?m)^(?=## )',body) if p]
if cmd=='split':
    os.makedirs(d,exist_ok=True)
    for i,p in enumerate(parts):
        short=re.sub(r'\[art (\w+):[^\]]*\]',r'[[\1]]',p)
        open(f'{d}/{i:02d}.md','w').write(short)
        print(i,p.splitlines()[0],len(re.sub(r'\[\[\w+\]\]','',short).split()),'words')
    json.dump(arts,open(f'{d}/arts.json','w'))
else:
    out=head
    for i,p in enumerate(parts):
        f=f'{d}/{i:02d}.new.md'; t=open(f).read() if os.path.exists(f) else re.sub(r'\[art (\w+):[^\]]*\]',r'[[\1]]',p)
        old_ids=re.findall(r'\[art (\w+):',p); new_ids=re.findall(r'\[\[(\w+)\]\]',t)
        assert old_ids==new_ids,(i,old_ids,new_ids)
        assert p.count('<#2.0#>')==t.count('<#2.0#>'),(i,'pause count')
        out+=re.sub(r'\[\[(\w+)\]\]',lambda m:f'[art {m.group(1)}:{arts[m.group(1)]}]',t)
    open(sys.argv[4],'w').write(out); print('joined')
