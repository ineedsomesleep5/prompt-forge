"""Measure raw EXR brightness change and display luma separately at mapped points."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
size=(960,540)
x,y=np.meshgrid(np.arange(960,dtype=np.float32),np.arange(540,dtype=np.float32))
def prep(rgb):
    y=cv2.transform(rgb,np.float32([[.2126,.7152,.0722]]))
    return cv2.GaussianBlur(cv2.resize(y,size,interpolation=cv2.INTER_AREA),(0,0),2)
alt='--alt' in sys.argv
for band in (s for s in sys.argv[1:] if s!='--alt'):
    prev=None
    for f in frange(band):
        use=alt and 865<=f<=867
        final=local('board/render_tests/joins/F_tail' if use else 'frames/final')
        source=local('bench/candidate/F_handles/raw' if use else 'frames/raw')
        curr=prep(read(framefile(final,f)).astype(np.float32));raw=prep(read(framefile(source,f,'exr')))
        u=curr.astype(np.uint8)
        if prev is not None:
            flowmap=flow.calc(u,pg,None);flowmap[:,:,0]+=x;flowmap[:,:,1]+=y
            mapped=cv2.remap(prev,flowmap,None,cv2.INTER_LINEAR)
            prior=cv2.remap(praw,flowmap,None,cv2.INTER_LINEAR)
            valid=(mapped>35)&(mapped<200)&(abs(mapped-curr)<8)&(prior>.0001)&(raw>.0001)
            a=np.median((raw[valid]/prior[valid]-1)*100)
            b=np.median((curr[valid]-mapped[valid]))
            c=np.percentile((raw[valid]/prior[valid]-1)*100,[25,75])
            print('f',f,'direct main EXR %',round(float(a),3),'IQR',np.round(c,2),'display codes',round(float(b),3))
        prev,praw,pg=curr,raw,u
