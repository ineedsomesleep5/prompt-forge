import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=[int(x) for x in sys.argv[4:]]; h=w*9//16
def g(f):
    i=cv2.imread(f'render/graded/{f:04d}.png',-1); i=(i[...,:3]/257 if i.dtype==np.uint16 else i[...,:3]).astype('uint8'); i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,str(f),(6,h-8),0,.6,(0,255,255),2); return i
with ThreadPoolExecutor(8) as e: I=list(e.map(g,fs))
while len(I)%cols: I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),[1,90])
