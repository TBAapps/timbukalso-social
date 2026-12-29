"""The video's dark look, used by the contact sheets and the render. Every picture is leveled to a mean of about 46/255, then
its brightest parts are pulled down so the top 1% is no brighter than 105/255 (a lit field can't glow). DIM lowers the mean for
pictures Nick asked to be darker (Dec 28: game 2 pictures 5 and 6)."""
import numpy as np
from PIL import Image
ART = '/home/claude/sports-sleep/005v1-art'
DIM = {'t02d': 28, 't02m': 32}
def frame(im):
    """Some drawings come with a flat paper border. If all four edges are flat, crop it off (by the second-widest edge, plus a
    little), keeping 16:9, and scale back to the original size. A flat dark sky on one side alone is not a border."""
    g = np.asarray(im.convert('L')).astype(np.float32); h, w = g.shape
    def flat(lines):
        n = 0
        for x in lines:
            if x.std() < 7 and abs(x.mean() - lines[0].mean()) < 10: n += 1
            else: break
        return n
    e = [flat(g) / h, flat(g[::-1]) / h, flat(g.T) / w, flat(g.T[::-1]) / w]
    if min(e) * h < 10: return im
    f = sorted(e)[-2] + 0.012
    return im.crop((round(w * f), round(h * f), round(w * (1 - f)), round(h * (1 - f)))).resize((w, h), Image.LANCZOS)
def level(k, target=None, p99=105, knee=60):
    a = np.asarray(frame(Image.open(f'{ART}/{k}.png').convert('RGB'))).astype(np.float32) / 255; m = a.mean()
    t = target or DIM.get(k, 46)
    b = a ** (np.log(t / 255) / np.log(m) if m > t / 255 else 1)
    L = b.mean(axis=2, keepdims=True) * 255; P = np.percentile(L, 99)
    if P > p99:
        s = (p99 - knee) / (P - knee); b = b * (np.where(L > knee, knee + (L - knee) * s, L) / np.maximum(L, 1e-3))
    return Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
