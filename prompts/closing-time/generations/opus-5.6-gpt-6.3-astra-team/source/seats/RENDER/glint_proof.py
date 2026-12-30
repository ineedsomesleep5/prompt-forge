"""Untouched 1:1 crops before and after the local floor filter."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
name=sys.argv[1];fs=frange(sys.argv[2]);after=local('frames/adjust/glint_'+name+'/graded')
before=local('frames/final')
w=472
def row(folder,title):
    crops=[];lifts=[]
    for f in fs:
        im=read(framefile(folder,f))[695:1080,:w]
        y=cv2.transform(im,np.float32([[.2126,.7152,.0722]]))
        peak=int(cv2.blur(y,(20,20))[121:292,122:447].max());lifts.append(peak)
        txt=np.full((32,w,3),21,np.uint8)
        cv2.putText(txt,f'f{f:04d}     {title}     1:1',(11,22),cv2.FONT_HERSHEY_DUPLEX,.51,(233,233,233),1,cv2.LINE_AA)
        crops.append(np.vstack([txt,im]))
    print(title,lifts)
    return np.hstack(crops)
png(ROOT/'board'/'lock'/(name+'_fix.png'),np.vstack([row(before,'Original'),row(after,'Filtered')]))
