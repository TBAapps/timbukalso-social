"""Thumbnails for 008, curiosity concepts (Nick, Dec 10: the story ends well, so no sad packaging; it must be impossible not to click).
Uses the sticker design from make4.py. python3 make5.py [probe]"""
import sys, os
src=open(os.path.dirname(os.path.abspath(__file__))+'/make4.py').read(); exec(src[:src.index("im=bg(RED)")])
ART.update({'boss':B+'0ab5f28c/MP8s_1vTef_GCzSnhwHqt_1ZzLSGbd.png','grin':B+'0ab5f28f/wH2PxbNs6ckiNJjDPG9x3_YXaTnprM.png'})
def stamp(im,text,cx,cy,size,ang,col=(214,20,30)):
    f=F(size); w=int(ImageDraw.Draw(im).textlength(text,font=f))+60; h=int(size*1.25)
    t=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(t)
    d.rounded_rectangle((6,6,w-6,h-6),14,outline=col+(255,),width=12); d.text((30,int(size*0.02)),text,font=f,fill=col+(255,))
    t=t.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(t,(cx-t.size[0]//2,cy-t.size[1]//2),t)
if len(sys.argv)>1:
    for n in ('boss','grin'): s=sticker(n,720); c=Image.new('RGB',s.size,(90,90,90)); c.paste(s,(0,0),s); c.save(f'/tmp/probe_{n}.jpg'); print(n,s.size)
    sys.exit()
# M: the gift. Title carries "one sheet of paper"; the picture adds the stern boss and the mystery of what is on it.
im=bg(GREEN); st=sticker('boss',720); X,Y=575,-20; put(im,st,X,Y)
d=ImageDraw.Draw(im); d.text((X+365,Y+585),'?',font=F(230),fill=(214,20,30),anchor='mm',stroke_width=6,stroke_fill=(255,255,255))
words(im,[('HIS BOSS',WHITE,170),('GAVE HIM',WHITE,170),('THIS',YEL,260)],maxw=520); im.save(H+'thumb-M-boss-gave-him-this.png')
# N: everyone said no. The grin tells you he was right.
im=bg((16,60,110)); st=sticker('grin',760); X,Y=330,-10; put(im,st,X,Y); k=760/720
cx,cy=int(X+190*k),int(Y+255*k)
stamp(im,'NO',cx-20,cy-110,130,14); stamp(im,'NO',cx+25,cy+15,130,-9); stamp(im,'NO',cx-15,cy+140,130,7)
words(im,[('3 PEOPLE',WHITE,120),('SAID NO',WHITE,120)],maxw=330,y=20); words(im,[('WORTH',YEL,130),('MILLIONS',YEL,130)],maxw=330,y=430); im.save(H+'thumb-N-no-no-no.png')
