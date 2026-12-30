"""Read the contract in plain Python. Audio dubs refer to frame numbers, never timecode strings."""
from audio import *
import sys
sys.path.insert(0,str(COMMON))
import ct
assert FS%ct.FPS==0
SPF=FS//ct.FPS
N=ct.F_END*SPF
SECONDS=ct.t(ct.F_END+1)
FRAMES=np.arange(1,ct.F_END+1)
FRAME_SEC=ct.t(FRAMES)
def moments():
    ev={e['id']:ct.t(e['frame']) for e in ct.events()}
    if ev:
        return dict(music=tuple(ev['MUSIC_'+name] for name in ('START','SAG','STOP')),vents=ev['HVAC'],**ct.BEATS)
    return dict(music=ct.MUSIC,vents=ct.VENTS_ON,**ct.BEATS)
def camera():
    raw=ct.load("camera.json")
    if raw is not None:
        from scipy.spatial.transform import Rotation
        rows=[r for r in raw['frames'] if 1<=r['f']<=ct.F_END]
        assert [r['f'] for r in rows]==list(FRAMES)
        rot=Rotation.from_quat(np.roll([r['quat'] for r in rows],-1,axis=1))
        xyz=np.array([r['pos'] for r in rows])
        right=rot.apply([1.,0.,0.])
        look=rot.apply([0.,0.,-1.])
    else:
        xyz,target,*_=map(np.array,zip(*(ct.cam_rough(i) for i in FRAMES)))
        look=target-xyz
        look/=np.linalg.norm(look,axis=1)[:,None]
        right=np.cross(look,[0.,0.,1.])
        right/=np.linalg.norm(right,axis=1)[:,None]
    return xyz,right,look
