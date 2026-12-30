"""stack.py out.jpg width img...  : full-width pictures below each other, two per row"""
import sys, cv2, numpy as np
w=int(sys.argv[2]); I=[cv2.imread(f) for f in sys.argv[3:]]; I=[cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA) for i in I if i is not None]
h=max(i.shape[0] for i in I); I=[np.vstack([i,np.zeros((h-i.shape[0],w,3),np.uint8)]) for i in I]
if len(I)%2 and len(I)>1: I.append(np.zeros_like(I[0]))
R=[np.hstack(I[k:k+2]) if len(I)>1 else I[k] for k in range(0,len(I),2)]; cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
