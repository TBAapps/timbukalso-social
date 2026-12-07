"""Birthday Pritter calendar v2 (Nick, Dec 7): every Pritter belongs to an element and gets one day in each of its
element's three signs, so its days are about 4 months apart and it never repeats inside a month."""
import datetime as dt, json, importlib.util
spec = importlib.util.spec_from_file_location('v1', 'build.py'); src = open('build.py').read().split('ELEM=')[0]
ns = {}; exec(src, ns); DEC = ns['DEC']
ELEM={"Aries":"Fire","Leo":"Fire","Sagittarius":"Fire","Taurus":"Earth","Virgo":"Earth","Capricorn":"Earth","Gemini":"Air","Libra":"Air","Aquarius":"Air","Cancer":"Water","Scorpio":"Water","Pisces":"Water"}
SIGNDATES={"Capricorn":((12,22),(1,19)),"Aquarius":((1,20),(2,18)),"Pisces":((2,19),(3,20)),"Aries":((3,21),(4,19)),"Taurus":((4,20),(5,20)),"Gemini":((5,21),(6,20)),"Cancer":((6,21),(7,22)),"Leo":((7,23),(8,22)),"Virgo":((8,23),(9,22)),"Libra":((9,23),(10,22)),"Scorpio":((10,23),(11,21)),"Sagittarius":((11,22),(12,21))}
SPECIAL={(2,29):("Sareva","the rarest birthday gets the rarest Pritter: Elder Harry's old racehorse"),
         (6,21):("Phylux","born on the longest day: the Guardian of light"),
         (12,21):("Phynox","born on the longest night: the Guardian of the dark")}
SECRET={"Taurus":("Auroral Sapphish","a secret-form birthday: only one day a year"),
        "Gemini":("Underworld Eruptile","a secret-form birthday: only one day a year"),
        "Cancer":("Auroral Capybarga","a secret-form birthday: only one day a year"),
        "Leo":("Auroral Squecho","a secret-form birthday: only one day a year"),
        "Virgo":("Underworld Lunaflage","a secret-form birthday: only one day a year")}
LEGEND={"Leviatitan","Murkelpie","Wampurros","Calderon","Dracorno","Fountauro","Silarage","Orcanine","Baikalusud"}
# element members, in the order of their best-fit sign and decan from v1
members={e:[] for e in set(ELEM.values())}; why={}; home={}
for sign,dn,s,e,flav,ps in DEC:
    for p,w in ps:
        members[ELEM[sign]].append(p); why[p]=w; home[p]=sign
def days(sign):
    (m0,d0),(m1,d1)=SIGNDATES[sign]; y=2024
    a=dt.date(y,m0,d0); b=dt.date(y if (m1,d1)>=(m0,d0) else y+1,m1,d1)
    out=[]
    while a<=b: out.append(dt.date(2024,a.month,a.day) if not (a.month==2 and a.day==29 and False) else a); a+=dt.timedelta(1)
    return out
order_in_year=["Capricorn","Aquarius","Pisces","Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius"]
rows=[]
for elem,plist in members.items():
    signs=[s for s in order_in_year if ELEM[s]==elem]
    for k,sign in enumerate(signs):
        n=len(plist); rot=plist[(k*n)//3:]+plist[:(k*n)//3]  # rotate by a third each sign: spacing stays near 4 months
        free=[d for d in days(sign) if (d.month,d.day) not in SPECIAL]
        extra=len(free)-n
        seq=list(rot)
        if extra<0:  # Sagittarius and Capricorn are short: a Legendary skips this sign
            for p in [p for p in seq if p in LEGEND][:-extra]: seq.remove(p)
        mid=None
        if extra>0:
            mid=len(free)//2
        it=iter(seq)
        for i,d in enumerate(days(sign)):
            key=(d.month,d.day)
            if key in SPECIAL: name,w=SPECIAL[key]; kind='special'
            elif extra>0 and free.index(d)==mid: name,w=SECRET[sign]; kind='secret form'
            else: name=next(it); w=why[name]; kind='home sign' if home[name]==sign else ''
            rows.append(dict(m=d.month,dd=d.day,date=d.strftime('%b %-d'),sign=sign,element=elem,pritter=name,why=w,kind=kind))
rows.sort(key=lambda r:(r['m'],r['dd']))
assert len(rows)==366, len(rows)
for a,b in zip(rows,rows[1:]+rows[:1]): assert a['pritter']!=b['pritter']
# spacing check
pos={}
for i,r in enumerate(rows): pos.setdefault(r['pritter'],[]).append(i)
gaps=[]; samemonth=0
for p,ix in pos.items():
    ms=[rows[i]['m'] for i in ix]; samemonth+=len(ms)-len(set(ms))
    if len(ix)>1:
        g=[(ix[(j+1)%len(ix)]-ix[j])%366 for j in range(len(ix))]; gaps.append(min(g))
cnt={}
for r in rows: cnt[r['pritter']]=cnt.get(r['pritter'],0)+1
print('repeats in same month:',samemonth,' smallest gap (days):',min(gaps),' typical:',sorted(gaps)[len(gaps)//2])
print('day counts:',{k:list(cnt.values()).count(k) for k in (1,2,3)}, [p for p,c in cnt.items() if c==2])
json.dump(rows,open('calendar2.json','w'),indent=0)
