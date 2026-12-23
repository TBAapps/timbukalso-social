"""sheets_video.py: contact sheets of the video, one frame per shot (taken 70% of the way through, so notes are written), 40 to a sheet.
python3 sheets_video.py [first_sheet last_sheet]  ->  /tmp/v_<k>.jpg"""
import sys, math, cv2
from PIL import Image, ImageDraw
import video as V
R = V.Renderer(); S = V.S; tw, th, cols, per = 512, 288, 5, 40
a = int(sys.argv[1]) if len(sys.argv) > 1 else 0; b = int(sys.argv[2]) if len(sys.argv) > 2 else math.ceil(len(S) / per)
for k in range(a, b):
    grp = S[k * per:(k + 1) * per]
    if not grp: break
    im = Image.new('RGB', (tw * cols, (th + 16) * math.ceil(len(grp) / cols)), 'white'); d = ImageDraw.Draw(im)
    for j, s in enumerate(grp):
        t = s.t + (s.end - s.t) * 0.7
        fr = Image.fromarray(cv2.cvtColor(R.frame(t), cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS)
        x, y = (j % cols) * tw, (j // cols) * (th + 16); im.paste(fr, (x, y))
        d.text((x + 3, y + th + 2), f"{k * per + j} {int(s.t // 60)}:{int(s.t % 60):02d} {s.img} {s.end - s.t:.0f}s", fill='black')
    im.save(f'/tmp/v_{k}.jpg', quality=85); print(f'/tmp/v_{k}.jpg', len(grp))
