"""fire_loop.py src.png out.mp4 cx cy rx ry  -- seamless 12 s loop at 1080p where only the fire area moves.
cx,cy = fire centre in 1920x1080 coords, rx,ry = flame half-size."""
import cv2, numpy as np, sys, subprocess
src,out=sys.argv[1],sys.argv[2]; cx,cy,rx,ry=map(float,sys.argv[3:7])
W,H,FPS,L=1920,1080,24,12.0
img=cv2.resize(cv2.imread(src),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
flame=np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)); flame[flame<0.02]=0
glow=np.exp(-(((xx-cx)/(rx*7))**2+((yy-cy)/(ry*6))**2))
def P(t,terms): return sum(a*np.sin(2*np.pi*(k/L)*t+p) for a,k,p in terms)
rng=np.random.default_rng(3)
gl=[(a,k,rng.uniform(0,6.28)) for a,k in [(0.020,3),(0.015,7),(0.012,13),(0.010,23),(0.007,37),(0.005,53)]]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(int(L*FPS)):
    t=i/FPS; w=2*np.pi*t/L
    # rising waver: phase moves upward over time; all frequencies are whole cycles per loop
    dx=flame*(2.2*np.sin(0.11*yy+w*29)+1.2*np.sin(0.23*yy+w*47+1.3))
    dy=flame*(3.0*np.sin(0.07*xx+0.09*yy+w*31)+1.5*np.sin(0.19*xx+w*53+0.7))+flame*2.0
    f=cv2.remap(img,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    g=P(t,gl); fl=P(t,[(0.06,19,0.3),(0.05,41,2.1),(0.04,59,4.0)])
    f=f*(1+g*glow[...,None]+fl*flame[...,None])
    p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
