"""Plotter rig for the close-up hook (Dec 7 2026). Like a TV production: the character is drawn ONCE (his game-art
drawing, ink-and-painted flat) and every frame poses the same parts, so nothing flickers between frames.

Parts (page space = the 1536 x 2752 close-up drawing):
  base   flat drawing with the eyes, brows and mouth cleared (they are drawn live below)
  arm    the salute arm cut from the salute drawing (same page, so it registers), posed by rotate + move
  face   eyes (white, pupil, highlight, upper lid), brows, mouth shapes, tongue, blush, drool: drawn in code with the
         same ink color and line weight as the drawing
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from inkpaint import flatten, PALETTE

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
P2 = HERE + '../plotter2/'
INK = PALETTE['line'] + (255,)
FUR = PALETTE['fur'] + (255,)
CREAM = PALETTE['cream'] + (255,)
LW = 13                                       # ink line weight on the page (matches the drawing)
SS = 2                                        # supersample for the face layer

# measured on the page
EYES = [(562, 752), (985, 752)]               # eye centres
ER = 92                                       # eye radius (inside of the outline)
MOUTH = (774, 1079)                          # the little chin/lip dash
MUZZLE = (774, 997)                          # where the muzzle lines meet: the real mouth
ARM_PIVOT = (1500, 1880)                      # shoulder, where the arm leaves the body
TIP = (1290, 1040)                            # middle fingertip in the salute pose


def _palette_snap(img):
    cols = np.array([PALETTE[k] for k in ('fur', 'fur_sh', 'cream', 'cream_sh')], np.float32)
    d = ((img[:, :, None, :3].astype(np.float32) - cols[None, None]) ** 2).sum(-1)
    return cols[d.argmin(-1)].astype(np.uint8)


def build(cache=HERE + 'cache/'):
    os.makedirs(cache, exist_ok=True)
    if os.path.exists(cache + 'base.png') and os.path.exists(cache + 'arm.png'):
        return Image.open(cache + 'base.png'), Image.open(cache + 'arm.png')
    h1 = np.array(Image.open(P2 + 'h1-ready.png').convert('RGB'))
    h3 = np.array(Image.open(P2 + 'h3-salute.png').convert('RGB'))
    f1, f3 = flatten(h1), flatten(h3)
    white1 = h1.min(2) > 238
    # alpha for the base: white connected to the page border is background
    lab, n = ndimage.label(white1)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = (~bg).astype(np.uint8) * 255
    # clear eyes, brows, mouth: inpaint, then snap the patch back to flat colors
    m = np.zeros(f1.shape[:2], np.uint8)
    for cx, cy in EYES:
        cv2.circle(m, (cx, cy), ER + 22, 1, -1)
        cv2.rectangle(m, (cx - 100, cy - 112), (cx + 100, cy - 70), 1, -1)       # brow strip
    cv2.rectangle(m, (MOUTH[0] - 62, MOUTH[1] - 16), (MOUTH[0] + 62, MOUTH[1] + 16), 1, -1)
    patch = cv2.inpaint(f1, m, 9, cv2.INPAINT_TELEA)
    patch = _palette_snap(cv2.medianBlur(patch, 9))
    base = np.where(m[..., None] > 0, patch, f1)
    Image.fromarray(np.dstack([base, alpha])).save(cache + 'base.png')
    # arm: where the salute drawing differs from the ready drawing, minus cream (that is belly shadow, not arm)
    d = np.abs(f3.astype(int) - f1.astype(int)).sum(2) > 60
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    lab, n = ndimage.label(d); sz = ndimage.sum(d, lab, range(1, n + 1))
    arm = lab == (np.argmax(sz) + 1)
    creamish = np.zeros_like(arm)
    for k in ('cream', 'cream_sh'):
        creamish |= (np.abs(f3.astype(int) - np.array(PALETTE[k])).sum(2) < 30)
    arm &= ~creamish
    arm = ndimage.binary_fill_holes(cv2.morphologyEx(arm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
    arm = cv2.GaussianBlur(arm.astype(np.float32), (0, 0), 1.0)
    Image.fromarray(np.dstack([f3, (arm * 255).astype(np.uint8)])).save(cache + 'arm.png')
    return Image.open(cache + 'base.png'), Image.open(cache + 'arm.png')


# ------------------------------------------------------------------ face, drawn live
def _s(v):
    return v * SS


def draw_eye(d, cx, cy, gaze=(0, 0), lid=0.45, mood='plain', squint=0.0):
    """lid: 0 = wide open .. 1 = closed. mood: 'plain' | 'happy' (closed ^ arcs)."""
    r = ER
    box = [_s(cx - r), _s(cy - r), _s(cx + r), _s(cy + r)]
    if mood == 'happy' or lid >= 0.98:
        if lid >= 0.98 and mood != 'happy':
            d.arc([_s(cx - r * 0.85), _s(cy - r * 0.55), _s(cx + r * 0.85), _s(cy + r * 0.55)], 15, 165, fill=INK, width=_s(LW + 3))
            return
        # closed happy eye: an upward arc
        d.arc([_s(cx - r * 0.8), _s(cy - r * 0.35), _s(cx + r * 0.8), _s(cy + r * 0.9)], 200, 340, fill=INK, width=_s(LW + 3))
        return
    d.ellipse(box, fill=(255, 255, 255, 255))
    # pupil, clipped to the eye by drawing then re-covering outside later via mask
    px, py = cx + 22 + gaze[0], cy + 22 + gaze[1]
    pr = 36
    d.ellipse([_s(px - pr), _s(py - pr), _s(px + pr), _s(py + pr)], fill=INK)
    d.ellipse([_s(px - 14 - 8), _s(py - 14 - 8), _s(px - 14 + 8), _s(py - 14 + 8)], fill=(255, 255, 255, 255))
    # upper lid: fur cap from the top of the eye down to the lid line
    ly = cy - r + (2 * r) * lid
    lid_poly = [(_s(cx - r - 4), _s(cy - r - 4)), (_s(cx + r + 4), _s(cy - r - 4)),
                (_s(cx + r + 4), _s(ly - squint * 10)), (_s(cx - r - 4), _s(ly + squint * 10))]
    d.polygon(lid_poly, fill=FUR)
    if lid < 0.98:
        d.line([(_s(cx - r + 2), _s(ly + squint * 10)), (_s(cx + r - 2), _s(ly - squint * 10))], fill=INK, width=_s(LW + 2))
    else:
        d.arc([_s(cx - r * 0.85), _s(cy - r * 0.2), _s(cx + r * 0.85), _s(cy + r * 0.7)], 20, 160, fill=INK, width=_s(LW + 2))


def eye_layer(size, gaze, lid, mood, squint):
    """Eyes on their own layer, clipped to the eye circles, with the outline drawn on top."""
    W, H = size
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mask = Image.new('L', (W * SS, H * SS), 0); dm = ImageDraw.Draw(mask)
    for i, (cx, cy) in enumerate(EYES):
        draw_eye(d, cx, cy, gaze, lid, mood, squint * (1 if i == 0 else -1))
        dm.ellipse([_s(cx - ER), _s(cy - ER), _s(cx + ER), _s(cy + ER)], fill=255)
    if mood != 'happy' and lid < 0.98:
        clipped = Image.new('RGBA', lay.size, (0, 0, 0, 0)); clipped.paste(lay, (0, 0), mask)
        lay = clipped; d = ImageDraw.Draw(lay)
        for cx, cy in EYES:
            d.ellipse([_s(cx - ER - LW / 2), _s(cy - ER - LW / 2), _s(cx + ER + LW / 2), _s(cy + ER + LW / 2)],
                      outline=INK, width=_s(LW))
    return lay


def face_layer(size, pose):
    """pose keys: gaze (dx,dy), lid, mood, squint, brow_y, brow_tilt, brow_lift_r, mouth, tongue (0..1), blush (0..1),
    drool (0..1)"""
    W, H = size
    lay = eye_layer(size, pose.get('gaze', (0, 0)), pose.get('lid', 0.45), pose.get('mood', 'plain'), pose.get('squint', 0))
    d = ImageDraw.Draw(lay)
    # brows: thick rounded strokes
    for i, (cx, cy) in enumerate(EYES):
        y = cy - ER - 34 + pose.get('brow_y', 0) - (pose.get('brow_lift_r', 0) if i == 1 else 0)
        t = pose.get('brow_tilt', 0) * (1 if i == 0 else -1)          # + = angry (inner ends down)
        x0, x1 = cx - 86, cx + 86
        ya, yb = (y - t, y + t) if i == 0 else (y + t, y - t)
        d.line([(_s(x0), _s(ya)), (_s(x1), _s(yb))], fill=INK, width=_s(LW + 6), joint='curve')
        for x, yy in ((x0, ya), (x1, yb)):
            rr = (LW + 6) / 2
            d.ellipse([_s(x - rr), _s(yy - rr), _s(x + rr), _s(yy + rr)], fill=INK)
    # blush
    b = pose.get('blush', 0)
    if b > 0:
        for cx, cy in EYES:
            bx = cx + (-40 if cx < 774 else 40)
            d.ellipse([_s(bx - 70), _s(cy + 120), _s(bx + 70), _s(cy + 165)], fill=PALETTE['blush'] + (int(200 * b),))
    # mouth
    mx, my = MOUTH
    m = pose.get('mouth', 'flat')
    if m == 'flat':
        d.line([(_s(mx - 44), _s(my)), (_s(mx + 44), _s(my))], fill=INK, width=_s(LW))
    elif m == 'tight':
        d.line([(_s(mx - 34), _s(my + 2)), (_s(mx + 34), _s(my - 2))], fill=INK, width=_s(LW + 2))
    elif m == 'smirk':
        d.arc([_s(mx - 48), _s(my - 30), _s(mx + 48), _s(my + 14)], 20, 160, fill=INK, width=_s(LW))
    elif m == 'o':
        # surprised: the mouth drops open from where the muzzle lines meet, small tongue at the bottom
        jx, jy = MUZZLE
        box = [_s(jx - 30), _s(jy - 6), _s(jx + 30), _s(jy + 64)]
        d.ellipse(box, fill=(96, 34, 38, 255))
        d.chord([_s(jx - 24), _s(jy + 30), _s(jx + 24), _s(jy + 62)], 180, 360, fill=PALETTE['pink'] + (255,))
        d.ellipse(box, outline=INK, width=_s(LW))
    elif m in ('open', 'lick'):
        ow, oh = {'open': (40, 34), 'lick': (46, 40)}[m]
        d.ellipse([_s(mx - ow), _s(my - oh * 0.6), _s(mx + ow), _s(my + oh)], fill=(90, 30, 34, 255), outline=INK, width=_s(LW))
    # drool
    dr = pose.get('drool', 0)
    if dr > 0:
        x = mx + 40; y = my + 4
        L = 30 + 110 * dr
        d.line([(_s(x), _s(y)), (_s(x), _s(y + L))], fill=(170, 220, 255, 255), width=_s(14))
        d.ellipse([_s(x - 18), _s(y + L - 8), _s(x + 18), _s(y + L + 30)], fill=(170, 220, 255, 255), outline=INK, width=_s(5))
    return lay.resize((W, H), Image.LANCZOS)


def tongue_layer(size, tip, reach):
    """Tongue from the mouth up toward `tip` (page px); reach 0..1 how far along."""
    W, H = size
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mx, my = MOUTH[0], MOUTH[1] + 6
    ex, ey = mx + (tip[0] - mx) * reach, my + (tip[1] - my) * reach
    pts = [(mx, my)]
    for k in range(1, 9):
        t = k / 8
        bend = math.sin(t * math.pi) * 22
        x = mx + (ex - mx) * t + bend; y = my + (ey - my) * t
        pts.append((x, y))
    w = 54
    d.line([(_s(x), _s(y)) for x, y in pts], fill=INK, width=_s(w + LW * 2), joint='curve')
    d.ellipse([_s(ex - w / 2 - LW), _s(ey - w / 2 - LW), _s(ex + w / 2 + LW), _s(ey + w / 2 + LW)], fill=INK)
    d.line([(_s(x), _s(y)) for x, y in pts], fill=PALETTE['pink'] + (255,), width=_s(w), joint='curve')
    d.ellipse([_s(ex - w / 2), _s(ey - w / 2), _s(ex + w / 2), _s(ey + w / 2)], fill=PALETTE['pink'] + (255,))
    d.line([(_s(x), _s(y)) for x, y in pts[1:-2]], fill=PALETTE['pink_sh'] + (255,), width=_s(6))
    return lay.resize((W, H), Image.LANCZOS)


# ------------------------------------------------------------------ posing
def place_arm(arm, ang=0.0, dx=0.0, dy=0.0):
    """Rotate the arm about the shoulder by ang degrees (+ = counter-clockwise) and move it."""
    out = arm.rotate(ang, resample=Image.BICUBIC, center=ARM_PIVOT, translate=(dx, dy))
    return out


def arm_point(pt, ang, dx, dy):
    a = math.radians(-ang)
    x, y = pt[0] - ARM_PIVOT[0], pt[1] - ARM_PIVOT[1]
    xr = x * math.cos(a) - y * math.sin(a); yr = x * math.sin(a) + y * math.cos(a)
    return xr + ARM_PIVOT[0] + dx, yr + ARM_PIVOT[1] + dy


def crumbs(size, t, origin, seed=3):
    W, H = size
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(seed)
    for _ in range(7):
        vx, vy = rng.uniform(-260, 260), rng.uniform(-420, -160)
        x = origin[0] + vx * t; y = origin[1] + vy * t + 900 * t * t
        r = rng.uniform(7, 13)
        d.ellipse([x - r, y - r, x + r, y + r], fill=PALETTE['dust'] + (255,), outline=INK, width=4)
    return lay


def character(base, arm, pose):
    """Compose the character on the page: base, arm (+ smear ghosts), face, tongue."""
    size = base.size
    page = Image.new('RGBA', size, (0, 0, 0, 0))
    page.alpha_composite(base)
    page.alpha_composite(face_layer(size, pose))
    a = pose.get('arm')
    if a is not None:
        ang, dx, dy = a
        for k, (g, al) in enumerate(pose.get('ghosts', [])):       # smear: fading copies along the path
            gl = place_arm(arm, *g)
            gl.putalpha(gl.split()[3].point(lambda v, al=al: int(v * al)))
            page.alpha_composite(gl)
        page.alpha_composite(place_arm(arm, ang, dx, dy))
        if pose.get('tongue', 0) > 0:
            tip = arm_point(TIP, ang, dx, dy)
            page.alpha_composite(tongue_layer(size, (tip[0] - 10, tip[1] + 60), pose['tongue']))
    if pose.get('crumbs') is not None:
        page.alpha_composite(crumbs(size, *pose['crumbs']))
    return page


def deform(page, sx=1.0, sy=1.0, tilt=0.0):
    """Squash / stretch / tilt the whole character about the bottom centre of the page."""
    if sx == 1 and sy == 1 and tilt == 0:
        return page
    W, H = page.size
    cx, cy = W / 2, H
    M = cv2.getRotationMatrix2D((cx, cy), tilt, 1.0)
    M[0] *= [sx, sx, 1]; M[1] *= [sy, sy, 1]
    M[0, 2] = cx - (M[0, 0] * cx + M[0, 1] * cy); M[1, 2] = cy - (M[1, 0] * cx + M[1, 1] * cy)
    arr = cv2.warpAffine(np.array(page), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return Image.fromarray(arr, 'RGBA')


def lick_drawing(cache=HERE + 'cache/'):
    """The lick pose: one special drawing (his lick drawing, same page), ink-and-painted like the rest."""
    if os.path.exists(cache + 'lick.png'):
        return Image.open(cache + 'lick.png')
    rgb = np.array(Image.open(P2 + 'h5-lick1.png').convert('RGB'))
    f = flatten(rgb)
    # pink only where the drawing is clearly pink (tongue, blush), never on antialiased outline edges
    r, g, b = [rgb[..., i].astype(int) for i in range(3)]
    pink = (r > 205) & (r - g > 55) & (r - b > 40) & (g < 185) & (b > 95) & (b > g - 30)
    pink = cv2.morphologyEx(pink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    tongue = pink & (r < 240)
    f[pink] = PALETTE['blush']; f[tongue] = PALETTE['pink']
    white = rgb.min(2) > 238
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    alpha = (~np.isin(lab, list(border))).astype(np.uint8) * 255
    Image.fromarray(np.dstack([f, alpha])).save(cache + 'lick.png')
    return Image.open(cache + 'lick.png')
