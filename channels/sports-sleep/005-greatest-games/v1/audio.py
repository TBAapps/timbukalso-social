"""audio.py -> final_audio.m4a for 005 video 1 (same rules as 001: 4 s lead-in, 1.0 s gaps, fire under everything, 20% lower in the story, embers at the closing)"""
import json, subprocess, numpy as np
V='/home/claude/sports-sleep/005v1-voice'; SR=48000; OFF=4.0; GAP=1.0; HOLD=20.0
P=json.load(open('/home/claude/timbukalso-social/channels/sports-sleep/005-greatest-games/v1/voice_pieces.json'))
def dur(fn): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fn],capture_output=True,text=True).stdout)
D=[dur(f'{V}/p{n:02d}.mp3') for n in range(len(P))]
GAPS=[(2.0 if (n+1<len(P) and P[n+1].get('team_start')) else GAP) for n in range(len(P))]  # longer breath before a new team
ST=[]; t=0
for n,d in enumerate(D): ST.append(t); t+=d+GAPS[n]
total=t-GAPS[-1]; json.dump({'starts':ST,'durs':D,'gaps':GAPS,'total':total,'off':OFF},open('piece_starts.json','w'))
END=OFF+total+HOLD; N=int(END*SR); mix=np.zeros(N,np.float32)
for n,s in enumerate(ST):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{V}/p{n:02d}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    i=int((OFF+s)*SR); mix[i:i+len(a)]+=a[:N-i]
def load_clip(fn,lufs=-33.0):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',fn,'-af',f'loudnorm=I={lufs}:TP=-6:LRA=11','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def chain(clips,n,xf=2.0):
    X=int(xf*SR); out=np.zeros(n+len(clips[0]),np.float32); pos=0; k=0; ramp=np.linspace(0,1,X,dtype=np.float32)
    while pos<n:
        c=clips[k%len(clips)].copy(); c[:X]*=ramp; c[-X:]*=ramp[::-1]
        e=min(len(out),pos+len(c)); out[pos:e]+=c[:e-pos]; pos+=len(c)-X; k+=1
    return out[:n]
T='/home/claude/sports-sleep/tests/'
fire=chain([load_clip(T+f) for f in ['Fire sound 2.mp3','fire_extra_20.mp3','Fire sound 1.mp3','fire_extra_22.mp3','fire_extra_21.mp3','fire_extra_23.mp3']],N)
intro_end=OFF+ST[1]-1.0; e01=OFF+ST[-1]-0.5; talk_end=OFF+total
i01=int(e01*SR); embers=chain([load_clip(T+'Fire sound 3.mp3')],N-i01)
B=60*SR
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','aac','-b:a','96k','final_audio.m4a'],stdin=subprocess.PIPE)
for s0 in range(0,N,B):
    s1=min(N,s0+B); tt=np.arange(s0,s1,dtype=np.float64)/SR
    lvl=np.interp(tt,[0,3,intro_end,intro_end+4,talk_end,talk_end+4,END-8,END],[0,1,1,0.8,0.8,1,1,0]).astype(np.float32)
    f=fire[s0:s1]
    if s1>i01:
        k0=max(s0,i01); w=np.clip((tt[k0-s0:]-e01)/6.0,0,1).astype(np.float32)
        f=f.copy(); f[k0-s0:]=f[k0-s0:]*(1-w)+embers[k0-i01:s1-i01]*w
    p.stdin.write((mix[s0:s1]+f*lvl).tobytes())
p.stdin.close(); p.wait()
print('length',END/60,'min; story starts',intro_end,'embers',e01,'talk ends',talk_end)
