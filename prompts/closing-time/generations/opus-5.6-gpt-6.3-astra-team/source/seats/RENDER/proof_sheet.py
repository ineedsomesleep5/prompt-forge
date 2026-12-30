"""Director's proofs. Only a review sheet; source PNGs unchanged."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
name=sys.argv[1]
folder=local('board/lock/'+name);dest=local('board/render_tests/'+name)
dest.mkdir(parents=True,exist_ok=True)
files=sorted(folder.glob('f????.png'))
maxwidth=480;thumbs=[]
for p in files:
    im=read(p)
    assert im.shape==(HEIGHT,WIDTH,3)
    t=cv2.resize(im,(maxwidth,maxwidth*9//16),interpolation=cv2.INTER_AREA)
    cv2.putText(t,p.stem,(10,23),cv2.FONT_HERSHEY_SIMPLEX,.52,(14,18,20),3,cv2.LINE_AA)
    cv2.putText(t,p.stem,(10,23),cv2.FONT_HERSHEY_SIMPLEX,.52,(247,247,247),1,cv2.LINE_AA)
    thumbs.append(t)
if len(thumbs)%2:thumbs.append(np.zeros_like(t))
png(dest/'proofs.png',np.vstack([np.hstack(thumbs[i:i+2]) for i in range(0,len(thumbs),2)]))
