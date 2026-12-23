"""make_title.py: art/title_card.png = the drawn cork board with one blank sheet (003-boulder/art/ref/title_bg.png) + the title words."""
import os, random
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
im = Image.open('../003-boulder/art/ref/title_bg.png').convert('RGB'); W, H = im.size
d = ImageDraw.Draw(im); F = '../../fonts/ArchitectsDaughter.ttf'; G = (62, 62, 66); R = (196, 44, 48); k = W / 2752
def line(txt, y, size, col=G):
    f = ImageFont.truetype(F, int(size * k)); w = d.textlength(txt, font=f); x = (W - w) / 2
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)): d.text((x + dx, y * k + dy), txt, font=f, fill=col)
    return x, w
line('The Spreckels', 440, 150); x, w = line('Mansion Case', 610, 150)
random.seed(4)
for j in range(3):
    pts = [(x - 20 + i * (w + 40) / 40, (815 + j * 5) * k + random.uniform(-3, 3)) for i in range(41)]
    d.line(pts, fill=R, width=7)
line('a true story', 880, 92, R)
im.save('art/title_card.png'); print(im.size)
