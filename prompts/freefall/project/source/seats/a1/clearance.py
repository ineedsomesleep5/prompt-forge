"""A1. Static stand against O1's sampled camera + O2's live motion caches.
No Blender launch, no render. Run again whenever O2 publishes a new bake.
"""
from pathlib import Path
import numpy as np,sys
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'seats/o2'),str(root/'common')]
import motion as m,freefall_common as fc

GX,GY=2.85,-3.2
# Envelopes (low,high,radius). Includes cage and adjustment nut. Excludes cord.
pieces=[(0.,.055,.181),(.055,.11,.128),(.11,.165,.036),(.165,.815,.022),
        (.815,.87,.061),(.87,1.384,.037),(1.384,1.619,.086)]

def gap(p):
    r=np.hypot(p[...,0]-GX,p[...,1]-GY)
    z=p[...,2]
    return np.minimum.reduce([np.hypot(np.maximum(0.,r-R),np.maximum(0.,np.maximum(lo-z,z-hi))) for lo,hi,R in pieces])

def picture(t):
    return np.interp(t,fc.phys(np.arange(1,721)),np.arange(1,721))

def check_camera():
    cam=np.load(root/'seats/o1/camera.npz')
    distance=np.hypot(cam['pos'][:,0]-GX,cam['pos'][:,1]-GY)-.181
    print('conservative camera gap',round(distance.min(),4),'at',cam['frame'][distance.argmin()])
    assert distance.min()>.3
    points=np.array([[GX,GY,z] for z in (.0,1.496,1.619)])
    v=(points-cam['pos'][:,None])@cam['rot']
    xy=v[:,:,:2]*cam['lens'][:,None,None]*np.array([-1920./36,1920./36])/v[:,:,2:]+[960.,540.]
    on=(v[:,:,2]<0).all(1)&(xy>[24.,24.]).all((1,2))&(xy<[1896,1056]).all((1,2))
    i=cam['frame'][on]
    print('fully framed',[(float(a[0]),float(a[-1])) for a in np.split(i,np.flatnonzero(np.diff(i)>.28)+1) if len(a)])
    for f in [640,645,650]:
        print('stand projection',f,xy[cam['frame']==f].round(1).tolist())

def movement():
    m._open()
    A=m._extra()
    T=m.T
    print('current',m.cur())
    metal=np.flatnonzero(np.isin(T['cls'],['brass','steel','sleeve']))
    rad=np.linalg.norm(T['half'],axis=1)
    need=(np.char.startswith(T['cls'],'crystal')|(T['cls']=='lamp_glass'))
    seq=A['burst']
    fall=m._open()['fall'][1]
    P=fall[:,metal,:]
    before=np.min(np.hypot(P[:,:,0]-GX,P[:,:,1]-GY)-rad[metal]-.181)
    print('conservative pre-hit brass gap',round(float(before),4))
    assert before>.3
    mins=np.full(len(rad),1e6)
    at=np.full(len(rad),-1)
    active=np.arange(len(rad))
    for i,t in enumerate(seq[0]):
        p=seq[1][i]
        # Axis-aligned cylinder covering the whole stand, plus each object's
        # scaled bounding sphere. This deliberately overestimates the volume.
        d=np.hypot(p[:,0]-GX,p[:,1]-GY)-rad-.181
        better=(d<mins)&(t<A['x']['toff'])
        mins[better]=d[better]
        at[better]=i
    r=metal[np.argmin(mins[metal])]
    print('conservative brass gap',round(float(mins[r]),4),'row',r,T['name'][r],'at',round(float(picture(seq[0][at[r]])),2))
    print('ALL brass under .30 m',[(int(j),str(T['name'][j]),round(float(mins[j]),3),seq[1][at[j],j].round(3).tolist()) for j in metal if mins[j]<.30])
    brass_ok=mins[r]>.30
    # Include a margin for passage through the stand between cache samples.
    # O1's vertex samples include edges. Inspect only close pieces, at the
    # cache times plus interpolated subframes of every close segment.
    V=np.load(root/'seats/o1/_partverts.npz')
    print('whole glass candidates',np.count_nonzero(need&(mins<.085)))
    def check(rows,source,kind,half,scale,shard=False):
        hits=0
        for r in rows:
            ts,P,Q=source
            pos=P[:,r].astype(float)
            quat=m.unit(Q[:,r].astype(float))
            visible=ts>=A['s']['ton'][r] if shard else ts<A['x']['toff'][r]
            use=(ts>fc.phys(479))&(ts<fc.phys(661))&visible
            d=gap(pos)-np.linalg.norm(half[r])
            sel=use&(d<.06)
            if not sel.any():continue
            sel=(sel|np.roll(sel,-1)|np.roll(sel,1))&use
            z=np.flatnonzero(sel)
            name=kind[r]
            if shard:
                w=z[d[z].argmin()]
                if d[w]<=.0:
                    print('shard candidate',r,name,'at',round(float(picture(ts[w])),2),'pos',pos[w].round(3),'bounding radius',round(float(np.linalg.norm(half[r])),3))
                continue
            raw=V[name].astype(float)*scale[r]
            # Retain the extreme points; long spears have closely spaced
            # vertices along the pin and fewer across a single planar face.
            if len(raw)>2200:raw=raw[::len(raw)//2000]
            ix=np.clip(z,0,len(pos)-2)
            times=np.unique((ix[:,None]+np.arange(4)/4).ravel())
            times=times[visible[times.astype(int)]]
            first=9999.;last=0.
            for timeset in np.array_split(times, max(1,(len(times)+15)//16)):
                if not len(timeset):continue
                i=timeset.astype(int)
                u=(timeset-i)[:,None]
                C=pos[i]*(1-u)+pos[i+1]*u
                q0,q1=quat[i],quat[i+1]
                q1=np.where((q0*q1).sum(1,keepdims=True)<0,-q1,q1)
                Qw=m.unit(q0*(1-u)+q1*u)
                glob=m.qrot(Qw[:,None,:],raw[None,:,:])+C[:,None,:]
                d2=gap(glob).min(1)
                hit=timeset[d2<.002]
                if len(hit):
                    h=picture(np.interp(hit,np.arange(len(ts)),ts))
                    first=min(first,h.min());last=max(last,h.max())
            if first<9999.:
                hits+=1
                print('whole candidate',r,name,'from',round(first,2),'to',round(last,2))
        print('hits',hits)
    check(active[need&(mins<.085)],seq,T['name'],T['half'],T['scale'])
    S=A['s']
    h=S['half']
    ids=np.flatnonzero(h.max(1)>.025)
    check(ids,A['sh'],np.asarray(S['names'])[S['kind']],h,S['scale'],True)
    if not brass_ok:print('clearance required on loose brass rows')

if __name__=='__main__':
    fc.low_priority()
    check_camera()
    movement()

