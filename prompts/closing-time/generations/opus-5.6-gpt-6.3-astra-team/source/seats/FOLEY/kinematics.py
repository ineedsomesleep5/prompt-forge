"""Derive contacts directly from MACHINES' pure frame functions."""
from dsp import *
import sys,csv,json
sys.path.insert(0,str(BASE.parent/'MACHINES'))
import drive_chain, pivots
ct=drive_chain.ct
def crossings(displacement,f,t0,period):
    n=int(np.floor(displacement.max()/period))
    goals=np.arange(1,n+1)*period
    # Preserve the first crossing through local ratchet backlash.
    increasing=np.maximum.accumulate(displacement)
    ids=np.searchsorted(increasing,goals)
    w=(goals-displacement[ids-1])/(displacement[ids]-displacement[ids-1]+1e-15)
    return ((f[ids-1]+w*(f[ids]-f[ids-1]))-t0)/ct.FPS
def slip_profile(t):
    e=ct.events(id='ESC_SLIP')[0]
    frames=np.arange(e['frame'],e['end']+1)
    pos=np.array([drive_chain.motion(f) for f in frames])
    # Signed rollback per picture interval, and the frame on which it can
    # first be resolved above a conservative 2.5 mm motion threshold.
    delta=np.maximum(0.,pos[:-1]-pos[1:])
    steps=np.flatnonzero(pos[0]-pos>=.0025)
    if not len(steps):raise ValueError('No backward tread travel after ESC_SLIP')
    first=float(steps[0]/ct.FPS)
    bottom=float(np.argmin(pos)/ct.FPS)
    speed=np.interp(t*ct.FPS,np.arange(len(delta))+.5,delta/max(delta.max(),1.e-7),left=0.,right=0.)
    envelope=speed*smooth(t,first-.46/ct.FPS,first+.14/ct.FPS)*(1-smooth(t,bottom-.8/ct.FPS,bottom))
    return envelope,first,bottom
def table(key):
    e=ct.events(id=key)[0]
    grid=np.arange(e['frame'],e['end']+1/64,1/64)
    if key=='ESC_RUN':
        vals=np.array([drive_chain.motion(f) for f in grid])
        spacing=drive_chain.pitch
    else:
        angle=np.array([pivots.angle(e,f,*e['pos'][:2]) for f in grid])
        vals=abs(angle-angle[0]);spacing=TAU
    times=crossings(vals,grid,e['frame'],spacing)
    record=[]
    for i,t in enumerate(times,1):
        offset=round(t*SR)
        record.append(dict(id=key,contact=i,film_frame=round(e['frame']+t*ct.FPS,6),local_sample=offset,
                           quant_error_us=round((offset/SR-t)*1000000,5)))
    with (BASE/'checks'/('motion_'+key.lower()+'.csv')).open('w',encoding='utf8',newline='') as fp:
        out=csv.DictWriter(fp,fieldnames=list(record[0]));out.writeheader();out.writerows(record)
    return times
if __name__=='__main__':
    for id in ('ESC_RUN','SPINNER','TURNTABLE'):
        t=table(id)
        print(id,len(t),t[:6],np.max(abs(np.rint(t*SR)/SR-t))*1000000,'us')
