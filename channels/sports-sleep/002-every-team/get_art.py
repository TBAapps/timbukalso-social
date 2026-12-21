"""get_art.py @<saved wait_for_jobs result> n0 n1 ...   download job i (index minus smallest index) to art/<name>.png, then contact sheet
   get_art.py sheet <out.jpg> n1 n2 ...                  contact sheet of art already in art/ (numbered, captioned)"""
import json, sys, urllib.request, os, math
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
def sheet(out, names, cols=3, tw=640, th=360):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
    rows = math.ceil(len(names) / cols); S = Image.new('RGB', (tw * cols, (th + 34) * rows), (30, 30, 30)); d = ImageDraw.Draw(S)
    for i, n in enumerate(names):
        x, y = (i % cols) * tw, (i // cols) * (th + 34)
        p = next((q for q in (f'art/{n}.png', f'art/{n}.jpg', f'photos/{n}.jpg', f'photos/{n}.png') if os.path.exists(q)), None)
        if p: S.paste(Image.open(p).convert('RGB').resize((tw - 6, th), Image.LANCZOS), (x + 3, y))
        d.text((x + 8, y + th + 5), n, fill=(240, 220, 160), font=f)
    S.save(out, quality=86); print(out, len(names))
if a[0] == 'sheet': sheet(a[1], a[2:])
else:
    d = json.loads(open(a[0][1:]).read()); names = a[1:]; lo = min(j['index'] for j in d['jobs'])
    for j in d['jobs']:
        n = names[j['index'] - lo]; r = j.get('result') or {}
        if r.get('images'): urllib.request.urlretrieve(r['images'][0]['url'], f'art/{n}.png')
        else: print('NOT DONE', j['index'], n, j.get('status'), str(j.get('error'))[:150])
    sheet('/tmp/art_sheet.jpg', names)
