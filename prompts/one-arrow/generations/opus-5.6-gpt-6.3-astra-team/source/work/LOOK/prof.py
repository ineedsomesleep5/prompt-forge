import sys,time; sys.path.insert(0,"post"); import grade,haze,steady,cv2,numpy as np,cProfile,pstats
from numba import set_num_threads
cv2.setNumThreads(2); set_num_threads(2); D="work/ASM/twin/R01+R07/R07/%04d.exr"
grade.job((D%602,"tmp/LOOK/hd/p.png",602,{},False,True))
for f in (603,604):
    t=time.time(); src=D%f; a=time.time(); N=grade.neighbours(src,2); b=time.time(); rgb,m,c=grade.frame_of(src); rgb=steady.steady(c,N); d=time.time(); o=grade.grade(rgb,m,f,{},False); e=time.time(); cv2.imwrite("tmp/LOOK/hd/p.png",o,[cv2.IMWRITE_PNG_COMPRESSION,2]); print(f,"neighbours(1 new read+prep)",round(b-a,2),"steady",round(d-b,2),"grade",round(e-d,2),"png",round(time.time()-e,2))
p=cProfile.Profile(); p.enable(); grade.grade(rgb,m,604,{},False); p.disable(); pstats.Stats(p).sort_stats("tottime").print_stats(14)
