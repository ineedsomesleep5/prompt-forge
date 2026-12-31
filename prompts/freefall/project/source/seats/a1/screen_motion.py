"""Fast picture-space comparison of the dive against the scripted acceleration.

Call e.g. python seats/a1/screen_motion.py b2
Only requires the ordinary odd JPEG frames. Bright glints can move independently
of the parts, so use as an aid to watching the film, not a measure of gravity.
"""
from pathlib import Path
import csv,sys
import numpy as np
import cv2
cv2.setNumThreads(3)

def motion_of_pair(a,b):
    points=cv2.goodFeaturesToTrack(a,maxCorners=350,qualityLevel=.032,minDistance=9)
    if points is None:return
    q,exists,err=cv2.calcOpticalFlowPyrLK(a,b,points,None,winSize=(25,25),maxLevel=3)
    # Half the two-frame shift. Normalise the picture width for comparisons.
    speed=np.linalg.norm((q-points).reshape(-1,2),axis=1)*320./a.shape[1]
    mask=(exists[:,0]>0)&(err[:,0]<45.)
    if mask.sum()>=10:
        return np.percentile(speed[mask],[50,80])

def run(name):
    review=Path(__file__).resolve().parents[2]/'review'
    source=review/'o1'/name
    out=review/'a1'/name
    out.mkdir(exist_ok=True,parents=True)
    def read(n):
        im=cv2.imread(str(source/f'{n:04d}.jpg'),0)
        if im is None:raise FileNotFoundError(n)
        return im
    with (out/'image_motion.csv').open('w',newline='') as fd:
        writer=csv.writer(fd)
        writer.writerow(['start','end','tracked_pairs','median_px_per_frame_at_640','p80_px_per_frame_at_640'])
        for start,end in [(171,197),(199,225),(229,255),(235,249),(257,279),(287,311),(313,329)]:
            speeds=[]
            for j in range(start,end,2):
                v=motion_of_pair(read(j),read(j+2))
                if v is not None:speeds.append(v)
            if speeds:
                row=[start,end,len(speeds),*np.median(speeds,axis=0).round(2)]
                writer.writerow(row)
                print(*row)

if __name__=='__main__':run(sys.argv[1])

