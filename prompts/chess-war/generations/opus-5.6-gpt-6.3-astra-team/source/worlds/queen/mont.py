import cv2,sys,numpy as np
# mont.py out.png cols height files...
o,c,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[cv2.imread(f) for f in sys.argv[4:]]; I=[cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA) for i in I if i is not None]
w=max(i.shape[1] for i in I); I=[cv2.copyMakeBorder(i,0,0,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in I]
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
