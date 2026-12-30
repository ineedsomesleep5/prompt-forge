"""Director-approved smoothstep linear main-pass exposure trim, before haze and grading.
Render files stay intact. Output scene-linear float intermediates to a separate working path.
"""
from imaging import *
import argparse
def gains(last,target):
    return {f:1+(target-1)*(3*t*t-2*t*t*t) for f,t in zip(range(last-23,last+1),np.linspace(0.,1.,24))}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('dest');p.add_argument('last',type=int,choices=(576,864,867));p.add_argument('target',type=float);p.add_argument('--available',action='store_true')
    a=p.parse_args();src=ROOT/'frames'/'raw';out=local(a.dest)
    assert out.is_relative_to(ROOT/'bench') and not out.exists()
    if a.last==576:assert a.target==.977
    else:assert .95<a.target<1.05
    out.mkdir(parents=True)
    levels=gains(a.last,a.target);done=[]
    for f,x in levels.items():
        path=framefile(src,f,'exr')
        if not path.exists() and a.available:continue
        raw=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
        assert raw.shape==(1080,1920,4) and raw.dtype==np.float32 and np.isfinite(raw).all()
        raw[...,:3]*=np.float32(x)
        ok,buf=cv2.imencode('.exr',raw,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_FLOAT,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_ZIP])
        if not ok:raise RuntimeError(f)
        write(framefile(out,f,'exr'),buf.tobytes());done.append(f)
    jsonfile(out/'ramp.json',dict(last=a.last,target=a.target,levels=levels,done=spans(done),created=utc()))
    print('TRIM',spans(done),'last',a.target)
if __name__=='__main__':main()
