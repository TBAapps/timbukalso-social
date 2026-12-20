import parselmouth, numpy as np, subprocess, re, sys
def pitch(s):
    f=s.to_pitch().selected_array['frequency']; f=f[f>0]; return np.median(f) if len(f) else 0
allh=[]
for n in range(31):
    fn=f'p{n:02d}.mp3'; s=parselmouth.Sound(fn)
    out=subprocess.run(['ffmpeg','-hide_banner','-i',fn,'-af','silencedetect=n=-45dB:d=0.9','-f','null','-'],capture_output=True,text=True).stderr
    ends=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    hs=[pitch(s.extract_part(e,min(e+4,s.duration))) for e in ends if e+4<s.duration]
    allh+=hs
    if n in (0,1,3,6,7,10,14,19,21,22,23,24,25,29,30): print(f"p{n:02d} first {pitch(s.extract_part(0,4)):.1f}  internal para heads median {np.median(hs):.1f} p90 {np.percentile(hs,90):.1f} max {max(hs):.1f} (n={len(hs)})")
print('ALL internal para-start heads: median %.1f p90 %.1f p95 %.1f'%(np.median(allh),np.percentile(allh,90),np.percentile(allh,95)))
