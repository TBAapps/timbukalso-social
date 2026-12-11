"""Thumbnails for 008 (Christmas): pencil art on paper at the right, dark panel at the left, Anton text in white and rust. python3 thumbnails/make.py"""
import io, urllib.request, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+'/'
ART={'door':'https://v3b.fal.media/files/b/0ab5ef44/ut-5pAtv_JtP_9sndwDYu_KOty5Wue.png','soldiers':'https://v3b.fal.media/files/b/0ab5ef47/XTPekXr6yeFCrXs47PfsO_yOr0cfPL.png','objects':'https://v3b.fal.media/files/b/0ab5ef4a/AIgY4WSctLEzXfEzjjQUX_Q6fdR98U.png'}
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', s)
RUST=(214,92,48); WHITE=(245,240,228); BG=np.array([22,20,18],np.float32); INK=np.array([238,232,218],np.float32)
def art(name):
    p=H+f'art-{name}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(ART[name]).read())
    g=np.array(Image.open(p).convert('L').resize((1280,714),Image.LANCZOS)).astype(np.float32)
    g=np.pad(g,((3,3),(0,0)),constant_values=255)
    bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((61,61),np.uint8)),(0,0),30); g=np.clip(g/np.maximum(bg,1)*255,0,255)
    paper=np.array([236,228,208],np.float32); ink=np.array([40,36,34],np.float32)
    a=np.clip((255-g)/255*1.5,0,1)[...,None]**0.9
    pic=paper*(1-a)+ink*a                                    # the drawing on its paper, as in the videos
    m=np.clip((np.arange(1280)-470)/170,0,1)[None,:,None]    # paper fades into a dark panel on the left for the words
    return BG*(1-m)+pic*m
def make(out, name, lines, x=60, y=None, size=150):
    im=Image.fromarray(art(name).astype(np.uint8)); d=ImageDraw.Draw(im)
    while max(d.textlength(t,font=F(size)) for t,_ in lines) > 500: size-=4
    hh=int(size*1.12); y=(720-hh*len(lines))//2-10 if y is None else y
    for i,(t,c) in enumerate(lines):
        d.text((x+4,y+i*hh+4),t,font=F(size),fill=(0,0,0)); d.text((x,y+i*hh),t,font=F(size),fill=c)
    im.save(H+out); print(out,size)
make('thumb-A-christmas-was-illegal.png','door',[('CHRISTMAS',WHITE),('WAS',WHITE),('ILLEGAL',RUST)])
make('thumb-B-they-banned-christmas.png','soldiers',[('THEY',WHITE),('BANNED',RUST),('CHRISTMAS',WHITE)])
make('thumb-C-not-the-story.png','objects',[('NOT THE',WHITE),('CHRISTMAS',WHITE),('YOU KNOW',RUST)])
