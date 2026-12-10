"""Rebuild narration.py from script.md: one voice chunk per ~1300 characters, split at paragraphs."""
import re
t=open('script.md').read()
body=t.split('\n---\n')[1]
names={'OPENING':'open','CALL TO ACTION':'cta','STORY 1':'a','STORY 2':'b','STORY 3':'c','WRAP-UP':'w'}
out=[]
for sec in re.split(r'^## ',body,flags=re.M)[1:]:
    h,_,b=sec.partition('\n')
    key=[v for k,v in names.items() if h.startswith(k)][0]
    paras=[p.strip().replace('\n',' ') for p in b.strip().split('\n\n') if p.strip()]
    chunks=[];cur=''
    if key=='open': paras=[paras[0],paras[1],paras[2],' '.join(paras[3:])]
    for p_ in paras:
        if cur and (key=='open' or len(cur)+len(p_)>1300): chunks.append(cur);cur=p_
        else: cur=(cur+' '+p_).strip()
    if cur: chunks.append(cur)
    for i,c in enumerate(chunks,1):
        out.append((key if len(chunks)==1 else f'{key}{i}',c))
with open('narration.py','w') as f:
    f.write('"""Narration for 007, split into chunks for the voice (text of record). Voice Bill, eleven-v4, stability 0.35."""\nSECTIONS = [\n')
    for k,c in out: f.write(f'({k!r}, {c!r}),\n')
    f.write(']\n')
