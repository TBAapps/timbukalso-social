# Builds the 005 scripts. Game files live in games/NN-name.md (NN = date order).
# Art cues are numbered by game: [art t05c: ...] is the third drawing of game 5.
# PARTS decides how the games are split into videos; frame/ holds intros and closes.
import re, glob, os
os.chdir('/home/claude/timbukalso-social/channels/sports-sleep/005-greatest-games')
PACE = 27332 / 202.3  # words per minute of video 004's narration
L = 'abcdefghijklmnopqrstuvwxyz'
def spoken(t):
    return [w for l in re.sub(r'\[[^\]]*\]', '', t).split('\n') if not l.startswith('## ') for w in l.split()]
games = sorted(glob.glob('games/*.md'))
for f in games:
    n = int(os.path.basename(f)[:2]); cnt = [0]
    def sub(m):
        i = cnt[0]; cnt[0] += 1
        return '[art t%02d%s:' % (n, L[i] if i < 26 else 'z' + L[i - 26])
    s = re.sub(r'\[art t[A-Za-z0-9]*:', sub, open(f).read())
    open(f, 'w').write(s)
# (output name, title, list of files) -- review file holds all games, no intro/close
PARTS = [('script-all-28-games.md', 'all 28 games for review (no intro or close yet)', games)]
for out, title, files in PARTS:
    body = '\n\n'.join(open(f).read().strip() for f in files)
    words = len(spoken(body)); mins = words / PACE
    hdr = f"# Sports Stories for Sleep 005: The Greatest NFL Games Ever, {title}\n\nAbout {words:,} spoken words, roughly {int(mins//60)} hours {round(mins%60)} minutes at the voice pace of video 004. No Super Bowls. Lines in [brackets] are art notes, not spoken.\n\n"
    open(out, 'w').write(hdr + body + '\n')
    print(out, words, f'{int(mins//60)}h{round(mins%60):02d}m')
    for f in files:
        w = len(spoken(open(f).read())); print('  ', os.path.basename(f), w, round(w / PACE))
