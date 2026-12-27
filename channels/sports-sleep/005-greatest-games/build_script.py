# Builds the 005 scripts. Game files live in games/NN-name.md (NN = rank, 01 = greatest).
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
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = {2: 'twenty', 3: 'thirty'}
def words(n):
    return ONES[n] if n < 20 else TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')
def game_text(f):
    n = int(os.path.basename(f)[:2]); t = open(f).read().strip().split('\n', 1)
    title = t[0][3:]
    return f"## Number {n}: {title}\n\nNumber {words(n)}.\n\n<#2.0#>\n{t[1].lstrip()}"
def g(a, b): return [f for f in games if a <= int(os.path.basename(f)[:2]) <= b]
# (output name, title, intro, games, close)
PARTS = [
    ('script-video-1.md', 'Part One, numbers 1 to 7', 'frame/v1-intro.md', g(1, 7), 'frame/v1-close.md'),
    ('script-video-2.md', 'Part Two, numbers 8 to 19', 'frame/v2-intro.md', g(8, 19), 'frame/v2-close.md'),
    ('script-video-3.md', 'Part Three, numbers 20 to 33', 'frame/v3-intro.md', g(20, 33), 'frame/v3-close.md'),
]
for out, title, intro, files, close in PARTS:
    pieces = [open(intro).read().strip()] + [game_text(f) for f in files] + [open(close).read().strip()]
    body = '\n\n'.join(pieces)
    w = len(spoken(body)); mins = w / PACE
    hdr = f"# Sports Stories for Sleep 005: The 33 Greatest NFL Games Ever, {title}\n\nAbout {w:,} spoken words, roughly {int(mins//60)} hours {round(mins%60)} minutes at the voice pace of video 004. No Super Bowls. Lines in [brackets] are art notes, and <#2.0#> is a pause, neither is spoken.\n\n"
    open(out, 'w').write(hdr + body + '\n')
    print(out, w, f'{int(mins//60)}h{round(mins%60):02d}m')
    for f in [intro] + files + [close]:
        x = len(spoken(open(f).read())); print('  ', os.path.basename(f), x, round(x / PACE))
