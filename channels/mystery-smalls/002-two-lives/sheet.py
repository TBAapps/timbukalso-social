"""sheet.py name ...  -> /tmp/s_<k>.jpg : 6 drawings per sheet, 960x540 each, for checking by eye."""
import sys
from PIL import Image
N = sys.argv[1:]
for k in range(0, len(N), 6):
    g = N[k:k + 6]; S = Image.new('RGB', (1920, 540 * ((len(g) + 1) // 2)), (40, 40, 40))
    for i, n in enumerate(g):
        S.paste(Image.open(f'art/{n}.png').convert('RGB').resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    S.save(f'/tmp/s_{k // 6}.jpg', quality=85); print(f'/tmp/s_{k // 6}.jpg', g)
