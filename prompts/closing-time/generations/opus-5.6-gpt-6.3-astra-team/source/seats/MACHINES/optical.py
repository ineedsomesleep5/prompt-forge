"""Re-measure ESC v5 using MIX's independent projected yellow edge phase estimator.
Uses current seat camera and the newly rendered source images. Does not write MIX output."""
import sys,json,csv
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'MIX'))
import motion as optics
import drive_chain as d
cam=json.loads((HERE.parents[1]/'common/camera.json').read_text(encoding='utf-8-sig'))
grid=optics.lattice()
rows=[]
for f in range(604,628):
    path=HERE/'tests/slip17'/f'f{f:04d}.png'
    if not path.exists():continue
    phi,n,q=optics.phase(optics.cv2.imread(str(path)),cam,f,grid)
    rows.append([f,phi,n,q])
mm=np.unwrap(np.array([x[1] for x in rows])*2*np.pi)*d.pitch*1000/(2*np.pi)
signal=dict(zip([r[0] for r in rows],mm-mm[[r[0] for r in rows].index(d.slip)]))
with (HERE/'tests/motion/rollback.csv').open('w',newline='') as file:
    w=csv.writer(file)
    w.writerow(['frame','edge delta relative f610 mm','treads','contrast','baked curve delta mm'])
    for f,phi,n,q in rows:
        w.writerow([f,round(signal[f],3),n,round(q,3),round(1000*(d.motion(f)-d.motion(d.slip)),3)])
print('Camera',cam['version'],'images',len(rows),'measured phase mm',[(f,round(float(s),2)) for f,s in signal.items()])
print('Retreat at first frame',float(-signal[d.slip+1]),'mm, trough',min(signal,key=signal.get))
