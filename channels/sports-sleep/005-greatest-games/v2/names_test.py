"""005 video 2 names test: A = real spelling, B = one-word respelling (no hyphens). Writes names_test_v2.json."""
import json
T={'qb':'{F} {N} took the snap, and {N} rolled out to his right.','wr':'{F} {N} caught the pass, and {N} ran out of bounds.',
   'k':'{F} {N} lined up the kick, and {N} jumped for joy.','d':'{F} {N} made the tackle, and {N} got right back up.',
   'c':'{F} {N} was the coach, and {N} stood on the sideline.','o':'{F} {N} was the official, and {N} blew the whistle.',
   'p':'A man named {F} {N} was there, and {N} watched it all.'}
L=[('Biletnikoff','Fred','wr','Bilettnikoff'),('Fuqua','Frenchy','wr','Fewkway'),('Karlis','Rich','k','Carliss'),
 ('Vinatieri','Adam','k','Vinnateery'),('Biekert','Greg','d','Beekert'),('Keenum','Case','qb','Keenim'),
 ('Puzzuoli','Dave','d','Puzzoolee'),('Kamara','Alvin','wr','Kamarra'),('Belichick','Bill','c','Bellichick'),
 ('Sewell','Steve','wr','Sool'),('Stabler','Ken','qb','Staybler'),('Myron','Cope','p',None),
 ('Jonckowski','Dick','p','Joncowski'),('Minnifield','Frank','d','Minnyfield'),('Moseley','Mark','k','Mozelee'),
 ('Kubiak','Gary','qb','Koobeeack'),('Janikowski','Sebastian','k','Jannicowski'),('Forbath','Kai','k',None),
 ('Morstead','Thomas','k','Morsted'),('Lamonica','Daryle','qb','Lamonnica'),('Hostetler','Jeff','qb','Hosstetler'),
 ('Bavaro','Mark','wr','Bavarro'),('Seifert','George','c','Syfert'),('Irsay','Robert','p','Ursay'),
 ('Marchibroda','Ted','c','Marchibrohda'),('Castille','Jeremiah','d','Kasteel'),('Byner','Earnest','wr','Bynor'),
 ('Gerela','Roy','k','Jerrella'),('Addai','Joseph','wr','Uhdye'),('Fritsch','Toni','k','Fritch'),
 ('Krause','Paul','d','Krowz'),('Asante','Samuel','d',None),('Gostkowski','Stephen','k',None),
 ('Villapiano','Phil','d',None),('Schottenheimer','Marty','c',None),('Terzian','Armen','o',None),
 ('Swearingen','Fred','o',None),('Wycheck','Frank','wr',None),('Klecko','Joe','d',None),('Levosky','Sharon','p',None),
 ('Stagno','Tony','p',None),('Kolen','Mike','d',None),('Langhorne','Reggie','wr',None),('Laird','Bruce','d',None)]
def s(f,t,n):
    if n=='Myron': return 'A man named Myron Cope was there, and Myron watched it all.'.replace('Myron',f and 'Myron' or n)
    if n=='Asante': return 'Asante Samuel made the tackle, and Asante got right back up.'
    if n=='Levosky': return 'A woman named Sharon Levosky was there, and Levosky watched it all.'
    return T[t].format(F=f,N=n)
A=' <#0.8#> '.join(s(f,t,n) for n,f,t,r in L)
B=' <#0.8#> '.join(s(f,t,r) for n,f,t,r in L if r)
json.dump({'names':L,'A':A,'B':B},open('v2/names_test_v2.json','w'),indent=1)
print(len(A),len(B))
