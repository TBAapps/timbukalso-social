"""Plans for the Dec 28 night redo of every field-goal and end-zone picture Nick flagged (see field_guide.py)."""
from field_guide import *
C = 26.67
RED = ((150, 30, 30), (225, 220, 210), (150, 30, 30)); WHT = ((225, 222, 215), (225, 222, 215), (225, 222, 215))
DOLW = ((225, 222, 215), (225, 222, 215), (225, 222, 215)); AQUA = ((40, 140, 135), (225, 222, 215), (225, 222, 215))
CHG = ((225, 222, 215), (225, 222, 215), (30, 40, 90)); BILLS = ((40, 60, 160), (225, 222, 215), (225, 222, 215))
OIL = ((225, 222, 215), (130, 170, 210), (130, 170, 210)); BUFW = ((225, 222, 215), (225, 222, 215), (225, 222, 215))
NINERS = ((150, 30, 30), (200, 170, 90), (200, 170, 90)); DAL = ((225, 222, 215), (150, 165, 180), (180, 185, 190))
FAN = ((70, 60, 55), (60, 55, 50), (90, 75, 60))
P = '/tmp/plans/'
import os; os.makedirs(P, exist_ok=True)
OLD = (20.0, 33.33)  # hash marks before 1972
kick_plan(P + 't07k.png', los=24, post_y=0, kick=RED, rush=DOLW, ball_at=(C + 4.2, 1, 7.0), stand_kw=dict(end_low=True), up=6.7, hashes=OLD)
kick_plan(P + 't07p.png', los=30, post_y=0, kick=DOLW, rush=RED, ball_at=(C + 0.3, 6, 7.0), stand_kw=dict(end_low=True), up=6.7, hashes=OLD)
kick_plan(P + 't06q.png', los=31, post_y=-10, kick=RED, rush=BUFW, ball_at=(C, 6, 9.0), stand_kw=dict(height=30))
kick_plan(P + 't05p.png', los=15, post_y=-10, kick=BILLS, rush=OIL, ball_at=(C, 0, 6.0), stand_kw=dict(height=18))
kick_plan(P + 't04o.png', los=12, post_y=-10, kick=CHG, rush=AQUA, ball_at=(C, -3, 5.0), stand_kw=dict(height=26, end_low=True))
kick_plan(P + 't04l.png', los=26, post_y=-10, kick=AQUA, rush=CHG, ball_at=(C + 0.3, 24.8, 3.7), stand_kw=dict(height=26, end_low=True), block=True)

def scene(path, cam, people, balls, ez=(52, 82, 46), stand_kw=None, post_y=-10, fans=None, hashes=(23.58, 29.75)):
    im = Image.new('RGB', (W, H)); dr = ImageDraw.Draw(im)
    sky(dr); stands(dr, cam, **(stand_kw or {})); field(dr, cam, ez, hashes=hashes); post(dr, cam, post_y)
    for f in (fans or []): person(dr, cam, *f[:2], *FAN, h=1.85)
    for p in sorted(people, key=lambda p: -cam.depth(p[0], p[1], 0)):
        x, y, team = p[:3]; kw = p[3] if len(p) > 3 else {}
        person(dr, cam, x, y, *team, **kw)
    for b in balls: ball(dr, cam, *b)
    im.save(path); return cam

# Gabriel Davis's go-ahead touchdown: a 19-yard pass over the middle, caught in the end zone.
cam = Cam((C - 1, 12, 2.6), (C + 1, -4, 1.8), fov=60)
scene(P + 't06h.png', cam,
      [(C + 1.5, -4.5, BUFW, dict(z=0.7)), (C + 2.6, -3.4, RED, dict(z=0.4)), (C - 6, -2, RED), (C - 9, -6, BUFW), (C + 9, -5, RED),
       (C + 12, -1, BUFW), (C - 3, 3, RED), (C - 12, 5, RED), (C + 15, 6, RED)],
      [(C + 1.5, -4.5, 3.3)], stand_kw=dict(height=30))

# Montana rolls right (from Nick's frames): near the end zone, near the right sideline, backpedaling, two big Cowboys on him.
RZ = (95, 30, 32)
cam = Cam((35, 25, 5.5), (42, 3, 0.5), fov=62)
line_players = [(33 + i * 1.7, 6.8, NINERS) for i in range(5)] + [(32.5 + i * 2.0, 5.4, DAL) for i in range(4)]
scene(P + 't02l.png', cam,
      line_players + [(46.5, 13.5, NINERS), (44.2, 11.6, DAL, dict(h=2.25, z=0.3)), (42.6, 12.8, DAL),
                      (19, -8.2, NINERS), (20.3, -7.4, DAL), (31, -3, DAL), (36, -5, NINERS), (12, -2, DAL)],
      [(46.2, 13.5, 2.25)], ez=RZ, stand_kw=dict(height=25),
      fans=[(x, -12.5) for x in range(0, 54, 2)] + [(55.5, y) for y in range(-10, 30, 2)])

# The Catch (from Nick's frames): Clark leaping at the back of the end zone, on the left side of the end zone from this view.
cam = Cam((20, 3, 1.7), (20.5, -9, 2.6), fov=60)
scene(P + 't02m.png', cam,
      [(18.8, -8.6, NINERS, dict(z=0.95)), (20.0, -7.6, DAL, dict(z=0.25)), (14.5, -1.5, DAL), (25.5, -2.0, NINERS)],
      [(18.8, -8.6, 3.75)], ez=RZ, stand_kw=dict(height=25),
      fans=[(x + 0.5, -12.0 - (x % 3) * 0.4) for x in range(-2, 56, 1)])
print('ok')
