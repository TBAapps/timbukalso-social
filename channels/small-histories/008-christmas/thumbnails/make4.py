"""Thumbnails for 008, new design (Nick, Dec 10: throw the old layout away, 10x harder hitting, clean, and it must add something the title does not say).
Solid colour background, the pencil figure cut out like a paper sticker with a white edge, very few very large words. python3 make4.py"""
import urllib.request, numpy as np, os, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H=os.path.dirname(os.path.abspath(__file__))+'/'
B='https://v3b.fal.media/files/b/'
ART={'pockets':B+'0ab5f257/8hsQllgaBJjKrFu2rGJ1v_rHw0AKgV.png','holding':B+'0ab5f25b/RbO-ziECvzy4R74fIXoVP_d4LeUnmG.png'}
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', s)
MINF=0.02
RED=(205,24,36); GREEN=(14,110,62); YEL=(255,214,10); WHITE=(255,255,255)
def bg(col):
    y,x=np.mgrid[0:720,0:1280]; d=np.hypot((x-820)/900,(y-330)/600)
    return Image.fromarray((np.array(col)[None,None,:]*np.clip(1.25-0.75*d,0.35,1.25)[...,None]).clip(0,255).astype(np.uint8))
def sticker(name,h):
    p=H+f'art4-{name}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(ART[name]).read())
    a=np.array(Image.open(p).convert('RGB')); g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    m=np.zeros((g.shape[0]+2,g.shape[1]+2),np.uint8); f=(g>236).astype(np.uint8)*255          # white paper reachable from the border = background
    for s in [(0,0),(g.shape[1]-1,0),(0,g.shape[0]-1),(g.shape[1]-1,g.shape[0]-1),(g.shape[1]//2,0)]:
        if f[s[1],s[0]]==255: cv2.floodFill(f,m,s,128)
    fig=(f!=128).astype(np.uint8)*255; fig=cv2.morphologyEx(fig,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,stt,_=cv2.connectedComponentsWithStats(fig); fig=np.where(stt[lab,cv2.CC_STAT_AREA]>=MINF*stt[1:,cv2.CC_STAT_AREA].max(),fig,0).astype(np.uint8)   # drop stray specks
    ys,xs=np.where(fig>0); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; fig=fig[ys.min():ys.max()+1,xs.min():xs.max()+1]
    sc=h/a.shape[0]; a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); fig=cv2.resize(fig,(a.shape[1],a.shape[0]))
    pad=26; a=np.pad(a,((pad,pad),(pad,pad),(0,0)),constant_values=255); fig=np.pad(fig,pad)
    edge=cv2.dilate(fig,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(29,29)))                  # white sticker edge
    out=np.dstack([np.where(fig[...,None]>0,a,255),edge]).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
def put(im,st,x,y):
    sh=Image.new('RGBA',st.size,(0,0,0,0)); sh.putalpha(st.getchannel('A').point(lambda v:int(v*0.55))); sh=sh.filter(ImageFilter.GaussianBlur(14))
    im.paste((0,0,0),(x+14,y+18),sh.getchannel('A')); im.paste(st,(x,y),st)
def words(im,lines,x=46,maxw=600,gap=1.06,y=None):
    d=ImageDraw.Draw(im); sizes=[]
    for t,c,s in lines:
        while d.textlength(t,font=F(s))>maxw: s-=4
        sizes.append(s)
    tot=sum(int(s*gap) for s in sizes); y=(720-tot)//2-14 if y is None else y
    for (t,c,_),s in zip(lines,sizes):
        d.text((x,y),t,font=F(s),fill=c,stroke_width=11,stroke_fill=(0,0,0)); y+=int(s*gap)
im=bg(RED); put(im,sticker('pockets',700),640,-6); words(im,[('6,000,000',YEL,210),('COPIES',WHITE,170),('PAID: $0',YEL,170)]); im.save(H+'thumb-J-paid-zero.png')
im=bg(GREEN); st=sticker('holding',720); put(im,st,1280-st.size[0]+10,-10); words(im,[('HIS BOSS',WHITE,190),('SAID',WHITE,190),('NO',YEL,230)],maxw=470); im.save(H+'thumb-K-boss-said-no.png')
im=bg(RED); st=sticker('holding',720); put(im,st,1280-st.size[0]+10,-10); words(im,[('SHE DIED',YEL,200),('BEFORE HE',WHITE,150),('FINISHED',WHITE,150)],maxw=470); im.save(H+'thumb-L-she-died-before.png')
