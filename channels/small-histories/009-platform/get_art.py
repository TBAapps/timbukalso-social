"""get_art.py name=url ...            download drawings to art/<name>.png and make a contact sheet (/tmp/art_sheet.jpg)
   get_art.py @<result file> n1 n2 ... the same, reading a saved wait_for_jobs result; job index i -> the i-th name given (index minus the smallest index in the file)
   get_art.py sheet n1 n2 ...         contact sheet only, of drawings already in art/"""
import json, sys, urllib.request, os, math
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]; pairs = []
if a[0].startswith('@'):
    d = json.loads(open(a[0][1:]).read())
    if isinstance(d, list): d = json.loads(d[0]['text'])
    names = a[1:]; lo = min(j['index'] for j in d['jobs'])
    for j in d['jobs']:
        r = j.get('result') or {}
        if r.get('images'): pairs.append((names[j['index'] - lo], r['images'][0]['url']))
        else: print('NOT DONE', j['index'], names[j['index'] - lo], j.get('status'), str(j.get('error'))[:120])
elif a[0] == 'sheet': names = a[1:]
else: pairs = [x.split('=', 1) for x in a]
if pairs:
    names = [n for n, _ in pairs]
    for n, u in pairs: urllib.request.urlretrieve(u, f'art/{n}.png')
cols = 4; tw = 480; th = 270
S = Image.new('RGB', (tw * cols, th * math.ceil(len(names) / cols)), (40, 40, 40))
for i, n in enumerate(names):
    if os.path.exists(f'art/{n}.png'): S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
S.save('/tmp/art_sheet.jpg', quality=88); print(len(names), 'drawings', names)
