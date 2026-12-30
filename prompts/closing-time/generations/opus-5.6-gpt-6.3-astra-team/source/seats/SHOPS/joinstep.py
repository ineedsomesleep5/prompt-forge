"""Even brightness step between neighbours: median ratio of matched pixels, in linear light, motion removed."""
import cv2,numpy as np,sys
cv2.setNumThreads(2); F='{{FOLDER}}/frames/final/f%04d.png'; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
x,y=np.meshgrid(np.arange(960,dtype=np.float32),np.arange(540,dtype=np.float32)); lin=lambda a:((a/255.+.055)/1.055)**2.4
for r in sys.argv[1:]:
    a,b=map(int,r.split('-')); L=None; out=[]
    for f in range(a,b+1):
        im=cv2.GaussianBlur(cv2.resize(cv2.imread(F%f),(960,540),interpolation=cv2.INTER_AREA),(0,0),2); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        if L:
            fl=dis.calc(g,L[1],None); X=x+fl[...,0]; Y=y+fl[...,1]; w=cv2.remap(L[0],X,Y,cv2.INTER_LINEAR); ok=(X>8)&(X<950)&(Y>8)&(Y<530)&(g>35)&(g<200)&(np.abs(im.astype(int)-w).max(2)<14)
            q=(lin(im.astype(np.float32)).mean(2)/lin(w.astype(np.float32)).mean(2))[ok]; out.append('%d>%d %+.2f%%'%(f-1,f,(np.median(q)-1)*100))
        L=(im,g)
    print(' | '.join(out))
