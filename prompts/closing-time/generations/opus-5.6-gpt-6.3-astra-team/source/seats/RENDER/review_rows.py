"""Review complete consecutive images around flagged transitions. Downscaled review only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
src=local(sys.argv[1]);out=local(sys.argv[2]);w,h=384,216
rows=[]
for center in map(int,sys.argv[3:]):
    cells=[]
    for n in (center-1,center,center+1):
        g=read(framefile(src,n))
        tile=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA)
        cv2.putText(tile,str(n),(9,21),cv2.FONT_HERSHEY_DUPLEX,.55,(240,240,240),1,cv2.LINE_AA)
        cells.append(tile)
    rows.append(np.hstack(cells))
png(out,np.vstack(rows))
