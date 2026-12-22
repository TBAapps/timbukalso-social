"""align.py -> cue_times.json: absolute time of every art cue in the joined narration.
Each paragraph's start is found in the whisper transcript (/home/claude/sports-sleep/transcripts/tNN.json), then snapped to the
end of the nearest pause; inside a paragraph, time is interpolated by characters."""
import json,re,subprocess,numpy as np,difflib,sys
sys.path.insert(0,'/home/claude/sports-sleep'); from txnorm import norm
def para_times(n,paras):
    ch=json.load(open(f'/home/claude/sports-sleep/transcripts/t{n:02d}.json'))['chunks']
    W=[];T=[]
    for c in ch:
        a,b=c['timestamp']; b=b if b is not None else a+2; w=norm(c['text'])
        for j,x in enumerate(w): W.append(x); T.append(a+(b-a)*j/max(1,len(w)))
    S=[];idx=[]
    for i,p in enumerate(paras):
        idx.append(len(S)); S+=norm(p)
    m={}
    for blk in difflib.SequenceMatcher(None,S,W,autojunk=False).get_matching_blocks():
        for k in range(blk.size): m[blk.a+k]=T[blk.b+k]
    out=[]
    for i in idx:
        j=i
        while j not in m and j<len(S)-1: j+=1
        out.append(m.get(j))
    return out
GAP=1.0
D2='/home/claude/timbukalso-social/channels/sports-sleep/004-college-football'
P=json.load(open(D2+'/voice_pieces.json'))
PS=json.load(open('/home/claude/timbukalso-social/channels/sports-sleep/004-college-football/piece_starts.json'))
def sil(fn):
    out=subprocess.run(['ffmpeg','-hide_banner','-i',fn,'-af','silencedetect=n=-45dB:d=0.5','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]
    en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    return list(zip(st,en))
def dur(fn): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fn]))
t0=0; cues=[]; report=[]; teams=[]
for pc in P:
    fn=f"/home/claude/sports-sleep/004-voice/p{pc['n']:02d}.mp3"; D=dur(fn); S=sil(fn); txt=pc['text']
    paras=txt.split('\n\n'); k=len(paras)-1
    starts=[]; o=0
    for p in paras: starts.append(o); o+=len(p)+2
    # speech start / end
    sp0=S[0][1] if S and S[0][0]<0.05 else 0.0
    sp1=S[-1][0] if S and S[-1][1]>D-0.05 else D
    inner=[s for s in S if s[0]>0.05 and s[1]<D-0.05]
    def bounds_from(big,inner=inner):
        bounds=[(sp0,None)]+[(x[1],x[0]) for x in big]
        return [(bounds[i][0], bounds[i+1][1] if i+1<len(paras) else sp1) for i in range(len(paras))]
    def spread(pt):
        r=[len(paras[i])/(pt[i][1]-pt[i][0]) if pt[i][1]>pt[i][0] else 999 for i in range(len(paras)) if len(paras[i])>80]
        return max(r)/min(r) if r else 1
    # method 1: the k longest pauses; method 2: pauses nearest each paragraph start found in the transcript. keep the steadier one.
    big1=sorted(sorted(inner,key=lambda s:s[1]-s[0],reverse=True)[:k])
    est=[None]*len(paras)
    big=[]
    for i in range(1,len(paras)):
        e=est[i]; used=set(big)
        cand=[s for s in inner if s[1]-s[0]>=0.95 and s not in used]
        if e is not None:
            near=[s for s in cand if abs(s[1]-e)<3.0] or [s for s in inner if s[1]-s[0]>=0.6 and s not in used and abs(s[1]-e)<3.0]
            if near: big.append(min(near,key=lambda s:abs(s[1]-e))); continue
        big.append(max(cand,key=lambda s:s[1]-s[0]))
    big2=sorted(big)
    big=big1 if spread(bounds_from(big1))<=spread(bounds_from(big2)) else big2

    bounds=[(sp0,None)]+[(b[1],b[0]) for b in big]  # para i speech starts at bounds[i][0]; para i-1 ends at bounds[i][1]
    pt=[]
    for i in range(len(paras)):
        a=bounds[i][0]; b=bounds[i+1][1] if i+1<len(paras) else sp1
        pt.append((a,b))
    rates=[len(paras[i])/(pt[i][1]-pt[i][0]) for i in range(len(paras)) if pt[i][1]>pt[i][0]]
    if False: print('p30 para rates',[round(len(paras[i])/(pt[i][1]-pt[i][0]),1) for i in range(len(paras))],[len(p) for p in paras])
    report.append((pc['n'],round(min(rates),1),round(np.median(rates),1),round(max(rates),1),[round(b[1]-b[0],2) for b in big][-1:]))
    tb=[0]*(1 if pc.get('team_start') else 0)+[i+1 for i,x in enumerate(pc['tts'].split(' <#')[1:]) if x.startswith('2.0#>')]
    for i in tb: teams.append(round(t0+pt[i][0],2))
    for aid,off in pc['arts']:
        i=max(j for j in range(len(paras)) if starts[j]<=off)
        a,b=pt[i]; f=(off-starts[i])/max(1,len(paras[i]))
        cues.append([aid, round(t0+a+f*(b-a),2), pc['n']])
    t0+=D+PS['gaps'][pc['n']]
json.dump({'teams':teams,'cues':cues,'total':round(t0-PS['gaps'][-1],2)},open('/home/claude/sports-sleep/build004/cue_times.json','w'),indent=0)
for r in report: print(r)
print('total', t0-PS['gaps'][-1], 'audio total', PS['total'])
