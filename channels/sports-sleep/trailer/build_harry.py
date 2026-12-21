"""Harry channel trailer: fire-loop picture with a very slow push-in, channel voice, fire sound under it all."""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0,'/home/claude/sports-sleep/build002')
SR=48000; FPS=24; W,H=1920,1080
V0=0.8; TAIL=6.0
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
D=V0+dur('vo.mp3')+TAIL; N=int(D*SR)
def load(fn,lufs=None):
    af=['-af',f'loudnorm=I={lufs}:TP=-6:LRA=11'] if lufs else []
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',fn,*af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
vo=load('vo.mp3'); mix=np.zeros(N,np.float32); i=int(V0*SR); mix[i:i+len(vo)]+=vo[:N-i]
T='/home/claude/sports-sleep/tests/'
clips=[load(T+f,-33.0) for f in ['Fire sound 2.mp3','fire_extra_20.mp3','Fire sound 1.mp3']]
X=int(2*SR); fire=np.zeros(N+len(clips[0]),np.float32); pos=0; k=0; r=np.linspace(0,1,X,dtype=np.float32)
while pos<N:
    c=clips[k%3].copy(); c[:X]*=r; c[-X:]*=r[::-1]; e=min(len(fire),pos+len(c)); fire[pos:e]+=c[:e-pos]; pos+=len(c)-X; k+=1
t=np.arange(N)/SR; lvl=np.interp(t,[0,0.6,D-3.5,D],[0,0.9,0.9,0]).astype(np.float32)
out=mix+fire[:N]*lvl
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','aac','-b:a','160k','audio.m4a'],input=out.tobytes())
cap=cv2.VideoCapture('fire_loop.mp4'); L=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(f)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','audio.m4a',
  '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-shortest','-movflags','+faststart','Sports Stories for Sleep - channel trailer with Harry.mp4'],stdin=subprocess.PIPE)
NF=int(D*FPS)
for fi in range(NF):
    tt=fi/FPS; s=1+0.045*(tt/D)          # very slow push-in toward Harry and the fire
    cx,cy=W*0.42,H*0.55
    M=np.float32([[s,0,cx-s*cx],[0,s,cy-s*cy]])
    fr=cv2.warpAffine(frames[fi%len(frames)],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if tt<0.5: fr=cv2.convertScaleAbs(fr,alpha=tt/0.5)
    if tt>D-3.0: fr=cv2.convertScaleAbs(fr,alpha=max(0,(D-tt)/3.0))
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('length',round(D,1))
