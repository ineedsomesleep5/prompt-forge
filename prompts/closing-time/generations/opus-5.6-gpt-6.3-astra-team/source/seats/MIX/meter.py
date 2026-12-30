"""Local BS.1770 loudness and oversampled true peak. Cross-check with bl.py ff on delivery."""
from audio import *
from scipy import ndimage
# The fixed 48 kHz prefilter and RLB high pass, stereo gains 1 and 1.
K=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
            [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
def weight(x):
    return signal.sosfilt(K,x,axis=0).astype(F)
def lufs(energy):
    return -.691+10*np.log10(np.maximum(1.e-16,energy))
def measure(x,detail=False):
    y=weight(x)
    if y.ndim==1:y=y[:,None]
    stride=FS//10
    slices=y[:len(y)//stride*stride].reshape((-1,stride,y.shape[1]))
    energy=np.mean(slices**2,axis=1,dtype=float).sum(axis=1)
    if len(energy)<4:return float(lufs(np.mean(y**2,axis=0).sum()))
    momentary=np.convolve(energy,np.ones(4)/4,mode='valid')
    lk=lufs(momentary)
    mask=lk>=-70.
    threshold=max(-70.,float(lufs(np.mean(momentary[mask])))-10.) if mask.any() else -70.
    passed=momentary[lk>=threshold]
    value=float(lufs(np.mean(passed))) if len(passed) else -160.
    if not detail:return value
    st=lufs(np.convolve(energy,np.ones(30)/30,mode='valid'))
    windows=st[st>max(value-20,-70)]
    lra=(np.percentile(windows,95)-np.percentile(windows,10)) if len(windows) else 0.
    return dict(lufs=round(value,3),gate=round(threshold,2),max_momentary_lufs=round(float(lk.max()),2),
                max_short_lufs=round(float(st.max()),2),p95_p10_lu=round(float(lra),2))
def peak_envelope(x,up=4):
    # Overlap by more than filter support to avoid block-edge overreads.
    n=len(x); y=np.zeros(n,F)
    h=signal.firwin(44*up+1,1/up,window=('kaiser',10.8)).astype(F)
    for i in range(0,n,FS*4):
        j=min(i+FS*4,n)
        lo=max(0,i-48); hi=min(n,j+48)
        block=signal.resample_poly(x[lo:hi],up,1,axis=0,window=h)[(i-lo)*up:(j-lo)*up]
        y[i:j]=np.max(np.abs(block).reshape((j-i,-1)),axis=1)
    return y
def dbtp(x,up=4):return float(db(peak_envelope(x,up).max()))
def profile(x):
    profile=measure(x,True)
    profile.update(sample_peak_db=round(float(db(np.max(np.abs(x)))),3),estimated_dbtp=round(dbtp(x),3),
       rms_db=round(float(db(rms(x))),2),dc=np.round(np.mean(x,axis=0),7).tolist(),
       lr_corr=round(float(np.corrcoef(x.T)[0,1]),4))
    return profile
CEILING=-2.73
def limiter(pk_db,g,ceiling=CEILING):
    # Linked-channel peak follower at 1 ms with lookahead and release.
    ms=FS//1000
    env=pk_db.reshape((-1,ms)).max(axis=1)
    transient=np.minimum(0.,ceiling-g-env)
    ahead=ndimage.minimum_filter1d(transient,15,mode='nearest')
    release=np.minimum(0.,np.minimum.accumulate(ahead-np.arange(len(ahead))*.14)+np.arange(len(ahead))*.14)
    slow=ndimage.gaussian_filter1d(release,1.32)
    return np.interp(np.arange(len(pk_db)),np.arange(len(slow))*ms,slow).astype(F)
def master(x,target=-16.16,ceiling=CEILING,locked_trim=None):
    # All gain is exported for exact stem summation.
    pk_db=db(peak_envelope(x))
    gain=target-measure(x) if locked_trim is None else locked_trim
    for step in range(4):
        curve=limiter(pk_db,gain,ceiling)
        factors=amp((curve+gain).astype(F)).astype(F)
        out=x*factors[:,None]
        if locked_trim is not None:break
        delta=target-measure(out)
        if abs(delta)<.025:break
        gain+=delta
    # verify interpolation didn't overshoot
    safety=min(0.,ceiling-dbtp(out))
    out*=amp(safety)
    factors*=amp(safety)
    metrics=dict(trim=round(float(gain+safety),3),max_reduction_db=round(float(-curve.min()),3),
        percent_over_1db=round(float(np.mean(curve<-1)*100),3),percent_over_3db=round(float(np.mean(curve<-3)*100),3),
        max_reduction_time=round(float(np.argmin(curve)/FS),4))
    return out,factors,metrics
if __name__=='__main__':
    import sys
    for file in sys.argv[1:]:
        y=snd(file)
        print(file,profile(y))
