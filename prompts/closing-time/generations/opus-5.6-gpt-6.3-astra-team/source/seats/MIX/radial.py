"""Look for the inward and outward motion of a liquid front. Independent of lamp brightness."""
from coffee import *

def grid(section,area,clock):
    # TABLE/herolib ripple node: 88 mm/s, 1.9 mm width, centre displaced by
    # 1.8/-1.1 mm in the rectification in coffee.py. First difference images
    # measure an interval. Use its midpoint in the template, retain both limbs.
    offsets=np.arange(-80,81)/20.
    mm=float(cup.rinner(cup.LEVEL))
    r=np.abs(mm-(clock[None,None,:]-.5-offsets[:,None,None])*88./ct.FPS)
    model=np.exp(-.5*((r-area[None,:,None])/1.9)**2)
    truth=np.log1p(section).astype(float)
    # The room can brighten the entire surface. Reject uniform changes.
    truth-=np.nanmean(truth,axis=0,keepdims=True)
    model-=np.mean(model,axis=1,keepdims=True)
    cc=np.nansum(truth[None]*model,axis=(1,2))/np.maximum(1.e-8,np.sqrt(
        np.nansum(truth**2)*np.sum(model**2,axis=(1,2))))
    j=int(np.argmax(cc))
    return dict(shift_f=round(float(offsets[j]),3),correlation=round(float(cc[j]),4),
         at_nominal=round(float(cc[80]),4),early=round(float(cc[60]),4),late=round(float(cc[100]),4))

def measure(tag):
    a=np.load(QC/(tag+'_polar.npz')); surface=a['surface'];area=a['area']
    first=int(a['first']); layer=(area<22.)
    data={}
    reading=readjson(QC/(tag+'_coffee.json'))
    marks={r['frame']:r for r in reading['events']}
    for f in a['events']:
        k=np.arange(5,17); col=f-first+k
        section=surface[layer,:][:,col]
        if not np.isfinite(section).all():continue
        read=grid(section,area[layer],k)
        if int(f) not in marks:continue
        check=marks[int(f)]
        read['id']=check['id'];read['direct_ms']=check['onset_ms']
        read['audio_minus_wave_fit_f']=round(check['onset_ms']*ct.FPS*.001-read['shift_f'],3)
        read['trajectory_visible']=read['correlation']>=.40
        if read['trajectory_visible']:
            delayed=[grid(section,area[layer],k+offset)['shift_f'] for offset in (-1,1)]
            read['one_frame_test']=delayed
            read['test_ok']=all(abs(v-read['shift_f']-s)<.051 for s,v in zip((-1,1),delayed))
        print(f,read['shift_f'],read['correlation'],read['audio_minus_wave_fit_f'],read['trajectory_visible'])
        data[int(f)]=read
    clear=[r for r in data.values() if r['trajectory_visible']]
    grades=dict(mix=reading['mix'],scope='Correlation of image differences over the inner 22 mm with the 88 mm/s radial front. Frames +5 to +16, normalized log change with frame mean removed. Fit probes plus/minus four frames in steps of 0.05. A 0.40 correlation screen is a descriptive criterion, not a confidence interval. Reflection changes can be unrelated to the wave. Weak fits are not onset measurements.',
        observed=len(data),count=len(clear),unresolved=[r['id'] for r in data.values() if not r['trajectory_visible']],
        high_lag_f=max((abs(r['audio_minus_wave_fit_f']) for r in clear),default=None),
        one_frame_tests=bool(clear) and all(r['test_ok'] for r in clear),
        rows=data)
    writejson(QC/(tag+'_radial.json'),grades)
    return grades
if __name__=='__main__':measure(sys.argv[1])
