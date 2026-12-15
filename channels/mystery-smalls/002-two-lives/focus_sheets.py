"""focus_sheets.py -> /tmp/fs_<k>.jpg : every drawing once, in story order, 20 to a sheet (5 x 4, 384x216 each) with quarter lines,
its name, and the moves and lengths of the shots that use it. For setting FOCUS in shots.py by eye."""
import sys, subprocess
sys.argv = sys.argv[:1]
import video as v
from PIL import Image, ImageDraw
v.build(); seen = {}
for s in v.S:
    if s.img: seen.setdefault(s.img, []).append(f"{s.o.get('move','in')[0]}{s.end - s.t:.0f}")
names = list(seen); tw, th = 384, 216
for k in range(0, len(names), 20):
    g = names[k:k + 20]; S = Image.new('RGB', (tw * 5, th * 4), (30, 30, 30)); d = ImageDraw.Draw(S)
    for i, n in enumerate(g):
        x, y = (i % 5) * tw, (i // 5) * th
        S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
        for q in (0.25, 0.5, 0.75):
            d.line((x + tw * q, y, x + tw * q, y + th), fill=(0, 160, 255), width=1); d.line((x, y + th * q, x + tw, y + th * q), fill=(0, 160, 255), width=1)
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=(0, 0, 0)); d.rectangle((x, y, x + 150, y + 12), fill=(255, 255, 255))
        d.text((x + 2, y), f"{n} {' '.join(seen[n])}", fill=(200, 0, 0))
    S.save(f'/tmp/fs_{k // 20}.jpg', quality=82)
print(len(names), 'drawings')
