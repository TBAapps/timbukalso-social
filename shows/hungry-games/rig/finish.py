"""Finishing system: what makes every element look like it belongs to one show (the cohesion pass).

STYLE BIBLE (numbers used everywhere)
- Ink: one color INK, inner lines LINE_PX and the outer contour OUTER_PX at OUTPUT size, whatever the character's scale.
  Characters are re-inked after scaling (reink): lines are thinned to a skeleton at source size and redrawn at the
  fixed width on screen. Big dark fills (pupils, nose) stay fills.
- Color: each character has ONE locked palette used in every shot (Plotter: inkpaint.PALETTE).
- Light: one sun, upper left (SUN). Every character on the ground gets a contact shadow and a flat cast shadow
  falling down-right, in SHADOW color.
- Backgrounds: flattened (no painterly texture), contrast and saturation pulled down a little, haze toward the
  distance, so characters always sit on top.
- Grade: one finishing grade on every frame (warm lift, gentle vignette).
- Timing: 24 fps, poses change on 2s; code-driven motion is sampled on 2s too (on2).
"""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from skimage.morphology import skeletonize

INK = (44, 28, 20)
LINE_PX = 5.0
OUTER_PX = 7.0
SUN = (-0.55, -1.0)                      # light comes from upper left
SHADOW = (46, 62, 26)


def on2(f):
    """Sample code motion on 2s, like the drawings."""
    return f - (f % 2)


# ------------------------------------------------------------------ re-ink
def stroke_width(dark_line):
    """Typical stroke width (px) of a line mask: 2 x median distance-to-edge on the skeleton."""
    sk = skeletonize(dark_line)
    if sk.sum() < 50:
        return 4.0
    dist = ndimage.distance_transform_edt(dark_line)
    return float(2 * np.median(dist[sk]))


def reink(cel, scale, line_px=LINE_PX, dark_thresh=80, src_width=None):
    """cel: RGBA at source size (flat-painted). Returns RGBA at `scale` whose ink lines are `line_px` wide on screen.
    The original brush strokes (and their taper) are kept; they are only thickened or thinned to the target width,
    so every character in a shot shares one line weight. Big dark fills (pupils, nose) are left alone."""
    a = np.array(cel.convert('RGBA'))
    rgb, al = a[..., :3], a[..., 3]
    lum = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = (lum < dark_thresh) & (al > 128)
    w_src = src_width or stroke_width(dark)
    dist = ndimage.distance_transform_edt(dark)
    core = dist > w_src * 1.6
    dark_fill = ndimage.binary_dilation(core, iterations=int(w_src * 1.6) + 1) & dark
    line = dark & ~dark_fill
    idx = ndimage.distance_transform_edt(line, return_distances=False, return_indices=True)
    fill = rgb[idx[0], idx[1]]
    W, H = max(1, round(a.shape[1] * scale)), max(1, round(a.shape[0] * scale))
    SSx = 2                                                  # work at 2x output for clean edges
    W2, H2 = W * SSx, H * SSx
    ln = cv2.resize(line.astype(np.float32), (W2, H2), interpolation=cv2.INTER_AREA)
    ln = (ln > 0.45).astype(np.uint8)
    delta = (line_px - w_src * scale) * SSx / 2              # grow (+) or shrink (-) each side, in 2x px
    k = int(round(abs(delta)))
    if k >= 1:
        se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
        ln = cv2.dilate(ln, se) if delta > 0 else cv2.erode(ln, se)
    ln = cv2.resize(ln.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    fill_s = cv2.resize(fill, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    dfill = cv2.resize(dark_fill.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    al_s = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    ink = np.clip(np.maximum(ln, 0), 0, 1)
    out = fill_s * (1 - ink[..., None]) + np.array(INK, np.float32) * ink[..., None]
    # outer silhouette: make sure the contour carries a line of the same weight
    sil = (al_s > 0.5).astype(np.uint8)
    r = max(1, int(round(line_px / 2)))
    er = cv2.erode(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    edge = cv2.GaussianBlur(((sil - er) > 0).astype(np.float32), (0, 0), 0.5)
    out = out * (1 - edge[..., None]) + np.array(INK, np.float32) * edge[..., None]
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), np.clip(al_s * 255, 0, 255)]).astype(np.uint8), 'RGBA')


class ReinkCache:
    """Re-inking is the slow step; cache by (key, scale rounded)."""
    def __init__(self):
        self.d = {}

    def get(self, key, cel, scale, **kw):
        k = (key, round(scale, 3))
        if k not in self.d:
            self.d[k] = reink(cel, scale, **kw)
        return self.d[k]


# ------------------------------------------------------------------ shadows
def ground_shadows(size, feet, width, height_px, cast=True, strength=1.0):
    """Contact shadow (dark, tight) + cast shadow (flat, toward down-right, away from the sun) for a character whose
    feet centre is at `feet`, `width` px wide and `height_px` tall on screen."""
    W, H = size
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fx, fy = feet
    if cast:
        L = height_px * 0.55
        dx, dy = -SUN[0] * L * 0.9, -SUN[1] * L * 0.18
        poly = [(fx - width * 0.45, fy), (fx + width * 0.45, fy),
                (fx + width * 0.40 + dx, fy + dy), (fx - width * 0.30 + dx, fy + dy)]
        d.polygon(poly, fill=SHADOW + (int(80 * strength),))
        d.ellipse((fx - width * 0.35 + dx - width * 0.1, fy + dy - width * 0.08, fx + width * 0.45 + dx, fy + dy + width * 0.08),
                  fill=SHADOW + (int(80 * strength),))
    d.ellipse((fx - width * 0.5, fy - width * 0.10, fx + width * 0.5, fy + width * 0.12), fill=(30, 36, 18, int(120 * strength)))
    return lay.filter(ImageFilter.GaussianBlur(max(1.5, width * 0.02)))


def sun_tint(cel, strength=0.10):
    """Warm the sun side (upper left) of a character a touch so it reads as lit by the same sun as the background."""
    a = np.array(cel).astype(np.float32)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - (xx / W * 0.6 + yy / H * 0.7), 0, 1)[..., None]
    warm = np.array([255, 236, 190], np.float32)
    a[..., :3] = a[..., :3] * (1 - strength * g) + warm * (strength * g)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ backgrounds + grade
def bg_treat(img, haze_to=0.42, haze_col=(206, 226, 214), contrast=0.9, sat=0.88):
    a = np.array(img.convert('RGB')).astype(np.float32)
    mean = a.mean((0, 1), keepdims=True)
    a = (a - mean) * contrast + mean
    g = a.mean(2, keepdims=True); a = g + (a - g) * sat
    H = a.shape[0]
    t = np.clip(1 - np.arange(H) / (H * haze_to), 0, 1)[:, None, None] * 0.32
    a = a * (1 - t) + np.array(haze_col, np.float32) * t
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


_VIG = {}


def grade(img, warm=(1.03, 1.0, 0.95), vignette=0.16):
    a = np.array(img.convert('RGB')).astype(np.float32)
    a *= np.array(warm, np.float32)
    H, W = a.shape[:2]
    if (W, H) not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG[(W, H)] = (1 - vignette * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    a *= _VIG[(W, H)]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
