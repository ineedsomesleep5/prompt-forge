"""Final 1:1 crops and local peak over the full moving moon patch."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
name=sys.argv[1]
path=ROOT/'frames/adjust'/name
orig=path/'previous' if (path/'committed.json').is_file() else ROOT/'frames/final'
samples=[]
for f in range(97,111):
    crops=[];peaks=[]
    for j,folder in enumerate((orig,path/'graded')):
        im=read(framefile(folder,f))[920:1076,90:554]
        y=cv2.transform(im.astype('float32'),np.float32([[.2126,.7152,.0722]]))
        peak=round(float(cv2.blur(y,(20,20)).max()))
        peaks.append(peak)
        if f in [98,101,107]:
            banner=np.full((27,im.shape[1],3),17,np.uint8)
            cv2.putText(banner,f'f{f:04d}   '+['Original','Filtered'][j]+f'   1:1    peak {peak}',(9,19),cv2.FONT_HERSHEY_DUPLEX,.49,(220,220,220),1,cv2.LINE_AA)
            crops.append(np.vstack((banner,im)))
    print(f,peaks)
    if crops:samples.append(np.vstack(crops))
png(path/'compare.png',np.hstack(samples))
