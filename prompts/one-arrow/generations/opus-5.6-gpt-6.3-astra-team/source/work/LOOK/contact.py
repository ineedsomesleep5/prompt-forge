"""python work/LOOK/contact.py dir out.png f0 f1 n cols [width] : contact sheet of graded pictures"""
import sys,cv2,numpy as np,glob,re
d,o,a,b,n,c=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); W=int(sys.argv[7]) if len(sys.argv)>7 else 480
F={int(re.findall(r"\d+",p)[-1]):p for p in glob.glob(d+"/*.png")}; k=sorted(f for f in F if a<=f<=b); T=[]
for f in dict.fromkeys(min(k,key=lambda q:abs(q-x)) for x in np.linspace(a,b,n)):
    i=cv2.resize(cv2.imread(F[f]),(W,W*9//16),interpolation=cv2.INTER_AREA); T.append(cv2.putText(i,str(f),(6,W*9//16-8),0,.55,(255,255,255),1,cv2.LINE_AA))
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[q:q+c]) for q in range(0,len(T),c)]))
