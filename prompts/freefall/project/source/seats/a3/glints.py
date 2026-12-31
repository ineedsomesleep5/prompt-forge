"""Flag patches that brighten or darken on just one frame, for manual review.
Use both neighbours and allow for optical flow uncertainty around narrow glass edges.
"""
import argparse
from a3io import *
from collections import deque

Y,X=np.mgrid[:360,:640].astype('f')
def project(current,other):
    flow=cv2.calcOpticalFlowFarneback(current,other,None,.5,4,19,3,5,1.1,0)
    m=X+flow[...,0]
    n=Y+flow[...,1]
    p=cv2.remap(other,m,n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    # Both the unwarped and estimated positions are possible near disocclusions.
    high=cv2.dilate(np.maximum(other,p),None).astype('f')
    low=cv2.erode(np.minimum(other,p),None).astype('f')
    valid=(m>2)&(m<637)&(n>2)&(n<357)
    return high,low,valid

def check(l,c,r,f):
    h1,b1,m1=project(c,l)
    h2,b2,m2=project(c,r)
    delta=(np.maximum(0,c-np.maximum(h1,h2))-np.maximum(0,np.minimum(b1,b2)-c))*(m1&m2)
    peak=cv2.boxFilter(delta,-1,(21,21))
    peak[:11]=peak[-11:]=0
    peak[:,:11]=peak[:,-11:]=0
    y,x=np.unravel_index(np.abs(peak).argmax(),peak.shape)
    return dict(frame=f,xy=[int(x*3),int(y*3)],local=round(float(peak[y,x]),2),
                affected_pct=round(100*float(np.mean(abs(delta)>35)),3),
                mean=round(float(c.mean()),2),luma_spike=round(float(c.mean()-(l.mean()+r.mean())*.5),3))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('range')
    p.add_argument('report',type=local)
    args=p.parse_args()
    ids=frames(args.range)
    if ids!=list(range(min(ids),max(ids)+1)):raise ValueError('Use a continuous range')
    history=deque(maxlen=3)
    results=[]
    for f in ids:
        im=cv2.imread(str(FINISHED/f'{f:04d}.png'),cv2.IMREAD_GRAYSCALE)
        if im is None or im.shape!=(1080,1920):raise ValueError(f'Bad picture {f}')
        history.append(cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA))
        if len(history)==3:results.append(check(*history,f-1))
    save_json(args.report,results)
    for key in ['local','affected_pct','luma_spike']:
        print(key,[(r['frame'],r[key],r['xy']) for r in sorted(results,key=lambda r:-abs(r[key]))[:5]])