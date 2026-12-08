"""Ink-and-paint every character drawing used in the proof segment with ONE locked palette per character.
Rival palettes come from the character's game art (the model), so every pose of a rival is painted in the same colors.
Plotter uses inkpaint.PALETTE everywhere (close-up, back view, seated)."""
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
from inkpaint import flatten, auto_palette, PALETTE, PLOTTER_FILLS

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
CAM = HERE + '../rivals/cam/'
P2 = HERE + '../plotter2/'
GAME = '/home/claude/pritters-v2/assets/pritters/Base/'
OUT = HERE + 'cache/cels/'
os.makedirs(OUT, exist_ok=True)
LT = {'snaipple': 38}
K = {'snaipple': 9, 'croaket': 9, 'mossquack': 7, 'thuddie': 9, 'capybarga': 10}


def page_alpha(rgb):
    white = rgb.min(2) > 236
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    a = (~np.isin(lab, list(border))).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    lab, n = ndimage.label(a)
    if n > 1:                                                # keep the character, drop specks
        sz = ndimage.sum(a, lab, range(1, n + 1))
        a = np.isin(lab, [i + 1 for i in range(n) if sz[i] > 0.01 * sz.max()]).astype(np.uint8)
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8)


def cel(rgb, pal, fills, lt=78):
    a = page_alpha(rgb)
    f = flatten(rgb, palette=pal, fills=fills, line_thresh=lt)
    rgba = np.dstack([f, (a * 255).astype(np.uint8)])
    ys, xs = np.nonzero(a > 0.5)
    return Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def game_palette(name):
    g = Image.open(GAME + name.capitalize() + '.png').convert('RGBA')
    a = np.array(g)
    rgb = np.where(a[..., 3:] > 0, a[..., :3], 255).astype(np.uint8)
    return auto_palette(rgb, a[..., 3], K[name], line_thresh=LT.get(name, 78))


def rivals(names):
    for n in names:
        pal = game_palette(n)
        fills = [k for k in pal if k != 'line']
        for pose in ('idle', 'ready'):
            p = CAM + f'{n}-{pose}.png'
            if not os.path.exists(p):
                continue
            rgb = np.array(Image.open(p).convert('RGB'))
            cel(rgb, pal, fills, LT.get(n, 78)).save(OUT + f'{n}-{pose}.png')
            print(n, pose)


def plotter(names):
    for n in names:
        rgb = np.array(Image.open(P2 + n + '.png').convert('RGB'))
        cel(rgb, PALETTE, PLOTTER_FILLS).save(OUT + f'plotter-{n}.png')
        print(n)


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'rivals':
        rivals(sys.argv[2:] or list(K))
    else:
        plotter(sys.argv[2:])
