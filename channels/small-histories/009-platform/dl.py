"""dl.py <listfile> <url-prefix>: lines 'name fileid' -> art/name.png; logs ids from art/pending.txt; contact sheet /tmp/art_sheet.jpg; reports cream-margin widths."""
import sys, os, subprocess, math, numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pend = {}
for l in open('art/pending.txt'):
    if l.strip(): n, i = l.split(); pend[n] = i
got = []
for l in open(sys.argv[1]):
    if not l.strip(): continue
    n, f = l.split()
    subprocess.run(['curl', '-s', '-o', f'art/{n}.png', sys.argv[2] + f + '.png'], check=True)
    open('art/jobs.txt', 'a').write(f"{n} {pend.get(n,'?')}\n"); got.append(n)
S = Image.new('RGB', (480 * 4, 270 * math.ceil(len(got) / 4)), (40, 40, 40))
for i, n in enumerate(got):
    im = Image.open(f'art/{n}.png').convert('RGB'); S.paste(im.resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
    a = np.asarray(im.convert('L').resize((688, 384))).astype(float)
    def m(arr):
        k = 0
        for c in arr:
            if c.mean() > 215: k += 1
            else: break
        return k
    mx = max(m(a.T), m(a.T[::-1])); my = max(m(a), m(a[::-1]))
    if mx > 26 or my > 15: print('WIDE MARGIN', n, mx, my)
S.save('/tmp/art_sheet.jpg', quality=85); print('GOT', len(got))
