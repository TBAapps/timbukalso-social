import re, glob, os
os.chdir('/home/claude/timbukalso-social/channels/sports-sleep/005-greatest-games')
files = sorted(glob.glob('parts/*.md'))
sec = -1
for f in files:
    out=[]
    for line in open(f).read().split('\n'):
        if line.startswith('## '):
            sec += 1; cnt=[0]
        def sub(m):
            l='abcdefghijklmnopqrstuvwxyz'[cnt[0]]; cnt[0]+=1
            return '[art t%02d%s:' % (sec, l)
        line = re.sub(r'\[art t[A-Za-z0-9]*:', sub, line)
        out.append(line)
    open(f,'w').write('\n'.join(out))
body = '\n\n'.join(open(f).read().strip() for f in files)
spoken = re.sub(r'\[[^\]]*\]','',body)
words = len([w for l in spoken.split('\n') if not l.startswith('## ') for w in l.split()])
arts = len(re.findall(r'\[art [ate]', body))
mins = words/(27332/202.3)
h, m = int(mins//60), int(round(mins%60))
hdr = f"""# Sports Stories for Sleep 005: The 20 Greatest NFL Games Ever

Draft 1 for Nick's review. About {words:,} spoken words, which is roughly {h} hours {m} minutes at the voice pace of video 004. {arts} drawings, no real photos.
Twenty games in order, from the 1958 Colts-Giants overtime game to the 2022 Bills-Chiefs "13 seconds" game. No Super Bowls (the first video tells those). Each game runs as long as its story needs.
Same fireplace intro and "Back by the fire" ending as 004. Fire under the whole video, embers at the end.
Lines in [brackets] are art and sound notes, not spoken. Every play drawing is written from behind the play, looking down the field toward the far end zone. Names are spelled normally here; respellings for the voice are in pronounce.json.

"""
open('script.md','w').write(hdr+body+'\n')
print(words, arts, h, m)
for f in files:
    t=open(f).read(); sp=re.sub(r'\[[^\]]*\]','',t)
    print(f, len(sp.split()), round(len(sp.split())/(27332/202.3),1))
