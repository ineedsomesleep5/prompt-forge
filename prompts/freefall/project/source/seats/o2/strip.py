import cv2,numpy as np,sys
t=sys.argv[1]; fs=[int(a) for a in sys.argv[2:]]; im=[cv2.imread('look/%s_%04d.png'%(t,f)) for f in fs]; h=[]
for i,f in zip(im,fs): cv2.putText(i,str(f),(12,30),0,.8,(255,255,255),2)
c=2 if len(im)<=4 else 3
while len(im)%c: im.append(np.zeros_like(im[0]))
cv2.imwrite('look/%s.png'%t,np.vstack([np.hstack(im[i:i+c]) for i in range(0,len(im),c)])); cv2.imwrite('look/%s_160.png'%t,cv2.resize(np.hstack([cv2.resize(i,(160,90),interpolation=cv2.INTER_AREA) for i in im[:len(fs)]]),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
