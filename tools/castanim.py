"""The game's cast, drawn straight onto the full pond scene for the "Which Pritter is that?" intro (Nick, Dec 3:
no zoomed screen recording, no cast button or marker; just the pond, the rod and a natural cast).

A Python port of components/FishingRod.tsx in the Pritters repo (spring rod with a secondary bend, a 22-point
Verlet line, the LureCast sprite with its berry, splash drops and ripples), using the same CAST_TUNING numbers.
Stage units: 390 wide, scaled to the 1080-wide video.

    frames, info = cast_frames(bg, title_fn)   # list of RGBA frames at 30 fps, info['whip'] = whip time
"""
import math, os, random
from PIL import Image, ImageDraw

PRITTERS_DIR = os.environ.get('PRITTERS_DIR', '/home/claude/pritters-v2')
W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling for smooth lines

T = dict(rodLen=400, restDeg=17, windupDeg=1, windupK=40, flexGain=0.0055, flexK=300, swingDeg=22, releaseDeg=10,
         whipK=120, whipZ=0.42, whipDelay=0.33, hangLen=90, slack=0.05, flight=1.1, arcH=210, landX=0.5, endScale=0.45)
LW = 29.5
LH = LW * (495 / 230)
ATT_X, ATT_Y = (88 / 230) * LW, (4 / 495) * LH
WATER_ROW = (229 / 495) * LH
NR, NROD = 22, 18
PIVOT_X, PIVOT_BELOW = 22, 30
GUIDE_AT = [0.4, 0.54, 0.66, 0.77, 0.87, 0.95]
REEL_AT = 0.27
INK = (13, 13, 13, 255)
K = W / 390.0
HL = H / K


def rad(d):
    return d * math.pi / 180


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    return t * t * (3 - 2 * t)


def rod_width(s):
    return lerp(15, 3.4, s ** 0.85)


