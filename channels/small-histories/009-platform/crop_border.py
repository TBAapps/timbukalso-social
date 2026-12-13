"""crop_border.py names...: crop the cream frame off drawings whose margin is wider than video.py's 4% trim. Original kept in art/raw/."""
import sys, os, shutil
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for n in sys.argv[1:]:
    src = f'art/raw/{n}.png' if os.path.exists(f'art/raw/{n}.png') else f'art/{n}.png'
    if src == f'art/{n}.png': shutil.copy(src, f'art/raw/{n}.png')
    im = Image.open(src).convert('RGB'); W, H = im.size
    g = np.asarray(im.convert('L')).astype(float)
    cols = np.where(g.mean(0) < 215)[0]; rows = np.where(g.mean(1) < 215)[0]
    x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
    pad = int(0.02 * W); x0 += pad; x1 -= pad; y0 += pad; y1 -= pad   # step inside the rough sketched edge
    w, h = x1 - x0, y1 - y0
    if w / h > 16 / 9: nw, nh = int(h * 16 / 9), h
    else: nw, nh = w, int(w * 9 / 16)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    box = (cx - nw // 2, cy - nh // 2, cx - nw // 2 + nw, cy - nh // 2 + nh)
    im.crop(box).resize((W, H), Image.LANCZOS).save(f'art/{n}.png')
    print(n, box)
