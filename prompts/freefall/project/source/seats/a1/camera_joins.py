"""Quantify motion across the review seams under the current and earlier camera."""
import numpy as np
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
versions=sys.argv[1:] or ['b6','b9','live']
def read(name):
    d=root if name=='live' else root/'frozen'/name
    z=np.load(d/'seats/o1/camera.npz')
    return {k:z[k][::4] for k in ('pos','rot','lens','frame','focus','fstop')}
def diff(A,B,i,j):
    distance=np.linalg.norm(A['pos'][i]-B['pos'][j])
    angle=np.rad2deg(np.arccos(np.clip((np.trace(A['rot'][i].T@B['rot'][j])-1)/2,-1.,1.)))
    focal=A['lens'][i]-B['lens'][j]
    return f'{distance:.3f}m {angle:.2f}deg {focal:+.2f}mm'
def rows(a,b):
    print('Camera motion. In each row the first two numbers are film frames.')
    print('The first group shows the old camera, then a stitch across different camera versions, then the new camera throughout.')
    for f in [165,171,336,337,500,610,611]:
        A,B=(a,b) if f in [165,171,500] else (b,a)
        print(f-1,f,'old',diff(a,a,f,f-1),'mixed',diff(B,A,f,f-1),'new',diff(b,b,f,f-1))
    print('Neighbour motion on the new camera')
    for f in [165,171,336,500,610]:
        print(f,'    '.join(diff(b,b,j,j-1) for j in range(f-2,f+3)))
a=read(versions[0])
for version in versions[1:]:
    b=read(version)
    print(versions[0],version)
    rows(a,b)

