import numpy as np, cv2
d=np.load('work/ARCHER/bow.npz'); fr=[1,97,104,110,int(d['fexit'])+1,116,120,124,132,145,168]; im=np.full((620,170*len(fr),3),255,np.uint8)
for i,f in enumerate(fr):
    p=d['pos'][f]; q=lambda a:np.int32(np.c_[(a[:,0]+.2)*220+170*i*0,(2.95-a[:,1])*220+60]) + [170*i,0]
    cv2.polylines(im,[q(p[:72])],False,(0,0,0),3,16); cv2.polylines(im,[q(np.r_[p[:1],p[72:],p[71:72]])],False,(0,0,255),1,16); cv2.putText(im,str(f),(170*i+60,30),0,.7,(0,0,0),1)
cv2.imwrite('stills/ARCHER/bow_sim.png',im)
