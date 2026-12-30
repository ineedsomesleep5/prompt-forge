import sys; sys.path[:0]=["post","core"]; import haze,numpy as np,cv2
K=haze.cams(); L=dict(RAKE_mid=(117,0,9),RAKE_left=(117,23,9),RAKE_right=(117,-23,9),GREAT=(154,5,34),BANNER=(52,0,1.2),CART=(48.2,3.1,1.2),STAKES=(49.5,-3.4,.9),MEL2=(41.5,-8,1),FAR3=(92,13,1.4),FAR4=(97,-11,1.5))
T=[]
for f in (403,412,415,421,424,427,430):
    c=K[f]; o=np.array(c["loc"]); M=haze.rot(c["quat"]); g=-.12; out=[]
    def px(p):
        q=M.T@(np.array(p)-o); s=c["lens"]/36*960/-q[2]; return 480+q[0]*s, 270-q[1]*s
    for n,(x,y,z) in L.items():
        if x<o[0]+.5: continue
        t=(o[2]-g)/((o[2]-g)+(z-g)); p=o+(np.array([x,y,g])-np.array([o[0],o[1],g]))*t; p[2]=g; u,v=px(p); out.append(f"{n}=({u:.0f},{v:.0f}) x{p[0]:.0f}")
    print(f,"cam",o.round(1),*out)
