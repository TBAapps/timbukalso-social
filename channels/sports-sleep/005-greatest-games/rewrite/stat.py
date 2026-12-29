import re,sys,statistics as st
def m(t):
    t=re.sub(r'\[\[\w+\]\]|<#[\d.]+#>','',t); t='\n'.join(l for l in t.splitlines() if not l.startswith('#'))
    s=[x for x in re.split(r'(?<=[.!?])\s+',' '.join(t.split())) if x]
    L=[len(x.split()) for x in s]
    return len(t.split()),len(s),st.median(L),sum(1 for x in L if x<8),sum(1 for x in s if x.startswith('And ')),len(re.findall(r'\d',t)), max(L)
for f in sys.argv[1:]:
    print(f.split('/')[-1], 'words %d sentences %d median %s short %d And-starts %d digits %d longest %d'%m(open(f).read()))
