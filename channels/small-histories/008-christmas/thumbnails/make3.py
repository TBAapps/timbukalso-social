"""Thumbnails for 008, round 3: the Rudolph story (nothing may show a reindeer or the name).
Round 2 notes: (Nick: round 1 would not grab attention; use red and green, not rust).
Colour art kept as drawn (pencil + red/green), bigger words with a heavy outline. python3 make2.py"""
import urllib.request, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+'/'
B='https://v3b.fal.media/files/b/'
ART={'desk':B+'0ab5f1a3/W3wNQOkFbUqnTcDEUa2Na_T47GYsCQ.png','booklet':B+'0ab5f1a3/MwG1mKmmRGaxEoXHb2pv0_pixOIWSs.png','reading':B+'0ab5f1a3/ymKxRZU47eD0E2QHBYvwf_m3C6JTWN.png','jail':B+'0ab5ef73/qfFF0cgaiyZo-WXTCJ9yr_OL15qo86.png','arrest':B+'0ab5ef76/Tk_PdiocS-j0VAgg3FgWm_9hJdrFPp.png','tree':B+'0ab5ef78/Mm0mtJKqqe-gTEOGecULi_GnKt1yL5.png'}
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', s)
RED=(226,30,38); GREEN=(38,166,91); WHITE=(250,246,236); BG=np.array([14,22,17],np.float32)
def art(name):
    p=H+f'art2-{name}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(ART[name]).read())
    a=np.array(Image.open(p).convert('RGB').resize((1280,714),Image.LANCZOS)).astype(np.float32)
    a=np.pad(a,((3,3),(0,0),(0,0)),constant_values=255)*np.array([0.97,0.94,0.86],np.float32)   # warm paper
    a=np.clip((a-128)*1.15+128,0,255)
    m=np.clip((np.arange(1280)-400)/200,0,1)[None,:,None]
    return BG*(1-m)+a*m
def make(out,name,lines,maxw=560,size=190):
    im=Image.fromarray(art(name).astype(np.uint8)); d=ImageDraw.Draw(im)
    while max(d.textlength(t,font=F(size)) for t,_ in lines)>maxw: size-=4
    hh=int(size*1.1); y=(720-hh*len(lines))//2-12
    for i,(t,c) in enumerate(lines): d.text((44,y+i*hh),t,font=F(size),fill=c,stroke_width=9,stroke_fill=(0,0,0))
    im.save(H+out); print(out,size)
make('thumb-G-he-wrote-it-for-her.png','desk',[('HE WROTE',WHITE),('IT FOR',WHITE),('HER',RED)])
make('thumb-H-who-wrote-it.png','booklet',[('YOU KNOW',WHITE),('THIS',GREEN),('STORY',RED)])
make('thumb-I-saddest-story.png','reading',[('THE SADDEST',WHITE),('CHRISTMAS',GREEN),('STORY',RED)])
