"""contact sheet: python cs.py dir out.jpg cols [w]"""
import sys,cv2,numpy as np,glob,os
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 480; F=sorted(glob.glob(d+'/*.png')); I=[]
for f in F:
    i=cv2.imread(f); i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,os.path.basename(f)[-8:-4],(6,18),0,.5,(60,255,255),1,cv2.LINE_AA); I.append(i)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,92])
