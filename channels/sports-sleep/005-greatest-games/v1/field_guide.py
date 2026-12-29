"""Exact-to-scale layout plans for field pictures (Dec 28 night, after Nick: the kicks kept coming out 70-100 yards away).

World units are yards. X runs across the field (0 = left sideline seen from the kicker, 53.33 = right sideline),
Y is the yard line measured from the goal line being attacked (goal line Y=0, end line Y=-10, the kicker stands at Y>0),
Z is height. A pinhole camera projects everything onto a 1920x1080 plan; the drawing tool then draws over the plan.
"""
import math
from PIL import Image, ImageDraw

W, H = 1920, 1080
FIELD_W = 53.33


class Cam:
    def __init__(self, pos, look, fov=58):
        self.p = pos
        f = [look[i] - pos[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in f)); self.f = [v / n for v in f]
        up = (0, 0, 1)
        r = [up[1] * self.f[2] - up[2] * self.f[1], up[2] * self.f[0] - up[0] * self.f[2], up[0] * self.f[1] - up[1] * self.f[0]]
        n = math.sqrt(sum(v * v for v in r)); self.r = [v / n for v in r]
        self.u = [self.f[1] * self.r[2] - self.f[2] * self.r[1], self.f[2] * self.r[0] - self.f[0] * self.r[2], self.f[0] * self.r[1] - self.f[1] * self.r[0]]
        self.k = (W / 2) / math.tan(math.radians(fov / 2))

    def depth(self, x, y, z=0):
        return sum((v - self.p[i]) * self.f[i] for i, v in enumerate((x, y, z)))

    def clip(self, pts, near=0.5):
        """Cut a polygon (or segment) to the part in front of the camera."""
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            da, db = self.depth(*a) - near, self.depth(*b) - near
            if da >= 0: out.append(a)
            if (da >= 0) != (db >= 0):
                t = da / (da - db); out.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
        return out

    def __call__(self, x, y, z=0):
        d = [x - self.p[0], y - self.p[1], z - self.p[2]]
        zc = sum(d[i] * self.f[i] for i in range(3))
        if zc <= 0.1: return None
        xc = sum(d[i] * self.r[i] for i in range(3)); yc = sum(d[i] * self.u[i] for i in range(3))
        return (W / 2 + self.k * xc / zc, H / 2 - self.k * yc / zc)


def poly(dr, cam, pts, fill, outline=None):
    q = [cam(*p) for p in cam.clip(pts)]
    if len(q) >= 3 and all(q): dr.polygon(q, fill=fill, outline=outline)


def line(dr, cam, a, b, fill, width):
    # clip the segment to points in front of the camera
    da, db = cam.depth(*a) - 0.5, cam.depth(*b) - 0.5
    if da < 0 and db < 0: return
    if da < 0: a = tuple(a[k] + da / (da - db) * (b[k] - a[k]) for k in range(3))
    elif db < 0: b = tuple(a[k] + da / (da - db) * (b[k] - a[k]) for k in range(3))
    pa, pb = cam(*a), cam(*b)
    if pa and pb: dr.line([pa, pb], fill=fill, width=width)


def person(dr, cam, x, y, jersey, pants, helmet, h=2.05, w=0.62, kneel=False, z=0.0):
    """A flat cut-out person facing the camera: helmet, jersey, pants. Height in yards (about 6 ft 2 in)."""
    if kneel: h = 1.25
    def box(z0, z1, ww, col):
        a, b = cam(x - ww / 2, y, z0 + z), cam(x + ww / 2, y, z1 + z)
        if a and b: dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=col)
    box(0, h * 0.5, w * 0.8, pants)
    box(h * 0.5, h * 0.86, w, jersey)
    c, e = cam(x, y, h * 0.93 + z), cam(x + 0.16, y, h * 0.93 + z)
    if c and e:
        r = abs(e[0] - c[0]); dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=helmet)


def ball(dr, cam, x, y, z):
    c, e = cam(x, y, z), cam(x + 0.17, y, z)
    if c and e:
        r = max(abs(e[0] - c[0]), 3); dr.ellipse([c[0] - r * 1.5, c[1] - r, c[0] + r * 1.5, c[1] + r], fill=(120, 70, 35))


