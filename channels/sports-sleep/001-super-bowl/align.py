"""align.py -> cue_times.json: absolute time of every art cue in the joined narration.
Paragraph breaks are matched to the longest silences in each piece; inside a paragraph, time is interpolated by characters."""
import json,re,subprocess,numpy as np
GAP=1.0
P=json.load(open('voice_pieces.json'))
def sil(fn):
    out=subprocess.run(['ffmpeg','-hide_banner','-i',fn,'-af','silencedetect=n=-45dB:d=0.5','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]
    en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    return list(zip(st,en))
def dur(fn): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fn]))
t0=0; cues=[]; report=[]
for pc in P:
    fn=f"/home/claude/sports-sleep/001-voice/p{pc['n']:02d}.mp3"; D=dur(fn); S=sil(fn); txt=pc['text']
    paras=txt.split('\n\n'); k=len(paras)-1
    starts=[]; o=0
    for p in paras: starts.append(o); o+=len(p)+2
    # speech start / end
    sp0=S[0][1] if S and S[0][0]<0.05 else 0.0
    sp1=S[-1][0] if S and S[-1][1]>D-0.05 else D
    inner=[s for s in S if s[0]>0.05 and s[1]<D-0.05]
    big=sorted(sorted(inner,key=lambda s:s[1]-s[0],reverse=True)[:k])
    bounds=[(sp0,None)]+[(b[1],b[0]) for b in big]  # para i speech starts at bounds[i][0]; para i-1 ends at bounds[i][1]
    pt=[]
    for i in range(len(paras)):
        a=bounds[i][0]; b=bounds[i+1][1] if i+1<len(paras) else sp1
        pt.append((a,b))
    rates=[len(paras[i])/(pt[i][1]-pt[i][0]) for i in range(len(paras)) if pt[i][1]>pt[i][0]]
    report.append((pc['n'],round(min(rates),1),round(np.median(rates),1),round(max(rates),1),[round(b[1]-b[0],2) for b in big][-1:]))
    for aid,off in pc['arts']:
        i=max(j for j in range(len(paras)) if starts[j]<=off)
        a,b=pt[i]; f=(off-starts[i])/max(1,len(paras[i]))
        cues.append([aid, round(t0+a+f*(b-a),2), pc['n']])
    t0+=D+GAP
json.dump({'cues':cues,'total':round(t0-GAP,2)},open('cue_times.json','w'),indent=0)
for r in report: print(r)
print('total', t0-GAP)
