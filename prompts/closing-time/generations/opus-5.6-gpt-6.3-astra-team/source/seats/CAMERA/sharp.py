"""Native projection speed over a plane at the focus distance and the middle of the escalators."""
from pathlib import Path
import json,numpy as np,sys
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[2]
def run(path,tag):
    cam=json.loads((root/path).read_text())['frames']
    r=Rotation.from_quat([v['quat'] for v in cam],scalar_first=True)
    P=np.array([v['pos'] for v in cam]);L=np.array([v['lens'] for v in cam])*1920/36
    d=np.array([v['focus'] for v in cam])
    def uv(r,p,l,target):
        a=r.inv().apply(target-p)
        return a[:,:2]*(-l/a[:,2])[:,None]
    def flow(a):
        return np.linalg.norm(uv(r[1:],P[1:],L[1:],a[:-1])-uv(r[:-1],P[:-1],L[:-1],a[:-1]),axis=1)
    center=flow(P+r.apply([0,0,-1])*d[:,None])
    far=flow(np.zeros_like(P)+np.array([34.65,0,2.4]))
    middle=flow(np.zeros_like(P)+np.array([17,0,2.4]))
    good=(np.maximum(center,far)<3)&(np.arange(len(far))>=184)&(np.arange(len(far))<244)
    changes=np.flatnonzero(np.diff(np.r_[False,good,False].astype(int)))
    print('hold',[(x+1,y+1,y-x)for x,y in zip(changes[::2],changes[1::2])])
    print('frame    ctr    far    hall')
    for f in [170,180,185,190,200,210,215,220,223,225,230,235,240,245,255,265,276]:
        print(f,' '.join('%6.2f'%v[f-1] for v in (center,far,middle)))
    data=np.column_stack((np.arange(170,277),center[169:276],far[169:276],middle[169:276]))
    np.savetxt(root/f'board/preview/B_{tag}.csv',data,fmt=['%d','%.3f','%.3f','%.3f'],delimiter=',',header='f_to_fplus1,centre_focus_px,escalators_px,midhall_px',comments='')
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
