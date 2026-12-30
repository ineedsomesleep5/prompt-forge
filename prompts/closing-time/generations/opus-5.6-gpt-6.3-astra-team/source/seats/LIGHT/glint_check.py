"""glint_check.py first last dir.. : frame to frame jumps in the moonlit patch, on a fast stand-in for the final tone curve (no grain)"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"; sys.path.insert(0,"{{FOLDER}}/common"); import cv2,numpy as np,power
E=power.exposure_curve(); a,b=int(sys.argv[1]),int(sys.argv[2])
for d in sys.argv[3:]:
    C=[];F=[]
    for f in range(a,b+1):
        p=f"{d}/f{f:04d}.exr"
        if os.path.exists(p): l=cv2.imread(p,-1)[600:1060,20:430,:3]@np.array([.0722,.7152,.2126],np.float32)*2**float(E[f-1]); C.append(cv2.GaussianBlur(255*np.clip(l/(l+.6)*1.15,0,1),(0,0),6)); F.append(f)
    dd=np.array([np.abs(C[i+1]-C[i]).max() if F[i+1]==F[i]+1 else 0 for i in range(len(C)-1)]); o=np.argsort(dd)[::-1][:6]; print(d,"n",len(F),"largest slow change: median %.0f p90 %.0f max %.0f"%(np.median(dd),np.percentile(dd,90),dd.max()),"worst",[(F[i+1],round(float(dd[i]))) for i in o],"| brightest %.0f..%.0f"%(min(c.max() for c in C),max(c.max() for c in C)),flush=True)
