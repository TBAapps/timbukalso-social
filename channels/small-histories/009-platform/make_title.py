"""make_title.py: art/title_card.png = art/ref/title_bg.png (a drawn cork board with one big blank sheet pinned in the middle) + the
title-card words in the channel's handwriting font. The card says 'The Eleven Days', not the YouTube title, so the upload title can
still change without a re-render."""
import os, random
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
im = Image.open('art/ref/title_bg.png').convert('RGB'); W, H = im.size
d = ImageDraw.Draw(im); F = '../../fonts/ArchitectsDaughter.ttf'
G = (62, 62, 66); R = (196, 44, 48)
def line(txt, y, size, col=G):
    f = ImageFont.truetype(F, size); w = d.textlength(txt, font=f); x = (W - w) / 2
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)): d.text((x + dx, y + dy), txt, font=f, fill=col)
    return x, w
x, w = line('The Eleven Days', 520, 176)
random.seed(4)
for k in range(3):                                   # hand-drawn red underline
    pts = [(x - 20 + i * (w + 40) / 40, 770 + k * 5 + random.uniform(-3, 3) + 10 * ((i / 40) - .5) ** 2) for i in range(41)]
    d.line(pts, fill=R, width=7)
line('a true story', 850, 96, R)
im.save('art/title_card.png')
