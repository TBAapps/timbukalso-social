"""crackle.py out.wav seconds -- soft fireplace crackle, made from filtered noise (no recording needed)."""
import numpy as np, sys, scipy.signal as ss, soundfile as sf
out,secs=sys.argv[1],float(sys.argv[2]); SR=48000; N=int(SR*secs); rng=np.random.default_rng(7)
# low steady roar: brown-ish noise, low-passed, slow breathing
b=np.cumsum(rng.standard_normal(N)); b-=ss.filtfilt(*ss.butter(1,0.5/(SR/2),'high'),b)*0+ss.filtfilt(*ss.butter(2,1/(SR/2)),b)
roar=ss.filtfilt(*ss.butter(2,[60/(SR/2),500/(SR/2)],'band'),b); roar/=np.abs(roar).max()
breath=1+0.25*np.sin(2*np.pi*np.cumsum(0.05+0.03*np.sin(np.linspace(0,9,N)))/SR)
y=0.10*roar*breath
# crackles: short noise bursts, mostly tiny, some medium, rare pops
t=0.0
while t<secs-0.3:
    t+=rng.exponential(1/7.0)
    i=int(t*SR); r=rng.random()
    amp=0.04+0.10*rng.random() if r<0.85 else (0.18+0.12*rng.random() if r<0.97 else 0.32+0.1*rng.random())
    L=int(SR*rng.uniform(0.002,0.012 if r<0.97 else 0.03)); dec=np.exp(-np.arange(L)/(L/4))
    burst=rng.standard_normal(L)*dec*amp
    # sometimes a few sparks right after each other
    for j in range(1 if rng.random()<0.7 else rng.integers(2,5)):
        k=i+int(j*SR*rng.uniform(0.008,0.04))
        if k+L<N: y[k:k+L]+=burst*(0.7**j)
hp=ss.butter(2,[700/(SR/2),9000/(SR/2)],'band')
crack=y-0.10*roar*breath; crack=ss.lfilter(*hp,crack)
y=0.10*roar*breath+crack
y=ss.lfilter(*ss.butter(2,11000/(SR/2)),y)
y/=np.abs(y).max()*1.25
sf.write(out,np.stack([y,np.roll(y,int(SR*0.013))],1).astype(np.float32),SR)
