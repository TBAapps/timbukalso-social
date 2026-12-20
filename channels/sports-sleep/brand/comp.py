"""Helpers: crop off the cream paper border, add lettering in the channel's warm serif style."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
F='/home/claude/timbukalso-social/channels/fonts/'
def art_box(im,thr=0.55):
    a=np.asarray(im.convert('RGB')).astype(int); paper=np.array([240,232,214])
    d=np.abs(a-paper).sum(2)>60          # pixels that are not plain paper
    rows=np.where(d.mean(1)>thr)[0]; cols=np.where(d.mean(0)>thr)[0]
    return cols[0],rows[0],cols[-1]+1,rows[-1]+1
def fill(im,W,H,inset=6,focus=(0.5,0.5)):
    x0,y0,x1,y1=art_box(im); im=im.crop((x0+inset,y0+inset,x1-inset,y1-inset))
    w,h=im.size; s=max(W/w,H/h); im=im.resize((round(w*s),round(h*s)),Image.LANCZOS)
    w,h=im.size; l=int((w-W)*focus[0]); t=int((h-H)*focus[1]); return im.crop((l,t,l+W,t+H))
def text(img,xy,s,font,size,fill=(246,236,214),anchor='la',shadow=6,stroke=0,spacing=0,wght=None):
    f=ImageFont.truetype(F+font,size)
    if wght: f.set_variation_by_axes([wght])
    sh=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.text(xy,s,font=f,fill=(0,0,0,200),anchor=anchor,stroke_width=stroke+4,stroke_fill=(0,0,0,200))
    sh=sh.filter(ImageFilter.GaussianBlur(shadow)); img.alpha_composite(sh)
    d=ImageDraw.Draw(img); d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(30,20,12))
    return d.textbbox(xy,s,font=f,anchor=anchor)
def bold(font,wght=None):
    return font
