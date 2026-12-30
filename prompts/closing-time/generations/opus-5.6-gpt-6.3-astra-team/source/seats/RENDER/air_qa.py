"""End-to-end air gate test on a real 1080p plate with a controlled linear pass.
Test-only derivatives live under bench, never frames. It is a code test, not a lighting proof.
"""
from pathlib import Path
import argparse,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from watch import FrameWatch
base=ROOT/'bench'/'air_qa';base.mkdir(exist_ok=True)
args=argparse.Namespace(source='bench/prodtest/s96/raw',air=base/'air',out=base/'grade',frames='190',
    air_frames='190',recipe='bench/fixed/grade2324',report=None,width=WIDTH,height=HEIGHT,mode='light',
    ext='exr',compression=1,grain=0)
a=framefile(args.air,190,'exr')
if a.exists():a.unlink()
def put(air):
    ok,data=cv2.imencode('.exr',cv2.cvtColor(air,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF])
    assert ok
    write(a,data.tobytes())
w=FrameWatch(args)
assert framefile(w.src,190,'exr').exists()
assert not w.check()
assert w.report()['missing']=='190'
put(np.full((540,960,3),.002,np.float32))
assert w.check() and 'native size' in w.report()['errors'][190]
test=np.zeros((HEIGHT,WIDTH,3),np.float32)
test[:,0:WIDTH//2]=.002
put(test)
assert w.check() and not w.report()['missing']
r=w.rows[190].copy()
assert r['air_sha256']==digest(a)
args.resume=True
w=FrameWatch(args)
assert not w.check() and w.rows[190]==r
test[:,0:WIDTH//2]=.01
put(test)
w=FrameWatch(args)
assert len(w.rows)==0 and w.check() and not w.report()['missing']
assert r['air_sha256']!=w.rows[190]['air_sha256'] and r['output_sha256']!=w.rows[190]['output_sha256']
assert r['input_sha256']==w.rows[190]['input_sha256']
print('PASS absent air gate, low-resolution rejection, true 1080p add, unchanged resume and air replacement',flush=True)
