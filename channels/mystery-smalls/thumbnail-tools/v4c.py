"""Video 4 option C rebuilt with the real door photo. Headline variants."""
src = open('v4.py').read(); exec(src[:src.index('house = Image.open')])
house = Image.open(P + '01-house-front-aerial.jpg').convert('RGB'); hc = house.crop((170, 70, 1070, 870))
door = Image.open(P + '16-bedroom-door-writing.jpg').convert('RGB').crop((40, 150, 770, 640))
door = door.resize((door.size[0] * 2, door.size[1] * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
import os, sys; os.makedirs('v4', exist_ok=True); out = []
def build(headline, cork, tag2):
    b = ground(cork); head(b, headline, 14, cork, size=215, maxw=1150 if len(headline) < 9 else 1800, x=50)
    taped(b, hc, (1070, 262, 1850, 262 + int(780 * 800 / 900)), 1.5, None)
    taped(b, door, (390, 400, 390 + 690, 400 + int(690 * 490 / 730)), -3, None)
    redbox(b, '2011: NO CRIME', (1090, 232), 74, -2)
    redbox(b, '2018: JURY DISAGREES', (800, 925), 70, 1.5)
    ch(b, 'l', 520, cork)
    f = f'v4/C2 {tag2} - {"cork" if cork else "paper"}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
for hl, t in (('SOLVED?', 'solved'), ('WHO WROTE THIS?', 'who wrote this')):
    for cork in (True, False): build(hl, cork, t)
sh = Image.new('RGB', (1280 * 2 + 20, 2 * 740 + 200), 'white')
for i, f in enumerate(out):
    im = Image.open(f); sh.paste(im.resize((1280, 720)), ((i % 2) * 1300, (i // 2) * 740)); sh.paste(im.resize((320, 180)), (i * 340, 1490))
sh.save('v4/sheet2.jpg', quality=88); print(out)
