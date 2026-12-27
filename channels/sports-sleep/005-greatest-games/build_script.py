import re, glob, os
os.chdir('/home/claude/timbukalso-social/channels/sports-sleep/005-greatest-games')
PACE = 27332/202.3  # words per minute of video 004's narration
PARTS = [
    ('parts', 'script-part1.md', 'Part 1: games 1 to 10, from the 1958 Colts-Giants overtime game to The Catch in January 1982.'),
    ('parts2', 'script-part2.md', 'Part 2: games 11 to 20, from The Drive in January 1987 to the 2022 Bills-Chiefs "13 seconds" game.'),
]
def spoken(t):
    return [w for l in re.sub(r'\[[^\]]*\]', '', t).split('\n') if not l.startswith('## ') for w in l.split()]
for folder, out, desc in PARTS:
    files = sorted(glob.glob(folder + '/*.md'))
    sec = -1
    for f in files:
        lines = []
        for line in open(f).read().split('\n'):
            if line.startswith('## '):
                sec += 1; cnt = [0]
            def sub(m):
                L = 'abcdefghijklmnopqrstuvwxyz'
                l = L[cnt[0]] if cnt[0] < 26 else 'z' + L[cnt[0] - 26]; cnt[0] += 1
                return '[art t%02d%s:' % (sec, l)
            line = re.sub(r'\[art t[A-Za-z0-9]*:', sub, line)
            lines.append(line)
        open(f, 'w').write('\n'.join(lines))
    body = '\n\n'.join(open(f).read().strip() for f in files)
    words = len(spoken(body))
    arts = len(re.findall(r'\[art [ate]', body))
    mins = words / PACE
    h, m = int(mins // 60), int(round(mins % 60))
    hdr = f"""# Sports Stories for Sleep 005: The 20 Greatest NFL Games Ever, {desc.split(':')[0]}

For Nick's review. About {words:,} spoken words, which is roughly {h} hours {m} minutes at the voice pace of video 004. {arts} drawings, no real photos.
{desc} No Super Bowls (video 001 tells those). Each game runs as long as its story needs.
Same fireplace intro and "Back by the fire" ending as 004. Fire under the whole video, embers at the end.
Lines in [brackets] are art and sound notes, not spoken. Every play drawing is written from behind the play, looking down the field toward the far end zone. Names are spelled normally here; respellings for the voice are in pronounce.json.

"""
    open(out, 'w').write(hdr + body + '\n')
    print(out, words, arts, f'{h}h{m:02d}m')
    for f in files:
        w = len(spoken(open(f).read()))
        print('  ', f, w, round(w / PACE))
