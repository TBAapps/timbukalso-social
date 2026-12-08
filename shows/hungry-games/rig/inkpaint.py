"""Ink and paint: turn a rendered drawing into a flat-color cartoon cel (uniform lines, flat fills, one shadow tone).
Deterministic, so drawings that share a page stay identical after the pass."""
import numpy as np, cv2
from PIL import Image

# show palette for Plotter (base, shadow) picked from his game art; extra flat colors for props
PALETTE = {
    'line': (44, 28, 20),
    'fur': (184, 128, 82), 'fur_sh': (150, 100, 62),
    'cream': (247, 226, 196), 'cream_sh': (226, 196, 160),
    'nose': (60, 40, 34), 'white': (255, 255, 255), 'pink': (236, 128, 140), 'pink_sh': (206, 96, 110),
    'dust': (246, 140, 30), 'dust_sh': (214, 104, 20), 'ear_in': (160, 104, 70), 'blush': (244, 160, 160),
}


PLOTTER_FILLS = ['fur', 'fur_sh', 'cream', 'cream_sh', 'nose', 'white', 'dust', 'dust_sh']


def flatten(rgb, alpha=None, palette=PALETTE, fills=PLOTTER_FILLS, line_thresh=78):
    """rgb uint8 HxWx3 -> flat cel RGB. Lines: dark pixels kept as an even-weight ink line. Fills: the colors under
    the lines are inpainted first (so line edges never pick up fringe colors), texture is smoothed away, then every
    pixel takes the nearest of the character's own flat colors."""
    img = rgb.astype(np.float32)
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    line = (lum < line_thresh).astype(np.uint8)
    line = cv2.morphologyEx(line, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    hole = cv2.dilate(line, np.ones((5, 5), np.uint8))
    under = cv2.inpaint(rgb, hole, 5, cv2.INPAINT_TELEA)
    smooth = cv2.bilateralFilter(under, 9, 60, 9)
    smooth = cv2.medianBlur(smooth, 7)
    cols = np.array([palette[k] for k in fills], np.float32)
    lab_img = cv2.cvtColor(smooth, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab_pal = cv2.cvtColor(cols.astype(np.uint8)[None], cv2.COLOR_RGB2LAB)[0].astype(np.float32)
    d = ((lab_img[:, :, None, :] - lab_pal[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1).astype(np.uint8)
    idx = cv2.medianBlur(cv2.medianBlur(idx, 9), 9)
    out = cols[idx]
    ln = cv2.GaussianBlur(line.astype(np.float32), (0, 0), 0.9)
    a = np.clip((ln - 0.2) / 0.45, 0, 1)[..., None]
    out = (out * (1 - a) + np.array(palette['line'], np.float32) * a).astype(np.uint8)
    if alpha is not None:
        out = np.where(alpha[..., None] > 0, out, 255).astype(np.uint8)
    return out


if __name__ == '__main__':
    import sys
    src, dst = sys.argv[1], sys.argv[2]
    rgb = np.array(Image.open(src).convert('RGB'))
    white = rgb.min(2) > 238
    Image.fromarray(np.where(white[..., None], 255, flatten(rgb)).astype(np.uint8)).save(dst)
