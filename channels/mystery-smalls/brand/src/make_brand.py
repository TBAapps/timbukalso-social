# Dec 12 2026: Twistories logos (800x800) and banners (2560x1440) from the raw drawings in raw/.
# YouTube shows the middle 1546x423 of a banner on phones, the middle 2560x423 on desktop and all of it on TV,
# so each drawing is shrunk and shifted until the name and the main character sit inside the phone area.
import cv2, numpy as np
W,H=2560,1440
# name: (scale relative to full width, x and y of the centre point as a fraction of the raw drawing, rows to keep or None)
B={'1-charles':(0.63,0.500,0.488,(0.25,0.73)),'2-magnifier':(0.72,0.443,0.505,(0.292,0.708)),'3-lettering':(0.66,0.517,0.5125,(0.26,0.76))}
# rows = the band of the raw drawing that is kept; everything outside it fades into flat paper so no paste edge shows
def paper_of(a): return np.median(a.reshape(-1,3),axis=0)
for n,(s,cx,cy,rows) in B.items():
    raw=cv2.imread(f'raw/banner-{n}.png'); h,w=raw.shape[:2]
    y0,y1=(0,h) if rows is None else (int(rows[0]*h)+6,int(rows[1]*h)-6)
    paper=paper_of(np.vstack([raw[y0+10:y0+50, 60:w-60].reshape(-1,3), raw[y1-50:y1-10, 60:w-60].reshape(-1,3)]))
    k=s*W/w; im=cv2.resize(raw,(round(w*k),round(h*k)),interpolation=cv2.INTER_AREA)
    ox=round(W/2-cx*w*k); oy=round(H/2-cy*h*k)
    m=np.zeros(im.shape[:2],np.float32); m[round(y0*k)+34:round(y1*k)-34, 70:im.shape[1]-70]=1; m=cv2.GaussianBlur(m,(0,0),22)[...,None]
    out=np.empty((H,W,3),np.float32); out[:]=paper
    X0,Y0=max(ox,0),max(oy,0); X1,Y1=min(ox+im.shape[1],W),min(oy+im.shape[0],H)
    src=im[Y0-oy:Y1-oy, X0-ox:X1-ox].astype(np.float32); mm=m[Y0-oy:Y1-oy, X0-ox:X1-ox]
    out[Y0:Y1,X0:X1]=src*mm+out[Y0:Y1,X0:X1]*(1-mm)
    out=out.clip(0,255).astype(np.uint8); cv2.imwrite(f'banner-twistories-{n}-2560x1440.png',out)
    p=out.copy(); cv2.rectangle(p,(507,509),(2053,931),(0,0,255),5); cv2.rectangle(p,(0,509),(2559,931),(255,120,0),3)
    cv2.imwrite(f'check_banner_{n}.jpg',cv2.resize(p,(1400,788)),[cv2.IMWRITE_JPEG_QUALITY,85])
    cv2.imwrite(f'check_phone_{n}.jpg',out[509:931,507:2053],[cv2.IMWRITE_JPEG_QUALITY,88])
# logos: find the pencil ring, crop the square just inside it so YouTube's round mask hides the ring
L={'1-charles':0.985,'2-magnifier':1.02,'3-lettering':0.985}   # set 2 keeps its ring, as on History Smalls
for n,f in L.items():
    raw=cv2.imread(f'raw/logo-{n}.png'); g=cv2.GaussianBlur(cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY),(0,0),3)
    c=cv2.HoughCircles(g,cv2.HOUGH_GRADIENT,dp=2,minDist=2000,param1=60,param2=40,minRadius=500,maxRadius=1000)
    x,y,r=c[0][0]; print(n,'ring',round(x),round(y),round(r)); r*=f
    x0,y0=round(x-r),round(y-r); d=round(2*r)
    pad=cv2.copyMakeBorder(raw,400,400,400,400,cv2.BORDER_REPLICATE)
    sq=pad[y0+400:y0+400+d, x0+400:x0+400+d]
    out=cv2.resize(sq,(800,800),interpolation=cv2.INTER_AREA); cv2.imwrite(f'logo-twistories-{n}-800.png',out)
