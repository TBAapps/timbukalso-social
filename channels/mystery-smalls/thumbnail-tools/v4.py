"""Video 4 (Spreckels Mansion) thumbnail options, 1920x1080, cork. Helpers from final.py / finals.py."""
src = open('final.py').read(); exec(src[:src.index('names = [build')])
P = CH + '004-mansion/photos/'
def ch(b, side, h, cork):
    c = charles2(h, outline=7 if cork else 5)
    if side == 'r': c = ImageOps.mirror(c); b.alpha_composite(c, (W - c.size[0] + 30, H - c.size[1] + 24))
    else: b.alpha_composite(c, (-30, H - c.size[1] + 24))
def boxfor(im, x, y, w): return (x, y, x + w, y + int(w * im.size[1] / im.size[0]))
def note(base, lines, xy, size, ang):
    f = ImageFont.truetype(FB, size); d0 = ImageDraw.Draw(base); tw = max(int(d0.textlength(l, font=f)) for l in lines); lh = int(size * 1.2)
    t = Image.new('RGBA', (tw + 90, lh * len(lines) + 70), (255, 255, 255, 255)); d = ImageDraw.Draw(t)
    for i, l in enumerate(lines): d.text((45, 30 + i * lh), l, font=f, fill=(20, 20, 22))
    sh = Image.new('RGBA', t.size, (0, 0, 0, 110)).rotate(ang, expand=True, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(sh, (xy[0] + 10, xy[1] + 14)); base.alpha_composite(t, xy)
house = Image.open(P + '01-house-front-aerial.jpg').convert('RGB')
hc = house.crop((0, 60, 1500, 960))                      # 5:3
door = Image.open(P + '05-bedroom-door-message-blanked.jpg').convert('RGB').crop((60, 40, 1000, 1500))
import os, sys; os.makedirs('v4', exist_ok=True); out = []
for cork in ((True, False) if len(sys.argv) > 1 else (True,)):
    tag = 'cork' if cork else 'paper'
    # A: sheriff vs jury
    b = ground(cork); head(b, 'POLICE SAID NO CRIME', 18, cork)
    taped(b, hc, (60, 330, 1270, 1056), -1.5, None)
    marker_ellipse(b, 665, 660, 290, 205, w=16, seed=5)
    redbox(b, 'A JURY DISAGREED', (330, 215), 118, -3)
    ch(b, 'r', 600, cork); f = f'v4/A sheriff vs jury - {tag}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
    # B: the door
    b = ground(cork); head(b, 'WHO WROTE THIS?', 18, cork, maxw=1240, size=170, x=640)
    taped(b, door, (90, 70, 90 + 440, 70 + int(440 * 1460 / 940)), -2.5, None)
    note(b, ['SHE SAVED HIM', 'CAN YOU', 'SAVE HER'], (640, 300), 104, 2)
    marker_arrow(b, (690, 400), (480, 300), w=17)
    redbox(b, 'PAINTED ON HER DOOR', (610, 850), 66, -2)
    ch(b, 'r', 560, cork); f = f'v4/B the door - {tag}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
    # C: two pictures, two answers
    b = ground(cork); head(b, 'CASE CLOSED?', 14, cork, size=200, maxw=1500, x=420)
    taped(b, hc, (520, 300, 1840, 1092 - 100), 1.5, None)
    taped(b, door, (560, 430, 560 + 300, 430 + int(300 * 1460 / 940)), -5, None)
    redbox(b, '2011: NO CRIME', (900, 290), 92, -2)
    redbox(b, '2018: JURY DISAGREES', (800, 850), 76, 2)
    ch(b, 'l', 600, cork); f = f'v4/C case closed - {tag}.jpg'; b.convert('RGB').save(f, quality=94); out.append(f)
sh = Image.new('RGB', (1280 * 2 + 20, 2 * 740 + 200), 'white')
for i, f in enumerate(out[:3]):
    im = Image.open(f); assert im.size == (1920, 1080); sh.paste(im.resize((1280, 720)), ((i % 2) * 1300, (i // 2) * 740)); sh.paste(im.resize((320, 180)), (1300 + i * 340, 760 + 740 - 740 + 20))
sh.save('v4/sheet.jpg', quality=88); print(out)
