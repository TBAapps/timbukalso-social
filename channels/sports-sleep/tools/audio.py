"""audio.py -> final_audio.m4a : 4 s lead-in, pieces joined with 1.0 s gaps, fire under the whole video (20% lower once the story starts)."""
import json, subprocess, numpy as np, soundfile as sf
D='/home/claude/timbukalso-social/channels/sports-sleep/001-super-bowl'
C=json.load(open(f'{D}/cue_times.json')); ST=json.load(open(f'{D}/piece_starts.json'))
SR=48000; OFF=4.0; HOLD=20.0; END=OFF+C['total']+HOLD
N=int(END*SR); voice=np.zeros(N,np.float32)
for n,s in enumerate(ST):
    x=subprocess.run(['ffmpeg','-v','error','-i',f'/home/claude/sports-sleep/001-voice/p{n:02d}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(x,np.float32); i=int((OFF+s)*SR); voice[i:i+len(a)]+=a[:N-i]
def load_clip(fn,lufs=-33.0):
    x=subprocess.run(['ffmpeg','-v','error','-i',fn,'-af',f'loudnorm=I={lufs}:TP=-6:LRA=11','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32).copy()
def chain(clips,n,xf=2.0):
    # join different fire clips end to end with 2 s crossfades, cycling through them, so the fire never repeats every 30 s
    X=int(xf*SR); out=np.zeros(n+len(clips[0]),np.float32); pos=0; k=0
    ramp=np.linspace(0,1,X,dtype=np.float32)
    while pos<n:
        c=clips[k%len(clips)].copy(); c[:X]*=ramp; c[-X:]*=ramp[::-1]
        e=min(len(out),pos+len(c)); out[pos:e]+=c[:e-pos]; pos+=len(c)-X; k+=1
    return out[:n]
T='/home/claude/sports-sleep/tests/'
fire=chain([load_clip(T+f) for f in ['Fire sound 2.mp3','fire_extra_20.mp3','Fire sound 1.mp3','fire_extra_22.mp3','fire_extra_21.mp3','fire_extra_23.mp3']],N)
intro_end=OFF+ST[1]-1.0; e26=[t for a,t,n in C['cues'] if a=='e26'][0]+OFF; talk_end=OFF+C['total']
i26=int(e26*SR); embers=chain([load_clip(T+'Fire sound 3.mp3')],N-i26)
# level: full under the opening, 20% lower once the story starts, embers take over at the ending scene,
# back to full after the last words, then fade out. Worked in 60 s blocks to keep memory low.
B=60*SR
for s0 in range(0,N,B):
    s1=min(N,s0+B); tt=np.arange(s0,s1,dtype=np.float64)/SR
    lvl=np.interp(tt,[0,3,intro_end,intro_end+4,talk_end,talk_end+4,END-8,END],[0,1,1,0.8,0.8,1,1,0]).astype(np.float32)
    f=fire[s0:s1]
    if s1>i26:
        k0=max(s0,i26); w=np.clip((tt[k0-s0:]-e26)/6.0,0,1).astype(np.float32)
        f=f.copy(); f[k0-s0:]=f[k0-s0:]*(1-w)+embers[k0-i26:s1-i26]*w
    voice[s0:s1]+=f*lvl
del fire
mix=voice
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','aac','-b:a','96k','final_audio.m4a'],stdin=subprocess.PIPE)
for s0 in range(0,N,B): p.stdin.write(mix[s0:s0+B].tobytes())
p.stdin.close(); p.wait()
print('length',END,'story starts',intro_end,'embers from',e26,'talk ends',talk_end)
