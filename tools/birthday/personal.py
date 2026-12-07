"""Nick's personal dates (Dec 7). Applied on top of calendar2.json -> calendar3.json, keeping every rule."""
import json
rows=json.load(open('calendar2.json'))
idx={r['date']:i for i,r in enumerate(rows)}
def put(date,p,why,kind):
    r=rows[idx[date]]; r['pritter']=p; r['why']=why; r['kind']=kind
leaq=[r['date'] for r in rows if r['pritter']=='Auroral Squecho'][0]
virgo_secret=[r['date'] for r in rows if r['pritter']=='Underworld Lunaflage'][0]
W={p:r['why'] for r in rows for p in [r['pritter']]}
# 1 Belboggan on Jan 18; Snapsand takes Belboggan's Feb 13
put('Feb 13','Snapsand',W['Snapsand'],''); put('Jan 18','Belboggan',W['Belboggan'],'personal')
# 2 Auroral Parvoso on Sep 14; Strideon moves to the Virgo secret-form day
put(virgo_secret,'Strideon',W['Strideon'],''); put('Sep 14','Auroral Parvoso','a personal pick: the Auroral form of Parvoso','personal')
# 3 Sareva on Sep 22; Plecorkle moves to Leo's secret-form day
put(leaq,'Plecorkle',W['Plecorkle'],''); put('Sep 22','Sareva',"Elder Harry's old racehorse, inspired by Nick's dad's and grandpa's racehorse",'personal')
# 4 Currentail on Oct 26; Mucklog takes Currentail's Oct 1
put('Oct 1','Mucklog',W['Mucklog'],''); put('Oct 26','Currentail',W['Currentail'],'personal')
for a,b in zip(rows,rows[1:]+rows[:1]): assert a['pritter']!=b['pritter'], (a['date'],b['date'])
pos={}
for r in rows: pos.setdefault(r['pritter'],[]).append(r)
bad=[(p,[x['date'] for x in v]) for p,v in pos.items() if len({x['m'] for x in v})<len(v)]
assert not bad, bad
low=[(p,len(v)) for p,v in pos.items() if len(v)<3 and not p.startswith(('Auroral','Underworld'))]
print('ok; under 3 days:',low)
json.dump(rows,open('calendar3.json','w'),indent=0)
