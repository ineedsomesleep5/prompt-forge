"""Test fixture for distance data, native air and RGB preservation. Test output under bench only."""
from pathlib import Path
import argparse,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from watch import FrameWatch
base=ROOT/'bench'/'mist_qa'
args=argparse.Namespace(source=base/'src',air=base/'air',out=base/'grade',frames='190',air_frames='190',
                       recipe='bench/mist2354',report=None,width=WIDTH,height=HEIGHT,mode='light',ext='exr',compression=1,grain=0)
def put(dst,a):
    ok,data=cv2.imencode('.exr',a,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF])
    assert ok
    write(dst,data.tobytes())
dst=framefile(args.source,190,'exr');air=framefile(args.air,190,'exr')
w=FrameWatch(args)
raw=cv2.imread(str(ROOT/'bench/prodtest/s96/raw/f0190.exr'),cv2.IMREAD_UNCHANGED)
rgba=np.zeros((HEIGHT,WIDTH,4),np.float32);rgba[:,:,:3]=raw
rgba[:,WIDTH//2:,3]=.5
put(air,np.full_like(raw,.0002))
put(dst,rgba)
assert np.array_equal(read(dst,require_alpha=True),cv2.cvtColor(raw,cv2.COLOR_BGR2RGB))
assert w.check() and w.report()['rows'][190]['mist']==[0,.5]
ref=read(framefile(args.out,190))
put(dst,raw)
assert w.check() and 'mist' not in w.report()['rows'][190]
other=read(framefile(args.out,190))
# Lens softness and the bloom kernel can extend a few pixels into the other half.
d=cv2.absdiff(ref,other);errors=[d[:,:WIDTH//4].mean(),d[:,3*WIDTH//4:].mean()]
print('Mean absolute RGB8 difference in near and far quarters',errors)
assert errors[1]>.1 and errors[0]<.05
print('PASS native half EXR, read, air composite, depth and RGB fallback')
