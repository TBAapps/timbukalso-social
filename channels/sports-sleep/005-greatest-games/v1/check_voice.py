import parselmouth, numpy as np, subprocess, json, re, sys
P=json.load(open('/home/claude/timbukalso-social/channels/sports-sleep/005-greatest-games/v1/voice_pieces.json'))
def pitch(snd):
    p=snd.to_pitch(); f=p.selected_array['frequency']; f=f[f>0]; return np.median(f) if len(f) else 0
rows=[]
import os
for pc in P:
    if not os.path.exists(f'/home/claude/sports-sleep/005v1-voice/p{pc["n"]:02d}.mp3'): continue
    n=pc['n']; fn=f'/home/claude/sports-sleep/005v1-voice/p{n:02d}.mp3'
    s=parselmouth.Sound(fn); d=s.duration
    head=pitch(s.extract_part(0,4)); tail=pitch(s.extract_part(d-4,d)); mid=pitch(s)
    lu=subprocess.run(['ffmpeg','-hide_banner','-i',fn,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    I=re.findall(r'I:\s+(-?[\d.]+) LUFS',lu)[-1]
    w=len(pc['text'].split())
    rows.append((n,d,head,tail,mid,float(I),w/(d/60)))
    print(f"p{n:02d} {d/60:5.2f}m head {head:5.1f} tail {tail:5.1f} med {mid:5.1f} {I} LUFS {w/(d/60):5.1f} wpm")
print('JOINS (next head - prev tail):')
for a,b in zip(rows,rows[1:]):
    diff=b[2]-a[3]; print(f"{a[0]:02d}->{b[0]:02d} {diff:+.1f}", '<<<' if diff>5 else '')
