"""Repeat and edge tests. Uses only the 21 old and alternate voices.
One narrowband figure alone can reward a simple attenuation. Normalise
attack shape metrics by their own energy as well as measuring true level.
"""
from relay_check import *
from scipy import signal
def edge(x):
    y=meter.weight(x)
    scale=watts(y).sum()
    HF=bandview(x)
    def rel(value):return round(float(10*np.log10(max(1.e-17,float(value)/scale))),2)
    freqs,psd=signal.welch(x,fs=SR,nperseg=4096,axis=0)
    psd=psd.sum(axis=1)
    centroid=np.dot(freqs,psd)/psd.sum()
    roll=freqs[np.searchsorted(np.cumsum(psd),.91*psd.sum())]
    # RMS envelope of 2–6.4 kHz, 2 ms hop.
    y2=HF[:len(HF)//96*96]
    env=np.sqrt(np.mean(watts(y2).reshape(-1,96),axis=1))
    # The number of distinct clusters in the upper 10 dB of the signal.
    thresh=env.max()*.31623
    decisive=np.where(env>thresh)[0]
    step=np.flatnonzero(np.diff(decisive)>16)+1
    starts=decisive[np.r_[0,step]]
    gaps=2*np.diff(starts)
    return dict(loudness=round(measure(x),3),centroid=round(centroid),roll91=round(roll),
        relative_high=rel(watts(HF).sum()),power24=stripe(x),clusters=len(starts),median_gap_ms=round(float(np.median(gaps)),1) if len(gaps) else None,
        gaps=' '.join(str(d) for d in gaps),peak2ms=round(float(dbv(env.max())),2))
def run():
    s=generate()
    rows=[]
    for part,f,g in [('arcade',479,511),('chaser',512,561),('menu',923,1045),('court',950,1090)]:
        for key in ['old','new']:
            source=s.direct[key][(f-1)*SPF:(g-1)*SPF]
            item=dict(part=part,first=f,last=g-1,key=key,**edge(source))
            rows.append(item);print(item)
    savecsv('relay_v6_edge.csv',rows)
if __name__=='__main__':run()
