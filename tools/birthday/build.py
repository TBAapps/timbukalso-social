import datetime as dt, json, csv
DEC = [  # sign, decan, start (m,d), end (m,d), flavor, pritters [(name, why)]
("Aries",1,(3,21),(3,30),"the bold first-mover",[("Eruptile","rides geyser blasts into the sky just to see what happens"),("Plunderch","scrappy, raids first and asks questions never"),("Skippud","hops into everything with a huge grin"),("Parvoso","tiny body, huge attitude when crossed")]),
("Aries",2,(3,31),(4,9),"the fearless show-off",[("Thermango","flame feathers and barely feels the heat"),("Cichlidoscope","every color of the rainbow, all at once"),("Flittargon","small, spiky and shoots flames when pushed")]),
("Aries",3,(4,10),(4,19),"the blunt adventurer",[("Crouger","lives on the steepest slopes, uneven legs and all"),("Sintonata","so loud it sounds like an eruption"),("Steamarm","whistles the warning before anyone else will say it")]),
("Taurus",1,(4,20),(4,29),"the comfort lover",[("Capybarga","so calm everyone rides on its back"),("Padapoto","floats around doing nothing, happily"),("Canteeflo","keeps a full belly for later, always")]),
("Taurus",2,(4,30),(5,9),"the steady planner",[("Rowepede","rows in perfect rhythm, every time"),("Scarabubble","hides snacks in sand balls for later"),("Shnozer","finds water where nobody else can"),("Ibiscus","fans out its flower crest to show off")]),
("Taurus",3,(5,10),(5,20),"the unbeatable stubborn one",[("Wooskel","anglers try to catch it by hand; it usually wins"),("Gravelion","waits months perfectly still to get its way"),("Woolchot","the curlier the horns, the better, and it knows it")]),
("Gemini",1,(5,21),(5,31),"the chatterbox",[("Crawbabble","its bubbles literally babble"),("Thuddie","talks to friends five miles away"),("Splirt","spits little bursts all day long")]),
("Gemini",2,(6,1),(6,10),"the social butterfly",[("Squecho","the friendliest Pritter there is"),("Croaket","sings in a whole chorus every night"),("Flipple","does flips just to make a splash"),("Driplet","never goes anywhere without its crew")]),
("Gemini",3,(6,11),(6,20),"the curious oddball",[("Stildy","stilt legs, springs onto anything"),("Skeetiny","can't resist checking out every lantern"),("Gupgulp","big mouth, tries everything that floats by")]),
("Cancer",1,(6,21),(7,1),"the homebody",[("Gloocadd","carries its little igloo home everywhere"),("Sapphish","everyone's first pet, sweet and loyal"),("Snaipple","tucks its eggs safely above the waterline"),("Ptarmitten","always keeps itself warm and cozy")]),
("Cancer",2,(7,2),(7,11),"the secret keeper",[("Tuleconda","looks just like a branch, nobody knows it's there"),("Slippreed","hides by swaying in the reeds"),("Lunaflage","only comes out under a bright moon")]),
("Cancer",3,(7,12),(7,22),"the soft heart",[("Desirbis","fluffy tail, blends into the snow"),("Glacemy","shrinks in summer, grows all winter"),("Pupine","makes golden sap to stay warm inside")]),
("Leo",1,(7,23),(8,1),"the main character",[("Prismoth","the pools got their colors from its wing dust"),("Helioral","soaks up the sun all day and glows all night"),("Newmber","glows brighter the hotter things get")]),
("Leo",2,(8,2),(8,11),"the big-hearted one",[("Fernobelly","gives away its warmest rocks"),("Sprish","glittering, and a little dramatic in a breeze"),("Flot","swat at it and it just floats higher"),("Ketteel","whistles louder and louder so everyone hears")]),
("Leo",3,(8,12),(8,22),"the fierce leader",[("Dracorno","guards the sacred pools from anyone"),("Smichar","its ancestors started the whole population"),("Wasbar","most comfortable where it's harshest")]),
("Virgo",1,(8,23),(9,1),"the helper",[("Fluttercan","carries water to thirsty flowers"),("Strideon","so careful it never leaves a ripple"),("Kiemeleon","adapts perfectly to wherever it is")]),
("Virgo",2,(9,2),(9,11),"the hard worker",[("Lodgel","builds its lodge until it pokes through the lake"),("Owhalis","works both underwater and under the sand"),("Killiwink","waits years, ready the moment rain comes"),("Chelomel","walks the long way between oases without complaint")]),
("Virgo",3,(9,12),(9,22),"the cozy loyal one",[("Skimeow","walks over water and sand without a fuss"),("Uromite","sluggish at night, sunny by day"),("Plecorkle","keeps it simple: surface, breathe, repeat")]),
("Libra",1,(9,23),(10,2),"the charmer",[("Mermatee","gentle, and sailors tell stories about it"),("Shrimpington","dressed in a tuxedo, always"),("Peartle","its shells get made into jewelry")]),
("Libra",2,(10,3),(10,12),"the independent one",[("Mistwisp","nearly invisible, does its own thing"),("Gillzard","basks in the sun, then vanishes"),("Deweaver","builds dew-drop webs to keep its babies safe")]),
("Libra",3,(10,13),(10,22),"the witty one",[("Plotter","steals lunchboxes and gets away with it"),("Mossquack","you never see it coming until it quacks"),("Frostong","plays the Snow Songs with its legs"),("Balllooon","dunk it and it pops right back up")]),
("Scorpio",1,(10,23),(11,1),"the mysterious one",[("Grimmator","hooded and silent; best not be the one it's looking for"),("Estryx","sees everything; nothing gets past it"),("Gargrin","always grinning, and you never know why")]),
("Scorpio",2,(11,2),(11,11),"the legend",[("Murkelpie","those who ride it never agree on what they saw"),("Wampurros","everyone's heard it, no one's seen it"),("Trisnog","no one understands what it truly is")]),
("Scorpio",3,(11,12),(11,21),"the protector",[("Crunchal","snaps at anything that gets too close"),("Quillcicle","covered in spikes that never melt"),("Pikeaxe","breaks through ice like it's nothing"),("Snowiggle","drills right through whatever's in the way")]),
("Sagittarius",1,(11,22),(12,1),"the wanderer",[("Dytiscald","an exceptional swimmer, always on the move"),("Fuegorber","its webs sparkle like fire in the sun"),("Crotaley","you can hear it coming from across the pond")]),
("Sagittarius",2,(12,2),(12,11),"the daredevil",[("Calderon","only rises to stir up giant storms"),("Fizzleech","constantly fizzing, can't sit still"),("Sulfins","smells like rotten eggs and does not care")]),
("Sagittarius",3,(12,12),(12,21),"the big personality",[("Pyrobiid","red-hot, and no two look alike"),("Orcanine","a giant hunter in the water, a howling beast on land"),("Pipesc","keeps the pools clean for everyone"),("Geodillo","looks like a plain rock until you see its sparkly belly")]),
("Capricorn",1,(12,22),(12,31),"the achiever",[("Fountauro","makes a watering hole anywhere it wants"),("Sprinxy","rests like a royal statue"),("Paleogeon","older than the village, and wiser too")]),
("Capricorn",2,(1,1),(1,10),"the old soul",[("Mummussel","some are thousands of years old"),("Geneel","lives in its lamp and likes it there"),("Welapid","lets the breeze carry it, no rush")]),
("Capricorn",3,(1,11),(1,19),"the serious one",[("Silarage","shapeshifts to protect the oasis"),("Scorpiray","watch your step around this one"),("Snapsand","gets mischievous the moment it's bored"),("Nibnile","looks cute, has a temper")]),
("Aquarius",1,(1,20),(1,29),"the true original",[("Flyflake","no two ever look the same"),("Leviatitan","no one knows if it's even real"),("Xolmander","its slime might heal you"),("Kelpromancer","wears a kelp robe and does magic")]),
("Aquarius",2,(1,30),(2,8),"the lovable weirdo",[("Belboggan","belly-slides into the pond during storms"),("Haibyss","scary face, totally harmless"),("Blizzbulb","carries a snow globe on its tail")]),
("Aquarius",3,(2,9),(2,18),"the good friend",[("Platypal","treats every angler like a best friend"),("Currentail","brings good fortune to anyone who sees it"),("Shoral","slow, steady and untouchable")]),
("Pisces",1,(2,19),(2,29),"the dreamer",[("Sloopire","swoops over the swamp at dusk"),("Verterridle","may never grow old"),("Slithice","slips through the cracks like it's made of ice")]),
("Pisces",2,(3,1),(3,10),"the gentle soul",[("Mucklog","appears for travelers who are lost"),("Aroughcun","careful, clever fingers for everything"),("Brrbot","stays in its calm cold corner, never bothered"),("Zoggy","takes little hops, carrying a lot")]),
("Pisces",3,(3,11),(3,20),"the deep one",[("Baikalusud","rules the deepest, darkest waters"),("Bubow","drills right through the ice to get what it wants"),("Lemunk","a presence you will never forget")]),
]
SPECIAL = {(2,29):("Sareva","the rarest birthday gets the rarest Pritter: Elder Harry's old racehorse"),
           (6,21):("Phylux","born on the longest day: the Guardian of light"),
           (12,21):("Phynox","born on the longest night: the Guardian of the dark")}
