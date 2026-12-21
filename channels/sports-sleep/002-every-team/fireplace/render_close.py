"""render_close.py start end out.mp4 : fire-only 002, close-up fireplace (cloop0.mp4, seamless 10 s loop), 1280x720.
Only the firebox moves (rest is the clip's average frame); team name in gold on the mantel beam, 2 s dissolve at each team."""
import cv2, numpy as np, json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1280,720,24
FONT='/home/claude/timbukalso-social/channels/fonts/Cinzel.ttf'
C=json.load(open('/home/claude/sports-sleep/build002/cue_times.json')); OFF=4.0; END=OFF+C['total']+20.0
names=["SPORTS STORIES FOR SLEEP","ARIZONA CARDINALS","CHICAGO BEARS","GREEN BAY PACKERS","NEW YORK GIANTS","DETROIT LIONS","WASHINGTON COMMANDERS","PHILADELPHIA EAGLES","PITTSBURGH STEELERS","LOS ANGELES RAMS","CLEVELAND BROWNS","SAN FRANCISCO 49ERS","INDIANAPOLIS COLTS","DALLAS COWBOYS","KANSAS CITY CHIEFS","TENNESSEE TITANS","DENVER BRONCOS","BUFFALO BILLS","NEW ENGLAND PATRIOTS","NEW YORK JETS","LOS ANGELES CHARGERS","LAS VEGAS RAIDERS","MINNESOTA VIKINGS","ATLANTA FALCONS","MIAMI DOLPHINS","NEW ORLEANS SAINTS","CINCINNATI BENGALS","SEATTLE SEAHAWKS","TAMPA BAY BUCCANEERS","CAROLINA PANTHERS","JACKSONVILLE JAGUARS","BALTIMORE RAVENS","HOUSTON TEXANS","SPORTS STORIES FOR SLEEP"]
T=[0.0]+[t+OFF-1.5 for t in C['teams'][1:]]
assert len(T)==len(names)==34
D='/home/claude/sports-sleep/fireonly/'
BG=cv2.resize(cv2.imread(D+'cbg.png'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
M=cv2.resize(np.load(D+'cmask.npy'),(W,H))[...,None]
YA,YB,XA,XB=148,720,130,1150            # box that holds all of the moving fire
Mc=M[YA:YB,XA:XB]
cap=cv2.VideoCapture(D+'cloop0.mp4'); LOOP=[]
while len(LOOP)<242:                     # frame 242 repeats frame 0
    ok,f=cap.read()
    if not ok: break
    f=cv2.resize(cv2.resize(f,(1936,1080),interpolation=cv2.INTER_AREA)[:,8:1928],(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    LOOP.append(np.clip(BG[YA:YB,XA:XB]*(1-Mc)+f[YA:YB,XA:XB]*Mc,0,255).astype(np.uint8))
def plate(label):
    img=Image.fromarray(cv2.cvtColor(np.clip(BG,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB))
    size=79; f=ImageFont.truetype(FONT,size); f.set_variation_by_axes([700]); d=ImageDraw.Draw(img)
    while d.textlength(label,font=f)>1080: size-=2; f=ImageFont.truetype(FONT,size); f.set_variation_by_axes([700])
    bb=d.textbbox((0,0),label,font=f); x=640-(bb[2]-bb[0])//2-bb[0]; y=84-(bb[3]-bb[1])//2-bb[1]
    m=Image.new('L',img.size,0); ImageDraw.Draw(m).text((x,y),label,font=f,fill=255)
    a=np.asarray(img).astype(np.float32); mm=np.asarray(m).astype(np.float32)[...,None]/255
    sh=np.roll(np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[...,None]/255,-2,axis=0)
    a=a*(1-0.6*sh); a=a*(1-mm)+np.array([214,170,104],np.float32)*0.85*mm
    return cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)
PL=[plate(n) for n in names]
t0,t1,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-vf','hqdn3d=2:1.5:6:5','-c:v','libx264','-preset','veryfast','-crf',os.environ.get('CRF','35'),'-pix_fmt','yuv420p','-g',str(FPS*10),out],stdin=subprocess.PIPE)
for fi in range(round(t0*FPS),round(t1*FPS)):
    t=fi/FPS; k=max(i for i in range(len(T)) if T[i]<=t)
    if k>0 and t<T[k]+2.0:
        w=(t-T[k])/2.0; w=w*w*(3-2*w); f=cv2.addWeighted(PL[k-1],1-w,PL[k],w,0)
    else: f=PL[k].copy()
    f[YA:YB,XA:XB]=LOOP[fi%len(LOOP)]
    if t<2.0: f=cv2.convertScaleAbs(f,alpha=t/2.0)
    if t>END-4.0: f=cv2.convertScaleAbs(f,alpha=max(0,(END-t)/4.0))
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done',out,flush=True)
