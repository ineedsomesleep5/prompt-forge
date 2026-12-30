from pathlib import Path
import cv2, numpy as np, json
base=Path(__file__).resolve().parents[2]
out=base/'board/preview'
source={'review':base/'seats/CAMERA/out/v2lockframes','final':base/'frames/final'}
boxes={'cup':(154,213,48,13),'left':(75,174,58,39),'right':(261,183,48,47),'ring':(309,210,45,20)}
report={'boxes_at_480x270':boxes,'channel':'green'}
sheet=[]
for k,p in source.items():
    vals=[];strip=[]
    for f in (1438,1439,1440):
        a=cv2.imread(str(p/f'f{f:04d}.png'))
        ratio=a.shape[1]//480
        vals.append({key:round(float(a[y*ratio:(y+h)*ratio,x*ratio:(x+w)*ratio,1].mean()),3) for key,(x,y,w,h)in boxes.items()})
        strip.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA))
    report[k]=dict(zip(('1438','1439','1440'),vals))
    print(k,vals)
    sheet.append(np.hstack(strip))
    d=cv2.absdiff(strip[-1],strip[-2])
    sheet.append(np.hstack([strip[-2][140:260],strip[-1][140:260],cv2.convertScaleAbs(d,alpha=6)[140:260]]))
(out/'last_three.json').write_text(json.dumps(report,indent=2)+'\n')
cv2.imwrite(str(out/'last_three.png'),np.vstack(sheet))
