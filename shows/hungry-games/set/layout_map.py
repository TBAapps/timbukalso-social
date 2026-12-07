"""Top-down layout map of the Hungry Games arena (set design gate, Dec 7 2026)."""
import math, os
from PIL import Image, ImageDraw, ImageFont
F = '/home/claude/timbukalso-social/tools/fonts/'
def fo(s, f='Baloo2_800ExtraBold.ttf'): return ImageFont.truetype(F + f, s)
W = H = 1800
im = Image.new('RGB', (W, H), (250, 246, 234)); d = ImageDraw.Draw(im)
CX, CY = 900, 900
INK = (40, 40, 40)
# forest wall
d.ellipse((CX-820, CY-820, CX+820, CY+820), fill=(76, 128, 72))
for k in range(64):
    a = k / 64 * 2 * math.pi
    x, y = CX + 770*math.cos(a), CY + 770*math.sin(a)
    d.ellipse((x-46, y-46, x+46, y+46), fill=(52, 100, 54), outline=(30, 70, 36), width=3)
# meadow
d.ellipse((CX-690, CY-690, CX+690, CY+690), fill=(170, 210, 110), outline=(120, 160, 70), width=4)
# picnic-blanket checker ring under the horn
d.ellipse((CX-230, CY-230, CX+230, CY+230), fill=(220, 70, 60))
for r in range(-230, 230, 46):
    for c in range(-230, 230, 46):
        if (r//46 + c//46) % 2 == 0 and (r+23)**2 + (c+23)**2 < 225**2:
            d.rectangle((CX+c, CY+r, CX+c+46, CY+r+46), fill=(250, 240, 230))
# Snackucopia: horn, mouth opens SOUTH toward Plotter / camera
horn = [(CX-60, CY-210), (CX+60, CY-210), (CX+130, CY+40), (CX+150, CY+120), (CX-150, CY+120), (CX-130, CY+40)]
d.polygon(horn, fill=(236, 184, 60), outline=INK, width=5)
d.ellipse((CX-150, CY+80, CX+150, CY+160), fill=(120, 70, 30), outline=INK, width=5)
for i, (dx, dy, col) in enumerate([(-110, 190, (230, 60, 60)), (-40, 210, (250, 200, 90)), (40, 200, (150, 90, 50)),
                                   (110, 185, (90, 170, 230)), (0, 250, (240, 140, 180)), (-80, 260, (250, 230, 120)), (80, 255, (200, 120, 60))]):
    d.ellipse((CX+dx-30, CY+dy-30, CX+dx+30, CY+dy+30), fill=col, outline=INK, width=3)
d.text((CX, CY-60), 'SNACKUCOPIA', font=fo(40), fill=INK, anchor='mm')
d.text((CX, CY-20), 'mouth opens south', font=fo(26), fill=INK, anchor='mm')
# 6 dinner-plate launch pads on a ring, all facing center
R = 470
names = ['PLOTTER', 'rival 2', 'rival 3', 'rival 4', 'rival 5', 'rival 6']
for i, n in enumerate(names):
    a = math.pi/2 + i * 2*math.pi/6   # i=0 at south
    x, y = CX + R*math.cos(a), CY + R*math.sin(a)
    big = i == 0
    rr = 82 if big else 66
    d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(255, 255, 255), outline=(60, 90, 160) if big else INK, width=8 if big else 4)
    d.ellipse((x-rr*0.62, y-rr*0.62, x+rr*0.62, y+rr*0.62), outline=(160, 180, 220), width=4)
    # facing arrow toward center
    ux, uy = (CX-x)/R, (CY-y)/R
    sx, sy, ex, ey = x+ux*rr*0.2, y+uy*rr*0.2, x+ux*(rr+70), y+uy*(rr+70)
    d.line((sx, sy, ex, ey), fill=(200, 40, 40), width=8)
    px, py = -uy, ux
    d.polygon([(ex+ux*26, ey+uy*26), (ex+px*18, ey+py*18), (ex-px*18, ey-py*18)], fill=(200, 40, 40))
    lx, ly = (x - 150, y + 20) if big else (x - ux*(rr+40), y - uy*(rr+40))
    d.text((lx, ly), n, font=fo(40 if big else 30), fill=(30, 50, 120) if big else INK, anchor='mm')
# gong (dinner gong) NE, countdown board N
gx, gy = CX+330, CY-560
d.ellipse((gx-55, gy-55, gx+55, gy+55), fill=(214, 164, 40), outline=INK, width=5)
d.text((gx+70, gy), 'DINNER GONG', font=fo(30), fill=INK, anchor='lm')
d.rounded_rectangle((CX-170, CY-760, CX+170, CY-640), 16, fill=(30, 30, 40), outline=INK, width=5)
d.text((CX, CY-700), '10', font=fo(72, 'VT323_400Regular.ttf'), fill=(255, 90, 60), anchor='mm')
d.text((CX, CY-620), 'COUNTDOWN BOARD (behind the horn)', font=fo(26), fill=(250, 250, 250), anchor='mm')
# cameras
def cam(x, y, ang, label, col=(20, 20, 20)):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    tip = (x+ux*90, y+uy*90)
    d.polygon([(x, y), (tip[0]+px*48, tip[1]+py*48), (tip[0]-px*48, tip[1]-py*48)], fill=(*col,), outline=INK)
    d.rectangle((x-22, y-22, x+22, y+22), fill=(255, 220, 0), outline=INK, width=4)
    d.text((x, y), label, font=fo(30), fill=INK, anchor='mm')
cam(CX, CY+870, -90, 'A', (120, 120, 120))          # wide high, from south
cam(CX+190, CY+650, -115, 'B', (120, 120, 120))      # over Plotter's shoulder
cam(CX+110, CY+300, 105, 'C', (120, 120, 120))        # from inside the horn mouth toward Plotter
cam(CX+600, CY+130, 200, 'D', (120, 120, 120))      # side, along the ring (rivals in profile)
# legend
d.rounded_rectangle((20, 1480, 780, 1780), 18, fill=(255, 255, 255), outline=INK, width=3)
y = 1500
for t in ['THE HUNGRY GAMES: ARENA LAYOUT (top view)', 'red arrows = which way everyone faces',
          'A  wide, high, from the south (hook / title)', 'B  over Plotter\'s shoulder: his back, horn ahead',
          'C  from the horn mouth: Plotter\'s face, the snacks\' POV', 'D  along the ring: rivals in profile']:
    d.text((60, y), t, font=fo(26 if y > 1500 else 28), fill=INK); y += 44
d.text((W-40, 40), 'N up. Plotter on the south plate, nearest camera.', font=fo(28), fill=INK, anchor='ra')
im.save(os.path.dirname(os.path.abspath(__file__)) + '/layout-map.png')
