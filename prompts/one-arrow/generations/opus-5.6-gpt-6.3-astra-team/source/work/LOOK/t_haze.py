import sys,time,importlib.util; sys.path.insert(0,"post"); import grade, haze, cv2, numpy as np
sys.path.insert(1,"work/LOOK"); import haze_unmix1 as h1; h1.ROOT=haze.ROOT
key=sys.argv[1]; T={"817":("stills/CAM/rc_exr/F_0817.exr",817,(0,0,.6,.6),{}),"393":("stills/CAM/rc_exr/F_0393.exr",393,(.3,0,1,.7),{}),"200":("stills/LOOK/F_hq_0200.exr",200,(.35,.05,.75,.45),{"haze_vis":72,"haze_low":11,"haze_fire":.22}),"763":("stills/CAM/rc_exr/F_0789.exr",789,(0,0,.6,.6),{})}[key]
a,m=grade.read(T[0]); o=[]
for name,mod,mm in (("mist only",haze,m[...,0]),("first fix",h1,m),("new",haze,m)):
    grade.haze=mod; t=time.time(); i=grade.grade(a.copy(),mm.copy(),T[1],{**T[3],"grain":0,"crisp":.75}); t=time.time()-t; H,W=i.shape[:2]; b=T[2]; c=i[int(b[1]*H):int(b[3]*H),int(b[0]*W):int(b[2]*W)]; print(key,name,round(t,2)); o.append(cv2.resize(c,(640,int(640*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA if c.shape[1]>640 else cv2.INTER_CUBIC))
cv2.imwrite(f"tmp/LOOK/th{key}.png",np.hstack(o))
