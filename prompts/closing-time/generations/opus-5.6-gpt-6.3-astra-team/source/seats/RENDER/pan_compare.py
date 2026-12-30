"""Review a 64-sample pan against its 96-sample approved equivalent in the same final recipe."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
a=read(local('bench/fast64/grade/f0345.png'));b=read(local('board/lock/CD/f0345.png'))
d=cv2.absdiff(a,b);out=local('board/render_tests/pan')
print('RGB',float(d.mean()),np.percentile(d,[50,90,95,99,99.9,100]))
dif=cv2.absdiff(cv2.GaussianBlur(a,(0,0),3),cv2.GaussianBlur(b,(0,0),3))
print('Blur3',float(dif.mean()),np.percentile(dif,[50,90,95,99,99.9,100]))
print('Summary',summary(a)[0],summary(b)[0])
patches=[(855,50),(135,310),(1215,720),(460,645)]
rows=[np.hstack([im[y:y+230,x:x+510] for im in (a,b)]) for x,y in patches]
header=np.full((32,1020,3),24,dtype='uint8')
for i,n in enumerate((64,96)):cv2.putText(header,f'Frame 345      {n} samples', (i*510+7,22),cv2.FONT_HERSHEY_SIMPLEX,.52,(240,240,240),1,cv2.LINE_AA)
png(out/'pan_f345_native.png',np.vstack([header,*rows]))
png(out/'pan_f345.png',np.hstack([cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA) for im in (a,b)]))
