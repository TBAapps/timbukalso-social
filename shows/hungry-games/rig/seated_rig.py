"""Seated Plotter (reverse shot from the horn): the game-art-matched seated drawing k0-stare with its face cleared,
and a live face drawn in code in his locked palette (same system as the close-up rig, scaled to this drawing).

Measured on k0-stare (2048 px page): eye centres (902,555) and (1150,552), white radius ~46, ink ~9 px,
nose drop ends at (1012,662) where the muzzle lines meet = the real mouth.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage
from inkpaint import flatten, PALETTE
from plotter_rig import _palette_snap

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
P2 = HERE + '../plotter2/'
INK = PALETTE['line'] + (255,)
FUR = PALETTE['fur'] + (255,)
SS = 3
EYES = [(902, 555), (1150, 552)]
ER = 47
LW = 9
JOIN = (1012, 664)          # where the nose line meets the muzzle: mouths hang from here
CHEEK_L, CHEEK_R = (902, 676), (1124, 678)


def build(cache=HERE + 'cache/'):
    p = cache + 'seated-base.png'
    if os.path.exists(p):
        return Image.open(p)
    src = np.array(Image.open(P2 + 'k0-stare.png').convert('RGB'))
    f = flatten(src)
    white = src.min(2) > 238
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    alpha = (~np.isin(lab, list(border))).astype(np.uint8) * 255
    m = np.zeros(f.shape[:2], np.uint8)
    for cx, cy in EYES:
        cv2.circle(m, (cx, cy), ER + 14, 1, -1)
        cv2.rectangle(m, (cx - 58, cy - 110), (cx + 58, cy - 74), 1, -1)          # brows
    # mouth, tongue and drool: everything under the muzzle line
    patch = cv2.inpaint(f, m, 11, cv2.INPAINT_TELEA)
    patch = _palette_snap(cv2.medianBlur(patch, 11))
    base = np.where(m[..., None] > 0, patch, f)
    # the muzzle under the nose is plain cream: paint it flat rather than guessing from the old open mouth
    mm = np.zeros(f.shape[:2], np.uint8)
    cv2.ellipse(mm, (1015, 732), (150, 60), 0, 0, 360, 1, -1)
    cv2.rectangle(mm, (1095, 700), (1150, 792), 1, -1)
    mm[:668] = 0
    mm[774:] = 0
    base[mm > 0] = PALETTE['cream']
    Image.fromarray(np.dstack([base, alpha])).save(p)
    return Image.open(p)


def _s(v):
    return v * SS


def _bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def _stroke(d, pts, w, col=INK):
    d.line([(_s(x), _s(y)) for x, y in pts], fill=col, width=_s(w), joint='curve')
    for x, y in (pts[0], pts[-1]):
        d.ellipse([_s(x - w / 2), _s(y - w / 2), _s(x + w / 2), _s(y + w / 2)], fill=col)


def _eye(d, cx, cy, gaze, lid, closed=False):
    r = ER
    if closed:
        _stroke(d, _bez((cx - r * 0.85, cy + 4), (cx, cy + r * 0.55), (cx + r * 0.85, cy + 4)), LW + 2)
        return
    d.ellipse([_s(cx - r), _s(cy - r), _s(cx + r), _s(cy + r)], fill=(255, 255, 255, 255))
    px, py = cx + gaze[0], cy + gaze[1]
    pr = 22
    d.ellipse([_s(px - pr), _s(py - pr), _s(px + pr), _s(py + pr)], fill=INK)
    d.ellipse([_s(px - 12), _s(py - 14), _s(px - 2), _s(py - 4)], fill=(255, 255, 255, 255))
    if lid > 0.02:
        ly = cy - r + 2 * r * lid
        d.polygon([(_s(cx - r - 3), _s(cy - r - 3)), (_s(cx + r + 3), _s(cy - r - 3)), (_s(cx + r + 3), _s(ly)), (_s(cx - r - 3), _s(ly))], fill=FUR)
        d.line([(_s(cx - r), _s(ly)), (_s(cx + r), _s(ly))], fill=INK, width=_s(LW))


def face(size, pose):
    """pose: gaze (dx,dy), lid 0..1, closed, brow (raise px), mouth: 'smile'|'o'|'open'|'lick', o (0..1 size),
    tongue: (reach 0..1, side -1..1)"""
    W, H = size
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mask = Image.new('L', lay.size, 0); dm = ImageDraw.Draw(mask)
    closed = pose.get('closed', False)
    for cx, cy in EYES:
        _eye(d, cx, cy, pose.get('gaze', (-14, 8)), pose.get('lid', 0.0), closed)
        dm.ellipse([_s(cx - ER), _s(cy - ER), _s(cx + ER), _s(cy + ER)], fill=255)
    if not closed:
        c = Image.new('RGBA', lay.size, (0, 0, 0, 0)); c.paste(lay, (0, 0), mask); lay = c; d = ImageDraw.Draw(lay)
        for cx, cy in EYES:
            d.ellipse([_s(cx - ER - LW / 2), _s(cy - ER - LW / 2), _s(cx + ER + LW / 2), _s(cy + ER + LW / 2)], outline=INK, width=_s(LW))
    # brows: short arcs that ride up for surprise
    b = pose.get('brow', 0)
    for i, (cx, cy) in enumerate(EYES):
        y = cy - 90 - b
        tilt = pose.get('brow_tilt', 0) * (1 if i == 0 else -1)
        _stroke(d, _bez((cx - 40, y + 8 + tilt), (cx, y - 8), (cx + 40, y + 8 - tilt)), LW + 3)
    # muzzle 'w': always there, it is the upper lip
    jx, jy = JOIN
    _stroke(d, _bez(CHEEK_L, (952, 712), (jx, jy)), LW)
    _stroke(d, _bez((jx, jy), (1072, 714), CHEEK_R), LW)
    m = pose.get('mouth', 'smile')
    dark = (96, 34, 38, 255)
    if m == 'o':
        k = pose.get('o', 1.0)
        w, h = 24 + 10 * k, 26 + 30 * k
        box = [_s(jx - w), _s(jy + 6), _s(jx + w), _s(jy + 6 + h)]
        d.ellipse(box, fill=dark)
        d.chord([_s(jx - w * 0.75), _s(jy + 6 + h * 0.45), _s(jx + w * 0.75), _s(jy + 6 + h * 0.98)], 180, 360, fill=PALETTE['pink'] + (255,))
        d.ellipse(box, outline=INK, width=_s(LW))
    elif m in ('open', 'lick'):
        # happy open mouth hanging under the 'w'
        pts = _bez((934, 704), (jx, 790), (1092, 706), 30)
        poly = [(_s(x), _s(y)) for x, y in _bez((934, 704), (jx, 700), (1092, 706), 12)] + [(_s(x), _s(y)) for x, y in pts[::-1]]
        d.polygon(poly, fill=dark)
        tl = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ImageDraw.Draw(tl).ellipse([_s(962), _s(728), _s(1064), _s(800)], fill=PALETTE['pink'] + (255,))
        mk = Image.new('L', lay.size, 0); ImageDraw.Draw(mk).polygon(poly, fill=255)
        lay.paste(tl, (0, 0), Image.fromarray(np.minimum(np.array(mk), np.array(tl)[..., 3])))
        d = ImageDraw.Draw(lay)
        _stroke(d, pts, LW)
        _stroke(d, _bez(CHEEK_L, (952, 712), (jx, jy)), LW)
        _stroke(d, _bez((jx, jy), (1072, 714), CHEEK_R), LW)
    # tongue sweeping across the upper lip (a lip lick, not drool)
    tg = pose.get('tongue')
    if tg:
        reach, side = tg
        sx, sy = jx + 4, 742
        ex = jx + side * 92 * reach
        ey = 712 - 22 * reach
        pts = _bez((sx, sy), ((sx + ex) / 2 + side * 10, 700 - 10 * reach), (ex, ey), 16)
        w = 40
        d.line([(_s(x), _s(y)) for x, y in pts], fill=INK, width=_s(w + 2 * LW), joint='curve')
        d.ellipse([_s(ex - w / 2 - LW), _s(ey - w / 2 - LW), _s(ex + w / 2 + LW), _s(ey + w / 2 + LW)], fill=INK)
        d.line([(_s(x), _s(y)) for x, y in pts], fill=PALETTE['pink'] + (255,), width=_s(w), joint='curve')
        d.ellipse([_s(ex - w / 2), _s(ey - w / 2), _s(ex + w / 2), _s(ey + w / 2)], fill=PALETTE['pink'] + (255,))
        cx_ = [(x, y) for x, y in pts[2:-3]]
        if len(cx_) > 1:
            d.line([(_s(x), _s(y)) for x, y in cx_], fill=PALETTE['pink_sh'] + (255,), width=_s(5))
    return lay.resize((W, H), Image.LANCZOS)


def seated(base, pose):
    pg = base.copy()
    pg.alpha_composite(face(base.size, pose))
    return pg


if __name__ == '__main__':
    base = build()
    poses = [dict(), dict(gaze=(-10, 14), lid=0.1, mouth='smile'),
             dict(gaze=(-4, -2), brow=14, mouth='o', o=0.6),
             dict(gaze=(-14, 10), mouth='open', tongue=(0.6, 1)),
             dict(closed=True, mouth='open', tongue=(1.0, 1))]
    s = Image.new('RGB', (5 * 420, 420), 'white')
    for i, p in enumerate(poses):
        pg = seated(base, p)
        w = Image.new('RGBA', pg.size, (255, 255, 255, 255)); w.alpha_composite(pg)
        s.paste(w.convert('RGB').crop((780, 400, 1260, 880)).resize((420, 420), Image.LANCZOS), (i * 420, 0))
    s.save('/tmp/seated.png')