def field(dr, cam, ez_fill=(52, 82, 46), far_goal=None, hashes=(23.58, 29.75)):
    g = (58, 92, 50)
    poly(dr, cam, [(0, -10, 0), (FIELD_W, -10, 0), (FIELD_W, 110, 0), (0, 110, 0)], g)
    poly(dr, cam, [(0, -10, 0), (FIELD_W, -10, 0), (FIELD_W, 0, 0), (0, 0, 0)], ez_fill)
    wl = (235, 235, 225)
    for yl in range(0, 101, 5):
        line(dr, cam, (0, yl, 0), (FIELD_W, yl, 0), wl, 5 if yl in (0, 100) else 3)
    line(dr, cam, (0, -10, 0), (FIELD_W, -10, 0), wl, 5)
    line(dr, cam, (0, -10, 0), (0, 110, 0), wl, 6); line(dr, cam, (FIELD_W, -10, 0), (FIELD_W, 110, 0), wl, 6)
    for yl in range(1, 100):
        if yl % 5:
            for hx in hashes:
                line(dr, cam, (hx - 0.33, yl, 0), (hx + 0.33, yl, 0), wl, 2)


def post(dr, cam, y, col=(225, 190, 70), up=10):
    """Slingshot goal post: crossbar ten feet high, uprights 18.5 ft apart (6.17 yd), base post offset back 2 yards."""
    cx = FIELD_W / 2
    line(dr, cam, (cx, y - 2, 0), (cx, y - 2, 2.2), col, 7)
    line(dr, cam, (cx, y - 2, 2.2), (cx, y, 3.33), col, 6)
    line(dr, cam, (cx - 3.08, y, 3.33), (cx + 3.08, y, 3.33), col, 6)
    for s in (-3.08, 3.08):
        line(dr, cam, (cx + s, y, 3.33), (cx + s, y, 3.33 + up), col, 5)


def stands(dr, cam, near_y=110, far_y=-14, height=22, ends='closed', end_low=False, sides=(True, True)):
    c = (40, 34, 32); c2 = (52, 44, 40)
    if sides[0]: poly(dr, cam, [(-4, far_y, 0), (-4, near_y, 0), (-38, near_y, height), (-38, far_y, height)], c)
    if sides[1]: poly(dr, cam, [(FIELD_W + 4, far_y, 0), (FIELD_W + 4, near_y, 0), (FIELD_W + 38, near_y, height), (FIELD_W + 38, far_y, height)], c)
    eh = 5 if end_low else height
    if ends != 'open':
        poly(dr, cam, [(-38, far_y - 26, eh), (FIELD_W + 38, far_y - 26, eh), (FIELD_W + 4, far_y, 0), (-4, far_y, 0)], c2)


def sky(dr, top=(30, 26, 30)):
    dr.rectangle([0, 0, W, H], fill=top)


def kick_plan(path, los, post_y, kick, rush, hold_side='right', ball_at=None, stand_kw=None, ez=(52, 82, 46), cam_back=14, cam_h=7.0, up=10, look_y=None, hashes=(23.58, 29.75), block=False):
    """kick/rush: (jersey, pants, helmet). los = yard line of the line of scrimmage. post_y = 0 (goal line) or -10 (end line)."""
    im = Image.new('RGB', (W, H)); dr = ImageDraw.Draw(im)
    cx = FIELD_W / 2
    hold_y = los + 7
    cam = Cam((cx + 1.0, hold_y + cam_back, cam_h), (cx, (post_y + los) / 2 if look_y is None else look_y, 1.0), fov=62)
    sky(dr); stands(dr, cam, **(stand_kw or {})); field(dr, cam, ez, hashes=hashes)
    post(dr, cam, post_y, up=up)
    # rushing team (far side of the ball), then kicking line, then holder and kicker
    for i in range(11):
        x = cx - 9 + i * 1.8
        person(dr, cam, x, los - 1.2 - (0.8 if i in (0, 10) else 0), *rush)
    for i in range(9):
        x = cx - 6.4 + i * 1.6
        person(dr, cam, x, los + 0.6, *kick)
    person(dr, cam, cx - 1.2, los + 1.8, *kick)  # wing
    person(dr, cam, cx + 1.2, los + 1.8, *kick)
    if block:  # the blocker leaping high in the middle of the far side
        person(dr, cam, cx + 0.3, los - 1.6, *rush, z=0.9)
    person(dr, cam, cx + 0.5, hold_y, *kick, kneel=True)
    person(dr, cam, cx - 0.7, hold_y + 0.4, *kick)  # kicker right beside the holder, just after the kick
    if ball_at: ball(dr, cam, *ball_at)
    im.save(path)
    return cam


