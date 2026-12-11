# Dec 11: channel banners in the sketchbook cartoon style, one to match each logo option.
# YouTube shows only the middle 1546x423 on phones and the middle 2560x423 on desktop (whole 2560x1440 on TV),
# so each raw drawing is shrunk and shifted until the name and main character sit inside the phone area.
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
# name: (scale relative to full width, x and y of the point in the 1400-wide preview that goes to the banner centre)
# 1-charles uses the second drawing (v2), which keeps Charles and the name in the middle with small characters either side
B={'1-charles':(0.93,700,385),'2-magnifier':(0.72,714,387),'3-book-parade':(0.78,700,395),'4-lettering':(0.72,712,400)}
RAW={'1-charles':'raw-1-charles-v2.png'}
for i,(n,(s,px,py)) in enumerate(B.items()):
    raw=Image.open('banner-sketch/'+RAW.get(n,f'raw-{n}.png')).convert('RGB'); a=np.asarray(raw)
    paper=tuple(int(v) for v in np.median(a[:200].reshape(-1,3),axis=0))
    k=s*2560/2752; im=raw.resize((round(2752*k),round(1536*k)),Image.LANCZOS)
    ox=round(1280-px*2752/1400*k); oy=round(720-py*2752/1400*k)
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rectangle((40,40,im.size[0]-40,im.size[1]-40),fill=255); m=m.filter(ImageFilter.GaussianBlur(20))
    out=Image.new('RGB',(2560,1440),paper); out.paste(im,(ox,oy),m)
    out.save(f'banner-history-smalls-{n}-2560x1440.png')
    p=out.copy(); d=ImageDraw.Draw(p); d.rectangle((507,509,2053,931),outline=(255,0,0),width=5); d.rectangle((0,509,2559,931),outline=(0,120,255),width=3)
    p.resize((1400,788)).save(f'/tmp/bf{i}.jpg',quality=85)
    out.crop((507,509,2053,931)).save(f'/tmp/bm{i}.jpg',quality=88)
