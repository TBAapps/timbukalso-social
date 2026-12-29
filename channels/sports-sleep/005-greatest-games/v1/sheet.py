"""sheet.py OUT.jpg key:label key:label ...  -> 2-column contact sheet, each picture leveled to a mean of about 46 like the video."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
ART = '/home/claude/sports-sleep/005v1-art'
def level(im, target=46):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255; m = a.mean()
    g = np.log(target / 255) / np.log(max(m, 1e-3)) if m > target / 255 else 1.0
    return Image.fromarray((np.clip(a ** g, 0, 1) * 255).astype(np.uint8))
out, items = sys.argv[1], [x.split(':', 1) for x in sys.argv[2:]]
W, H, P, T = 950, 534, 30, 50; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
rows = (len(items) + 1) // 2; S = Image.new('RGB', (2 * W + 3 * P, rows * (H + T + P) + P), (28, 24, 22)); d = ImageDraw.Draw(S)
for i, (k, lab) in enumerate(items):
    x, y = P + (i % 2) * (W + P), P + (i // 2) * (H + T + P)
    S.paste(level(Image.open(f'{ART}/{k}.png')).resize((W, H)), (x, y)); d.text((x, y + H + 10), lab, font=F, fill=(200, 190, 170))
S.save(out, quality=88); print(out, S.size)
