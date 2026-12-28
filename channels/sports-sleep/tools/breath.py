"""Pause helpers for the sports sleep narration.
breathe(audio): add EXTRA seconds to every sentence pause (silences LO-HI s long), Nick Dec 27: "an extra 0.2 second longer breath on the periods".
trim(audio): strip leading/trailing silence so joins can be set to the same length as a paragraph pause inside a piece."""
import numpy as np, subprocess, re
SR=48000
def load(fn):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',fn,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def silences(a,db=-40,mind=0.15):
    p=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'silencedetect=n={db}dB:d={mind}','-f','null','-'],input=a.tobytes(),capture_output=True)
    t=p.stderr.decode(); s=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',t)]; e=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',t)]
    return list(zip(s,e))
def breathe(a,extra=0.2,lo=0.45,hi=0.72):
    out=[]; pos=0; n=0
    for s,e in silences(a,mind=lo):
        if s<=0.05 or e>=len(a)/SR-0.05 or e-s>hi: continue
        m=int((s+e)/2*SR); out+=[a[pos:m],np.zeros(int(extra*SR),np.float32)]; pos=m; n+=1
    out.append(a[pos:]); return np.concatenate(out),n
def trim(a,db=-45):
    S=silences(a,db=db,mind=0.05); st=0; en=len(a)
    if S and S[0][0]<=0.01: st=int(max(0,S[0][1]-0.03)*SR)
    if S and S[-1][1]>=len(a)/SR-0.02: en=int(min(len(a)/SR,S[-1][0]+0.08)*SR)
    return a[st:en]
