"""fstrip.py out.png cols width f..."""
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for f in map(int,sys.argv[4:]):
    i=cv2.imread(f'render/graded/{f:04d}.png')
    if i is None: continue
    print(f,i.mean().round(2),end=' | '); T.append(cv2.putText(cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA),str(f),(8,w*9//16-10),0,.6,(255,255,255),1))
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]))
