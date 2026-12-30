import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
fr=[1]+list(range(24,846,24))+[846]
def one(f):
    i=cv2.imread(f"render/graded/{f:04d}.png"); g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32); e=cv2.blur(np.abs(g-cv2.GaussianBlur(g,(0,0),3)),(481,271)); e=e[140:-140,245:-245]; y,x=np.unravel_index(e.argmax(),e.shape); t=lambda q:cv2.putText(q.copy(),str(f),(6,262),0,.6,(255,255,255),1,cv2.LINE_AA)
    mn=cv2.imread(f"render/graded/{f:04d}.png",-1).min(-1)/257; return t(cv2.resize(i,(480,270),interpolation=cv2.INTER_AREA)),t(i[y+5:y+275,x+5:x+485])
with ThreadPoolExecutor(6) as P: R=list(P.map(one,fr))
for k,n in ((0,"full"),(1,"crop")):
    T=[r[k] for r in R]
    while len(T)%4: T.append(T[0]*0)
    cv2.imwrite(f"tmp/LOOK/final_{n}.png",np.vstack([np.hstack(T[j:j+4]) for j in range(0,len(T),4)]))
for f in (376,379,385,387,424,480,481,484,769,827):
    a=cv2.imread(f"render/graded/{f:04d}.png",-1)/257; print(f,"min channel >=246: %.2f %%"%((a.min(-1)>=246).mean()*100), end=" | ")
