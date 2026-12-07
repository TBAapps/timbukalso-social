"""Character rigs for the talking show videos (Nick, Dec 7 2026).

A rig is one base picture plus a few versions of it with only the mouth or eyes changed (Nano Banana edits). This
builds clean cut-out frames from them: only the changed face area is taken from each version and blended onto the
base, so the head never jitters between frames.

  python3 rig.py build characters/harry      # makes characters/harry/<frame>.png from characters/harry/src_*.png

Each rig folder has src_base.png and any of src_half.png, src_wide.png, src_blink.png, src_laugh.png, plus
rig.json with the mouth and eye boxes (x0, y0, x1, y1 in the 2048 px source).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

OUT_W = 1200  # cut-out frame width


def cutout_alpha(rgb):
    """Alpha for a character on a plain white background: white connected to the border becomes transparent."""
    white = (rgb.min(axis=2) > 238)
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    bg = ndimage.binary_opening(bg, iterations=2)
    a = (~bg).astype(np.float32)
    a = np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    return a


def region_mask(base, other, box, shape):
    """Soft mask of where `other` differs from `base` inside `box`, grown and feathered."""
    x0, y0, x1, y1 = box
    m = np.zeros(shape, bool)
    d = np.abs(other[y0:y1, x0:x1].astype(int) - base[y0:y1, x0:x1].astype(int)).sum(2) > 45
    d = ndimage.binary_opening(d, iterations=1)
    d = ndimage.binary_closing(d, iterations=6)
    d = ndimage.binary_dilation(d, iterations=14)
    m[y0:y1, x0:x1] = d
    soft = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))) / 255.0
    box_soft = np.zeros(shape, np.float32); box_soft[y0:y1, x0:x1] = 1
    box_soft = np.array(Image.fromarray((box_soft * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))) / 255.0
    return soft * box_soft


def build(folder):
    cfg = json.load(open(os.path.join(folder, 'rig.json')))
    base = np.array(Image.open(os.path.join(folder, 'src_base.png')).convert('RGB'))
    shape = base.shape[:2]
    alpha = cutout_alpha(base)
    regions = {'half': ['mouth'], 'wide': ['mouth'], 'blink': ['eyes'], 'laugh': ['mouth', 'eyes']}
    frames = {'closed': base.astype(np.float32)}
    for name, parts in regions.items():
        p = os.path.join(folder, f'src_{name}.png')
        if not os.path.exists(p):
            continue
        other = np.array(Image.open(p).convert('RGB'))
        m = np.zeros(shape, np.float32)
        for part in parts:
            m = np.maximum(m, region_mask(base, other, cfg[part], shape))
        frames[name] = base * (1 - m[..., None]) + other * m[..., None]
    for name, rgb in frames.items():
        im = Image.fromarray(np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
        k = OUT_W / im.width
        im = im.resize((OUT_W, round(im.height * k)), Image.LANCZOS)
        im.save(os.path.join(folder, f'{name}.png'))
        print('wrote', name)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(sys.argv[2])