ELEM={"Aries":"Fire","Leo":"Fire","Sagittarius":"Fire","Taurus":"Earth","Virgo":"Earth","Capricorn":"Earth","Gemini":"Air","Libra":"Air","Aquarius":"Air","Cancer":"Water","Scorpio":"Water","Pisces":"Water"}
LEGEND={"Leviatitan","Murkelpie","Wampurros","Calderon","Dracorno","Fountauro","Silarage","Orcanine","Baikalusud"}
SIGNS={}
for sign,dn,s0,e0,flav,ps in DEC:
    SIGNS.setdefault(sign,[]).append((dn,s0,e0,flav,ps))
def days(s0,e0):
    y=2024; a=dt.date(y,*s0); b=dt.date(y if e0>=s0 else y+1,*e0)
    out=[]
    while a<=b: out.append(a); a+=dt.timedelta(1)
    return out
rows=[]
for sign,decs in SIGNS.items():
    alld=[d for _,s0,e0,_,_ in decs for d in days(s0,e0)]
    free=[d for d in alld if (d.month,d.day) not in SPECIAL]
    plist=[(dn,flav,p,w) for dn,_,_,flav,ps in decs for p,w in ps]
    cnt={p:3 for _,_,p,_ in plist}
    diff=len(free)-3*len(plist)
    order=[p for _,_,p,_ in plist]
    if diff<0:
        leg=[p for p in order if p in LEGEND]
        for p in leg[:(-diff)]: cnt[p]=2
        assert len(leg)>=-diff, sign
    else:
        for p in [p for p in order if p not in LEGEND][:diff]: cnt[p]=4
    # lay out by decan groups in order, greedy no-repeat within group
    seq=[]
    for dn,_,_,flav,ps in decs:
        rem={p:cnt[p] for p,_ in ps}
        while sum(rem.values()):
            last=seq[-1][0] if seq else None
            cands=sorted([p for p in rem if rem[p] and p!=last], key=lambda p:-rem[p])
            p=cands[0]; rem[p]-=1
            seq.append((p,dn,flav,dict(ps)[p]))
    assert len(seq)==len(free)
    it=iter(seq)
    for d in alld:
        key=(d.month,d.day)
        if key in SPECIAL:
            name,why=SPECIAL[key]; dn,flav='-','a special birthday'
        else:
            name,dn,flav,why=next(it)
        rows.append(dict(date=d.strftime('%b %-d'),m=d.month,dd=d.day,sign=sign,decan=dn,element=ELEM[sign],flavor=flav,pritter=name,why=why))
rows.sort(key=lambda r:(r['m'],r['dd']))
assert len(rows)==366
for a,b in zip(rows, rows[1:]+rows[:1]):
    assert a['pritter']!=b['pritter'], (a['date'],b['date'],a['pritter'])
count={}
for r in rows: count[r['pritter']]=count.get(r['pritter'],0)+1
base=[p for *_,ps in DEC for p,_ in ps]; assert len(base)==120 and len(set(base))==120
print({k:sorted(v for v in count.values()).count(k) for k in (1,2,3,4)}, [k for k,v in count.items() if v==2], [k for k,v in count.items() if v==4])
json.dump(rows,open('calendar.json','w'),indent=0)