class Sim:
    def __init__(self, land_y):
        self.gt = 0.0
        self.pivotY = HL + PIVOT_BELOW
        self.rodLen = T['rodLen']
        self.state = 0
        self.th = rad(T['restDeg']); self.thv = 0.0; self.target = self.th; self.k = 70; self.z = 0.8
        self.phi = 0.0; self.phiv = 0.0
        self.pts = [0.0] * ((NROD + 1) * 3)
        self.rx = [0.0] * NR; self.ry = [0.0] * NR; self.rpx = [0.0] * NR; self.rpy = [0.0] * NR
        self.ropeLen = T['hangLen']; self.slack = T['slack']; self.reelAng = 0.0
        self.mode = 0; self.lx = 0.0; self.ly = 0.0; self.scale = 1.0; self.angle = 0.0
        self.bob = 0.0; self.bobV = 0.0; self.bobT = 0.0
        self.t = 0.0; self.dur = 1.0; self.x0 = self.y0 = self.xT = self.yT = self.yT0 = 0.0
        self.landY = land_y
        self.whipAt = -1; self.relRestAt = -1; self.released = 0
        self.ripples = []; self.drops = []
        self.rnd = random.Random(7)
        self.compute_rod()
        for i in range(NR):
            t = i / (NR - 1)
            self.rx[i] = self.rpx[i] = self.tipX
            self.ry[i] = self.rpy[i] = self.tipY + T['hangLen'] * t

    def set_rod(self, deg, k, z):
        self.target = rad(deg); self.k = k; self.z = z

    def rod_step(self, h):
        c = 2 * self.z * math.sqrt(self.k)
        acc = -self.k * (self.th - self.target) - c * self.thv
        self.thv += acc * h; self.th += self.thv * h
        kb = T['flexK']; cb = 2 * 0.16 * math.sqrt(kb)
        want = clamp(-T['flexGain'] * acc, -0.9, 0.9)
        bacc = -kb * (self.phi - want) - cb * self.phiv
        self.phiv += bacc * h; self.phi += self.phiv * h

    def compute_rod(self):
        seg = self.rodLen / NROD
        x, y = PIVOT_X, self.pivotY
        self.pts[0], self.pts[1], self.pts[2] = x, y, self.th
        for i in range(1, NROD + 1):
            f = (i - 0.5) / NROD
            a = self.th + self.phi * f ** 1.7
            x += math.sin(a) * seg; y -= math.cos(a) * seg
            self.pts[i * 3], self.pts[i * 3 + 1], self.pts[i * 3 + 2] = x, y, a
        self.tipX, self.tipY = x, y

    def rope_sim(self, h, pinned, wind):
        g, damp = 2000, 0.986
        seg = self.ropeLen / (NR - 1)
        for i in range(1, NR):
            vx = (self.rx[i] - self.rpx[i]) * damp; vy = (self.ry[i] - self.rpy[i]) * damp
            self.rpx[i] = self.rx[i]; self.rpy[i] = self.ry[i]
            gg = g * (2.4 if i == NR - 1 and not pinned else 1)
            self.rx[i] += vx + wind * h * h; self.ry[i] += vy + gg * h * h
        self.rx[0] = self.rpx[0] = self.tipX; self.ry[0] = self.rpy[0] = self.tipY
        if pinned:
            self.rx[NR - 1] = self.lx; self.ry[NR - 1] = self.ly
        for _ in range(16):
            for i in range(NR - 1):
                dx = self.rx[i + 1] - self.rx[i]; dy = self.ry[i + 1] - self.ry[i]
                d = math.hypot(dx, dy) or 1e-6
                diff = (d - seg) / d
                w0 = 0 if i == 0 else 1
                w1 = (0 if pinned else 0.55) if i + 1 == NR - 1 else 1
                ws = w0 + w1
                if ws == 0:
                    continue
                self.rx[i] += dx * diff * w0 / ws; self.ry[i] += dy * diff * w0 / ws
                self.rx[i + 1] -= dx * diff * w1 / ws; self.ry[i + 1] -= dy * diff * w1 / ws

    def add_ripple(self, x, y, delay, a, r1):
        self.ripples = self.ripples[-5:]
        self.ripples.append(dict(x=x, y=y, t=-delay, dur=1.1, r1=r1 * (0.55 + 0.45 * T['endScale'] / 0.4) * 0.8, a=a))

    def add_splash(self, x, y, k):
        for _ in range(round(14 * k)):
            a = -math.pi / 2 + (self.rnd.random() - 0.5) * 1.9
            sp = (110 + self.rnd.random() * 190) * k * (0.6 + 0.4 * T['endScale'] / 0.4)
            self.drops = self.drops[-29:]
            self.drops.append(dict(x=x + (self.rnd.random() - 0.5) * 8, y=y, vx=math.cos(a) * sp, vy=math.sin(a) * sp,
                                   t=0, life=0.5 + self.rnd.random() * 0.35, r=1.8 + self.rnd.random() * 2.4))

    def launch(self):
        self.mode = 1; self.t = 0; self.dur = T['flight']
        self.x0, self.y0 = self.lx, self.ly
        self.xT = T['landX'] * 390; self.yT = self.landY
        self.yT0 = self.yT - WATER_ROW * T['endScale']
        self.relRestAt = self.gt + 0.25

    def land(self):
        self.mode = 2; self.bob = 0; self.bobV = 170; self.bobT = 0; self.scale = T['endScale']; self.lx = self.xT
        self.add_splash(self.xT, self.yT, 1)
        self.add_ripple(self.xT, self.yT, 0, 0.9, 70); self.add_ripple(self.xT, self.yT, 0.13, 0.9, 52)
        self.add_ripple(self.xT, self.yT, 0.27, 0.9, 36)
        self.state = 3
        self.landedAt = self.gt

    def update_lure(self, dt):
        if self.mode == 0:
            self.lx, self.ly, self.scale = self.rx[-1], self.ry[-1], 1
        elif self.mode == 1:
            self.t += dt
            u = clamp(self.t / self.dur, 0, 1)
            self.lx = self.x0 + (self.xT - self.x0) * (1 - (1 - u) ** 2.4)
            up = u ** 0.7
            self.ly = self.y0 + (self.yT0 - self.y0) * u ** 1.8 - T['arcH'] * (1 - (2 * up - 1) ** 2)
            self.scale = lerp(1, T['endScale'], smooth(u))
            if u >= 1:
                self.land()
        elif self.mode == 2:
            self.scale = T['endScale']; self.lx = self.xT
            acc = -140 * (self.bob - self.bobT) - 7 * self.bobV
            self.bobV += acc * dt; self.bob += self.bobV * dt
            self.ly = self.yT - WATER_ROW * self.scale + self.bob
        dx = self.rx[-1] - self.rx[-3]; dy = self.ry[-1] - self.ry[-3]
        ang = math.atan2(-dx, dy or 1e-6)
        if self.mode == 2:
            ang = ang * 0.18 + math.sin(self.gt * 1.7) * 0.03
        self.angle = ang

    def step(self, dt):
        self.gt += dt
        now = self.gt
        if self.state == 0:
            self.target = rad(T['restDeg']) + math.sin(now * 1.3) * rad(0.45)
        elif self.state in (1, 5):
            self.target = rad(T['windupDeg']) + math.sin(now * 36) * rad(0.28)
        if self.state == 5 and self.whipAt >= 0 and now >= self.whipAt:
            self.state = 2; self.released = 0; self.whipAt = -1
            self.set_rod(T['swingDeg'], T['whipK'], T['whipZ'])
        n = max(1, math.ceil(dt / (1 / 240))); h = dt / n
        for _ in range(n):
            self.rod_step(h)
        self.compute_rod()
        if self.state == 2 and not self.released and self.th >= rad(T['releaseDeg']):
            self.released = 1; self.launch()
        if self.relRestAt >= 0 and now >= self.relRestAt:
            self.relRestAt = -1; self.set_rod(T['restDeg'], 40, 0.25)
        if self.mode != 0:
            dist = math.hypot(self.lx - self.tipX, self.ly - self.tipY)
            hang = T['hangLen'] * (1 - clamp(self.t / self.dur, 0, 1) if self.mode == 1 else 0)
            tgt = max(hang, dist * (1 + self.slack)); old = self.ropeLen
            self.ropeLen += (tgt - self.ropeLen) * min(1, 26 * dt)
            self.ropeLen = max(self.ropeLen, dist * 1.004)
            if self.ropeLen > old:
                self.reelAng += (self.ropeLen - old) * 0.32
        else:
            self.ropeLen = T['hangLen']
        self.update_lure(dt)
        rn = clamp(math.ceil(dt * 120), 1, 8); rh = dt / rn
        for _ in range(rn):
            self.rope_sim(rh, self.mode != 0, math.sin(now * 0.9) * 40)
        for o in self.drops:
            o['t'] += dt; o['vy'] += 900 * dt; o['x'] += o['vx'] * dt; o['y'] += o['vy'] * dt
        self.drops = [o for o in self.drops if o['t'] <= o['life']]
        for o in self.ripples:
            o['t'] += dt
        self.ripples = [o for o in self.ripples if o['t'] <= o['dur']]


