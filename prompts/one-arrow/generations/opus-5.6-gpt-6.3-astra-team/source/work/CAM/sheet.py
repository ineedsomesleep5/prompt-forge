import sys,glob,cv2,numpy as np
# sheet.py OUT W COLS files...
out,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for a in sys.argv[4:]:
    for p in sorted(glob.glob(a)) if '*' in a else [a]:
        i=cv2.imread(p)
        if i is None: continue
        i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,p.replace('\\','/').split('/')[-1].split('.')[0][-6:],(6,18),0,.5,(0,0,0),3); cv2.putText(i,p.replace('\\','/').split('/')[-1].split('.')[0][-6:],(6,18),0,.5,(255,255,255),1); T.append(i)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]))
