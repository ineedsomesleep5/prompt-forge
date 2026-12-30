"""panoramas (work/ARROW/env?.exr, from mirror.py) -> publish/tex/ARROW/env_?.exr: small, slightly soft, highlights capped.  A missing one gets the numpy stand-in"""
import sys, os; sys.path.insert(0, 'work/ARROW'); os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np, cv2, OpenEXR, steelnp as S
for k in 'abcd':      # d = stand-in on purpose: the approved last shot was graded with it
    E = S.env('env' + k)[..., ::-1]; E = cv2.resize(E, (1024, 512), interpolation=cv2.INTER_AREA).astype('f2'); p = f'publish/tex/ARROW/env_{k}.exr'
    with OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": np.ascontiguousarray(E)}) as f: f.write(p + '.tmp')
    os.replace(p + '.tmp', p); print(p, 'real' if os.path.exists(f'work/ARROW/pan{k}.exr') else 'STAND-IN', E.mean((0, 1)), E.max())
