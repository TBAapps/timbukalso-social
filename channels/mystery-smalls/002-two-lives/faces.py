"""faces.py name:x:y ...  -> /tmp/faces.jpg : enlarged squares (14% of the width) round the given points, to check the eye patch side."""
import sys
from PIL import Image, ImageDraw
C = [a.split(':') for a in sys.argv[1:]]
S = Image.new('RGB', (400 * 6, 400 * ((len(C) + 5) // 6)), (40, 40, 40))
for i, (n, x, y) in enumerate(C):
    im = Image.open(f'art/{n}.png').convert('RGB'); W, H = im.size; r = int(W * 0.07); x = float(x); y = float(y)
    c = im.crop((int(x * W) - r, int(y * H) - r, int(x * W) + r, int(y * H) + r)).resize((400, 400), Image.LANCZOS)
    ImageDraw.Draw(c).text((6, 6), n, fill=(255, 0, 0)); S.paste(c, ((i % 6) * 400, (i // 6) * 400))
S.save('/tmp/faces.jpg', quality=88)