_LURE = None


def lure_sprite():
    global _LURE
    if _LURE is None:
        im = Image.open(PRITTERS_DIR + '/assets/pritters/environment/LureCast.png').convert('RGBA')
        sw, sh = round(LW * K * SS), round(LH * K * SS)
        im = im.resize((sw, sh), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        u = K * SS  # the bait berry (styles.berry*): centre (12, 71) stage units, radius 5.6
        bx, by, br = 12 * u, 71 * u, 5.6 * u
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=(211, 50, 61, 255), outline=INK, width=max(1, round(1.1 * u)))
        d.ellipse((bx - br + 2 * u, by - br + 1.6 * u, bx - br + 5 * u, by - br + 3.6 * u), fill=(255, 255, 255, 190))
        d.ellipse((bx - br + 3.4 * u - 2.2 * u, by - br - 2.6 * u, bx - br + 3.4 * u + 2.2 * u, by - br + 0.6 * u),
                  fill=(61, 154, 58, 255), outline=INK, width=max(1, round(0.8 * u)))
        _LURE = im
    return _LURE


def draw(sim):
    """The rod, line, lure and effects as an RGBA layer (video size)."""
    u = K * SS
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    P = lambda x, y: (x * u, y * u)
    # ripples
    for o in sim.ripples:
        if o['t'] < 0:
            continue
        p = o['t'] / o['dur']; e = 1 - (1 - p) ** 2.2
        r = lerp(3, o['r1'], e); a = (1 - p) * o['a']
        x0, y0 = P(o['x'] - r, o['y'] - r * 0.3); x1, y1 = P(o['x'] + r, o['y'] + r * 0.3)
        d.ellipse((x0, y0, x1, y1), fill=(94, 200, 245, int(31 * a)), outline=(255, 255, 255, int(242 * a)), width=max(1, round(1.6 * u)))
    # line
    pts = [P(sim.rx[i], sim.ry[i]) for i in range(NR)]
    d.line(pts, fill=INK, width=round(3.6 * u), joint='curve')
    d.line(pts, fill=(246, 246, 242, 255), width=round(1.7 * u), joint='curve')
    # lure (clipped at the waterline while floating)
    spr = lure_sprite()
    sc = sim.scale
    im = spr.resize((max(1, round(spr.width * sc)), max(1, round(spr.height * sc))), Image.LANCZOS)
    ax, ay = ATT_X * sc * u, ATT_Y * sc * u
    big = Image.new('RGBA', (im.width * 3, im.height * 3), (0, 0, 0, 0))
    big.alpha_composite(im, (im.width, im.height))
    big = big.rotate(-math.degrees(sim.angle), center=(im.width + ax, im.height + ay), resample=Image.BICUBIC)
    lx, ly = P(sim.lx, sim.ly)
    ox, oy = round(lx - im.width - ax), round(ly - im.height - ay)
    if sim.mode == 2:
        cut = round(sim.yT * u) - oy
        if 0 < cut < big.height:
            big.paste((0, 0, 0, 0), (0, cut, big.width, big.height))
        elif cut <= 0:
            big = Image.new('RGBA', big.size, (0, 0, 0, 0))
        rx_, ry_ = (13 * sc + 3) * u, (4.4 * sc + 1.2) * u
        cx, cy = lx, (sim.yT + 1) * u
        d.ellipse((cx - rx_, cy - ry_, cx + rx_, cy + ry_), outline=(255, 255, 255, 230), width=max(1, round(1.4 * u)))
    lay.alpha_composite(big, (ox, oy))
    # drops
    for o in sim.drops:
        a = clamp((1 - o['t'] / o['life']) * 1.4, 0, 1); r = o['r']
        x0, y0 = P(o['x'] - r, o['y'] - r); x1, y1 = P(o['x'] + r, o['y'] + r)
        d.ellipse((x0, y0, x1, y1), fill=(238, 250, 255, int(255 * a)), outline=(108, 182, 223, int(255 * a)), width=max(1, round(0.8 * u)))
    # rod: outline pass then colour pass, round-capped segments
    for outline in (True, False):
        for i in range(NROD):
            s = (i + 1) / NROD
            w = (rod_width(s) + (4.4 if outline else 0)) * u
            if outline:
                col = INK
            elif s < 0.2:
                col = (107, 53, 19, 255)
            else:
                t = clamp((s - 0.12) / 0.6, 0, 1)
                col = (round(lerp(128, 214, t)), round(lerp(66, 128, t)), round(lerp(24, 46, t)), 255)
            a, b = P(sim.pts[i * 3], sim.pts[i * 3 + 1]), P(sim.pts[i * 3 + 3], sim.pts[i * 3 + 4])
            d.line((a, b), fill=col, width=round(w))
            for c in (a, b):
                d.ellipse((c[0] - w / 2, c[1] - w / 2, c[0] + w / 2, c[1] + w / 2), fill=col)
    # guides and the line running through them
    gp = []
    for gi in range(len(GUIDE_AT) + 1):
        if gi >= len(GUIDE_AT):
            gp.append((sim.pts[NROD * 3], sim.pts[NROD * 3 + 1])); continue
        idx = round(GUIDE_AT[gi] * NROD)
        x, y, a = sim.pts[idx * 3], sim.pts[idx * 3 + 1], sim.pts[idx * 3 + 2]
        off = rod_width(idx / NROD) / 2 + 3.4
        gp.append((x - math.cos(a) * off, y - math.sin(a) * off))
    for (gx, gy) in gp[:-1]:
        c = P(gx, gy); r = 4 * u
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=(207, 213, 218, 255), width=max(1, round(1.4 * u)))
    gl = [P(x, y) for x, y in gp]
    d.line(gl, fill=INK, width=round(3.2 * u), joint='curve')
    d.line(gl, fill=(246, 246, 242, 255), width=round(1.4 * u), joint='curve')
    # reel
    idx = round(REEL_AT * NROD)
    x, y, a = sim.pts[idx * 3], sim.pts[idx * 3 + 1], sim.pts[idx * 3 + 2]
    wr = rod_width(idx / NROD)
    cx, cy = P(x + math.cos(a) * (wr / 2 + 11), y + math.sin(a) * (wr / 2 + 11))
    r = 12 * u
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(142, 151, 158, 255), outline=INK, width=round(3 * u))
    r = 5 * u
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(201, 208, 214, 255))
    kx, ky = cx + math.cos(sim.reelAng) * 17 * u, cy + math.sin(sim.reelAng) * 17 * u
    r = 4 * u
    d.ellipse((kx - r, ky - r, kx + r, ky + r), fill=(58, 63, 68, 255), outline=INK, width=max(1, round(1.6 * u)))
    return lay.resize((W, H), Image.LANCZOS)


def cast_frames(bg, overlay=None, land_y_px=1382, idle=0.35, windup=0.55, after_land=0.45):
    """A natural cast: rest, pull back, whip, the lure flies and splashes down at the centre of the pond.
    Returns (frames, info): RGBA frames at 30 fps; info has 'whip' and 'land' times (s) and 'total'."""
    sim = Sim(land_y_px / K)
    frames, info = [], {}
    dt = 1 / FPS
    t = 0.0
    phase = 'idle'
    while True:
        if phase == 'idle' and t >= idle:
            sim.state = 1; sim.set_rod(T['windupDeg'], T['windupK'], 1.0); phase = 'windup'
        elif phase == 'windup' and t >= idle + windup:
            sim.state = 5; sim.whipAt = sim.gt + T['whipDelay']; phase = 'throw'
            info['whip'] = t + T['whipDelay']
        sim.step(dt)
        if 'land' not in info and sim.mode == 2:
            info['land'] = t
        fr = bg.copy()
        fr.alpha_composite(draw(sim))
        if overlay:
            overlay(fr, t)
        frames.append(fr)
        t += dt
        if 'land' in info and t >= info['land'] + after_land:
            break
        if t > 6:
            break
    info['total'] = len(frames) / FPS
    return frames, info
