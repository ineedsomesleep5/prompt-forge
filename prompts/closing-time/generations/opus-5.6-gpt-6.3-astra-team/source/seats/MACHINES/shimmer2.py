"""Measure the graded opening's bright, out-of-focus patch. Never writes to the production folder."""
from pathlib import Path
import cv2,csv,sys,numpy as np
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
here=Path(__file__).resolve().parent
root=here.parents[1]
folder=here/'tests'/'review_v2master'
tag=sys.argv[1];assert tag.isalnum()
target=folder/('moon_'+tag+'.csv')
sequence=np.zeros((8*83,12*100,3),dtype=np.uint8)
with target.open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['f','mean','peak20','x','y','area_over_215','peak_at_xy','neck_hash','stamp'])
    import hashlib
    for f in range(1,97):
        path=root/'frames'/'final'/('f%04d.png'%f)
        img=cv2.imread(str(path))
        g=cv2.cvtColor(img[816:987,122:447],cv2.COLOR_BGR2GRAY)
        peak=cv2.blur(g,(20,20));_,v,_,(x,y)=cv2.minMaxLoc(peak)
        w.writerow([f,round(float(g.mean()),2),int(v),122+x,816+y,np.count_nonzero(g>215),int(g[y,x]),hashlib.sha256(img[:,640:,:].tobytes()).hexdigest(),path.stat().st_mtime_ns])
        i,j=divmod(f-1,12);i*=83;j*=100
        sequence[i:i+68,j:j+99]=cv2.resize(img[744:1044,70:510],(99,68),interpolation=cv2.INTER_AREA)
        cv2.putText(sequence,str(f),(j+2,i+79),cv2.FONT_HERSHEY_PLAIN,.77,(214,205,172),1,cv2.LINE_AA)
cv2.imwrite(str(folder/('moon_'+tag+'.png')),sequence)
def read(path):return list(csv.DictReader(path.open()))
for p in sorted(folder.glob('moon_*.csv')):
    r=read(p)
    arr=np.array([float(q['peak20']) for q in r])
    print(p.name,'max',(np.argmax(arr)+1,arr.max()),'max delta',abs(np.diff(arr)).max(),'median',np.median(abs(np.diff(arr))),'mean abs delta',round(np.mean(abs(np.diff(arr))),2),'over215',sum(int(q['area_over_215']) for q in r))
if tag!='before':
    a,b=read(folder/'moon_before.csv'),read(target)
    print('New timestamps',sum(i['stamp']!=j['stamp'] for i,j in zip(a,b)),'right side identical',sum(i['neck_hash']==j['neck_hash'] for i,j in zip(a,b)))
