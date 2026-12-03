from PIL import Image, ImageDraw
import sys
import os
PRITTERS_DIR = os.environ.get('PRITTERS_DIR', '/home/claude/pritters-v2')
HERE = os.path.dirname(os.path.abspath(__file__))
BASE=PRITTERS_DIR+'/assets/pritters/Base/'
def load_clean(name):
    """Pritter art with the flat ground shadow removed (it would turn the silhouette's feet into a blob)."""
    # 'Peartle' = base form; a path like 'underworld/UW_Peartle' or 'Events/Launch/sareva' = any other art
    path = (PRITTERS_DIR+'/assets/pritters/'+name+'.png') if '/' in name else (BASE+name+'.png')
    im=Image.open(path).convert('RGBA')
    w,h=im.size; px=im.load(); bb=im.getbbox()
    bottom=bb[3]-1
    top=int(bb[1]+(bb[3]-bb[1])*0.75)
    samples=[px[x,bottom-2] for x in range(bb[0],bb[2]) if px[x,bottom-2][3]>200]
    sr=sg=sb=None
    if samples:
        sr=sum(p[0] for p in samples)//len(samples); sg=sum(p[1] for p in samples)//len(samples); sb=sum(p[2] for p in samples)//len(samples)
        if max(sr,sg,sb)-min(sr,sg,sb)>60 or max(sr,sg,sb)<120: sr=None
    def shadowy(p):
        if p[3]==0: return False
        mx,mn=max(p[:3]),min(p[:3])
        if mx-mn<38 and 95<mx<240: return True
        return sr is not None and abs(p[0]-sr)+abs(p[1]-sg)+abs(p[2]-sb)<70
    orig=im.copy()
    removed=[]
    seen=set(); stack=[(x,y) for x in range(bb[0],bb[2]) for y in range(bottom-3,bottom+1)]
    while stack:
        x,y=stack.pop()
        if (x,y) in seen or y<top or x<0 or y>=h or x>=w: continue
        seen.add((x,y)); p=px[x,y]
        if not shadowy(p): continue
        px[x,y]=(0,0,0,0); removed.append((x,y))
        stack+= [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
    if not removed:
        return orig
    rx0=min(x for x,_ in removed); rx1=max(x for x,_ in removed); ry0=min(y for _,y in removed); ry1=max(y for _,y in removed)
    opaque=sum(1 for v in orig.getchannel('A').tobytes() if v>0)
    # a ground shadow is a flat, wide strip at the very bottom; anything else is part of the Pritter (e.g. Mistwisp's pale body)
    if (ry1-ry0) > 0.16*(bb[3]-bb[1]) or (rx1-rx0) < 1.8*(ry1-ry0+1) or len(removed) > 0.25*opaque:
        return orig
    # clear the shadow's soft edge, only around the removed strip
    for y in range(max(0,ry0-4),min(h,ry1+5)):
        for x in range(max(0,rx0-6),min(w,rx1+7)):
            p=px[x,y]
            if 0<p[3]<200 and max(p[:3])-min(p[:3])<38: px[x,y]=(0,0,0,0)
    return im
if __name__=='__main__':
    names=sys.argv[1:]
    sheet=Image.new('RGB',(300*len(names),600),'white')
    for i,n in enumerate(names):
        im=load_clean(n); a=im.getchannel('A')
        s=Image.new('RGBA',im.size,(20,30,40,255)); s.putalpha(a)
        t=im.copy(); t.thumbnail((290,290)); s.thumbnail((290,290))
        sheet.paste(t,(i*300,0),t); sheet.paste(s,(i*300,300),s)
    sheet.save('silhouettes.png')
