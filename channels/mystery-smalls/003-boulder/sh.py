"""sh.py name ... -> /tmp/s_<k>.jpg: 6 drawings per sheet at 960x540 (from new/ if there, else art/), to check by eye."""
import sys, os
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); N = sys.argv[1:]
for k in range(0, len(N), 6):
    g = N[k:k + 6]; S = Image.new('RGB', (1920, 540 * ((len(g) + 1) // 2)), (40, 40, 40))
    for i, n in enumerate(g):
        p = f'new/{n}.png' if os.path.exists(f'new/{n}.png') else f'art/{n}.png'
        S.paste(Image.open(p).convert('RGB').resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    S.save(f'/tmp/s_{k // 6}.jpg', quality=85); print(f'/tmp/s_{k // 6}.jpg', g)
