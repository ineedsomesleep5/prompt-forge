"""twk.py dir f0 f1 out.png : does a crop twinkle? Neighbouring frames, camera move taken out, on a fast stand-in tone curve; lists the biggest soft jumps and shows frames plus an 8 times amplified difference"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"; sys.path.insert(0,"{{FOLDER}}/common"); import cv2,numpy as np,power
E=power.exposure_curve(); d,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; G=[]; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); R=[]
for f in range(a,b+1):
    p=f"{d}/base_f{f:04d}.exr"; p=p if os.path.exists(p) else f"{d}/f{f:04d}.exr"; l=cv2.imread(p,-1)[...,:3].astype(np.float32); l=np.maximum(l,0)*2**float(E[f-1]); t=l/(l+.6)*1.15; G.append((f,255*np.clip(t,0,1)))
for (f,g),(e,h) in zip(G,G[1:]):
    y0,y1=[(q@np.array([.0722,.7152,.2126],np.float32)) for q in (g,h)]; fl=dis.calc(y1.astype(np.uint8),y0.astype(np.uint8),None); H,W=y0.shape; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); D=y1-cv2.remap(y0,X+fl[...,0],Y+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for s in (3,): S=cv2.GaussianBlur(D,(0,0),s); i=np.unravel_index(np.abs(S[8:-8,8:-8]).argmax(),S[8:-8,8:-8].shape); print(f"f{e}: soft jump max {S[8:-8,8:-8][i]:.0f} at y{i[0]+8} x{i[1]+8}, p99.9 {np.percentile(np.abs(S),99.9):.1f}, rms {S.std():.2f}")
    R.append(np.hstack([h,np.repeat(np.clip(128+8*S,0,255)[...,None],3,2)]))
cv2.imwrite(o,np.vstack(R[-2:]).astype(np.uint8))
