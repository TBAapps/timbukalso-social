"""render.py n [n ...]  -> chunks/cNN.mp4, one chunk per narration piece (plus its trailing gap).
Chunk 0 also holds the lead-in, the last chunk the ending hold. Timing comes from cue_times.json (align.py)."""
import cv2, numpy as np, json, sys, subprocess, os
D='/home/claude/timbukalso-social/channels/sports-sleep/004-college-football'; B='/home/claude/sports-sleep/build004'
C=json.load(open(f'{B}/cue_times.json')); OFF=4.0; HOLD=20.0; XF=2.0; FPS=24; W,H=1920,1080
cues=[(a,t+OFF,n) for a,t,n in C['cues']]; END=OFF+C['total']+HOLD
piece_start=json.load(open(f'{D}/piece_starts.json'))['starts']  # list of narration start time of each piece (no OFF)
bounds=[0.0]+[s+OFF for s in piece_start[1:]]+[END]
FIRE={'a00':'/home/claude/sports-sleep/build/fire_a00.mp4','e01':'/home/claude/sports-sleep/build/fire_e26.mp4'}
SW,SH=2035,1145
ZOOM=float(os.environ.get('ZOOM','0'))  # 0 = still drawings (keeps the 2h47m file under 500 MB)
class Fire:
    def __init__(s,f): s.f=f; s.cap=None; s.pos=-1; s.n=int(cv2.VideoCapture(f).get(cv2.CAP_PROP_FRAME_COUNT))
    def get(s,i):
        i%=s.n
        if s.cap is None or i!=s.pos+1:
            s.cap=cv2.VideoCapture(s.f); s.cap.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,fr=s.cap.read(); s.pos=i
        if not ok: s.cap=None; return s.get(i)
        return fr
cache={}; fires={}
def src(a):
    if a not in cache:
        if len(cache)>3: cache.pop(next(iter(cache)))
        pth=f'{D}/art/{a}.png' if os.path.exists(f'{D}/art/{a}.png') else f'{D}/photos/{a}.jpg'
        cache[a]=cv2.resize(cv2.imread(pth),(SW,SH),interpolation=cv2.INTER_AREA)
    return cache[a]
def view(k,t,fi):
    a,s,_=cues[k]; e=cues[k+1][1]+XF if k+1<len(cues) else END
    if a in FIRE:
        if a not in fires: fires[a]=Fire(FIRE[a])
        return fires[a].get(fi)
    p=min(1,max(0,(t-s)/(e-s))); A=ZOOM*min(0.05,0.0005*(e-s))
    z=1+A*p if k%2==0 else 1+A*(1-p)
    sc=W*z/SW
    M=np.float32([[sc,0,W/2-sc*SW/2],[0,sc,H/2-sc*SH/2]])
    return cv2.warpAffine(src(a),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
os.chdir(B); os.makedirs('chunks',exist_ok=True)
for n in map(int,sys.argv[1:]):
    a,b=bounds[n],bounds[n+1]; f0,f1=round(a*FPS),round(b*FPS)
    out=f'chunks/c{n:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf',os.environ.get('CRF','20'),'-pix_fmt','yuv420p','-g',os.environ.get('GOP',str(FPS*600)),'-x264-params','scenecut=0',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for fi in range(f0,f1):
        t=fi/FPS
        k=max(j for j in range(len(cues)) if cues[j][1]<=t) if t>=cues[0][1] else 0
        fr=view(k,t,fi)
        if k>0 and t<cues[k][1]+XF:
            m=(t-cues[k][1])/XF; m=m*m*(3-2*m)
            fr=cv2.addWeighted(view(k-1,t,fi),1-m,fr,m,0)
        if t<2.0: fr=cv2.convertScaleAbs(fr,alpha=t/2.0)
        if t>END-4.0: fr=cv2.convertScaleAbs(fr,alpha=max(0,(END-t)/4.0))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); os.replace(out+'.tmp.mp4',out); print('done',n,flush=True)
