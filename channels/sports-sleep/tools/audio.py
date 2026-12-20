"""audio.py -> final_audio.m4a : 4 s lead-in, pieces joined with 1.0 s gaps, crackle under the intro and the ending."""
import json, subprocess, numpy as np, soundfile as sf
D='/home/claude/timbukalso-social/channels/sports-sleep/001-super-bowl'
C=json.load(open(f'{D}/cue_times.json')); ST=json.load(open(f'{D}/piece_starts.json'))
SR=48000; OFF=4.0; HOLD=20.0; END=OFF+C['total']+HOLD
N=int(END*SR); voice=np.zeros(N,np.float32)
for n,s in enumerate(ST):
    x=subprocess.run(['ffmpeg','-v','error','-i',f'/home/claude/sports-sleep/001-voice/p{n:02d}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(x,np.float32); i=int((OFF+s)*SR); voice[i:i+len(a)]+=a[:N-i]
def load_fire(fn,lufs=-33.0,secs=200):
    # ElevenLabs fire loop (30 s, made to loop), tiled and set to a quiet level under the voice
    x=subprocess.run(['ffmpeg','-v','error','-i',fn,'-af',f'loudnorm=I={lufs}:TP=-6:LRA=11','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(x,np.float32); n=int(secs*SR); return np.tile(a,n//len(a)+1)[:n]
FIRE_IN=load_fire('/home/claude/sports-sleep/tests/Fire sound 2.mp3'); FIRE_END=load_fire('/home/claude/sports-sleep/tests/Fire sound 3.mp3',lufs=-35.0)
env=np.zeros(N,np.float32); bed=np.zeros(N,np.float32)
def place(t0,t1,fin,fout,startoff=0,cr=None):
    i0,i1=int(t0*SR),int(t1*SR); L=i1-i0; seg=cr[startoff:startoff+L]
    e=np.ones(L,np.float32); fi,fo=int(fin*SR),int(fout*SR)
    e[:fi]=np.linspace(0,1,fi); e[L-fo:]=np.minimum(e[L-fo:],np.linspace(1,0,fo))
    bed[i0:i1]+=seg*e
intro_end=OFF+ST[1]-1.0
place(0.0,intro_end+6.0,3.0,6.0,cr=FIRE_IN)
e26=[t for a,t,n in C['cues'] if a=='e26'][0]+OFF
place(e26,END,4.0,8.0,cr=FIRE_END)
mix=voice+bed
sf.write('mix.wav',mix,SR,subtype='PCM_24')
subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-c:a','aac','-b:a','96k','-ac','1','final_audio.m4a'],check=True)
print('length',END, 'intro crackle until',intro_end+6,'ending crackle from',e26)
