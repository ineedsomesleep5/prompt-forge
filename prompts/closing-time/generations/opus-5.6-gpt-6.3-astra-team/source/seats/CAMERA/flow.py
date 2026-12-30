"""Image-space movement. Project screen-centre samples on the storefront plane at f
to the next actual camera. Units are 1920-pixel raster pixels, not preview pixels.
The analytic flat facade estimate is independent of flash flicker and sampling noise.
"""
from pathlib import Path
import sys,os,json
from scipy.spatial.transform import Rotation
import numpy as np
here=Path(__file__).resolve().parent;root=here.parents[1]
sys.path.insert(0,str(root/'common'))
import ct as c
def longest(good):
    q=np.flatnonzero(np.diff(np.r_[False,good,False].astype(int)))
    return max(zip(q[::2],q[1::2]),key=lambda p:p[1]-p[0],default=(0,0))
def measure(doc,out=None):
    r=doc['frames']
    get=lambda k:np.array([v[k] for v in r])
    L=get('lens')*c.RES[0]/doc['sensor'];P=get('pos')
    R=Rotation.from_quat(get('quat'),scalar_first=True)
    F=get('f');T=c.t(F)
    O=(R[1:]*R[:-1].inv()).magnitude()*c.FPS*180/np.pi
    V=np.linalg.norm(np.diff(P,axis=0),axis=1)*c.FPS
    def uv(W):
        D=R.inv().apply(W-P)
        return -L[:,None]*D[:,:2]/D[:,2,None]
    dt=np.arange(len(F)-1)
    stats=[]
    for name,t,feature in [('RECORD',12.9,(12.1,-6.3,1.6)),('TV',15.9,(15.065,7.1,1.46)),('FASHION',18.9,(21.55,-7.05,1.4)),('ARCADE',21.9,(25.2,6.2,1.85))]:
        side=c.STORES[name][1];mask=abs(T[:-1]-t)<1.1
        # Point currently on the optical axis, intersect an extended wall at the store depth.
        D=R.apply([0,0,-1]);d=(side*c.STORE_Y-P[:,1])/D[:,1]
        Q=P+D*d[:,None]
        nxt=R[1:].inv().apply(Q[:-1]-P[1:])
        F0=np.linalg.norm(-L[1:,None]*nxt[:,:2]/nxt[:,2,None],axis=1)
        F1=np.linalg.norm(np.diff(uv(feature),axis=0),axis=1)
        l,h=longest(mask&(F0<6));i,j=longest(mask&(O<8))
        report=dict(store=name,center_plane_frames=[int(l)+1,int(h)+1],centre_under_6_px_s=float((h-l)/c.FPS),
                    centre_px_slowest=float(F0[mask].min()),centre_px_median=float(np.median(F0[l:h])),
                    centre_px_max=float(F0[l:h].max()) if h>l else None,feature_motion_during_hold=float(np.median(F1[l:h])),
                    feature_under_6_px_s=float(np.sum(mask&(F1<6))/c.FPS),
                    below_8deg_s=float((j-i)/c.FPS),avg_speed=float(np.mean(V[i:j])),orientation_peak=float(O[mask].max()))
        stats.append(report)
        print(name,'f',l+1,h+1,'sec',round(report['centre_under_6_px_s'],3),'median px',round(report['centre_px_median'],2),'feature',round(report['feature_motion_during_hold'],2),'under8',report['below_8deg_s'])
    ret=dict(version=doc['version'],method='Optical-axis ray intersected with the extended y +/-6 m storefront plane. Projected at the following camera sample at 1920x1080. Times measure intervals, endpoint frames are both included.',stores=stats)
    for n,l,h in [('concourse',9,24),('landing',33.8,38.2)]:
        mask=(T[:-1]>=l)&(T[:-1]<h)
        ret[n]=dict(peak_rotation_deg_s=float(O[mask].max()),peak_speed_m_s=float(V[mask].max()))
    if out:out.write_text(json.dumps(ret,indent=2),encoding='utf8')
    return ret
if __name__=='__main__':
    public='--public' in sys.argv
    doc=c.load('camera.json') if public else json.loads((here/'out/candidate.json').read_text(encoding='utf8'))
    measure(doc,root/'board/preview/store_motion.json' if public else here/'out/flow.json')
