import cv2,numpy as np
"""grain in the smoothest 64x64 patches: sigma, neighbour-pixel correlation (fineness), correlation with the next frame (swimming), mask blacks"""
for a in (20,90,240,330,445,460,520,600,680,730,775,800,820,840):
    Y=[cv2.imread(f"render/graded/{f:04d}.png",-1).astype(np.float32)@np.float32([.0722,.7152,.2126])/257 for f in (a,a+1)]; H=[y-cv2.GaussianBlur(y,(0,0),2.) for y in Y]; low=[cv2.GaussianBlur(y,(0,0),2.) for y in Y]
    P=[(float(np.ptp(low[0][y:y+64,x:x+64])),y,x) for y in range(0,1016,64) for x in range(0,1856,64)]; P=sorted(P)[:8]; s=[];h=[];t=[]; L=[]
    for _,y,x in P: p=H[0][y:y+64,x:x+64]; q=H[1][y:y+64,x:x+64]; s.append(p.std()); h.append(np.corrcoef(p[:,1:].ravel(),p[:,:-1].ravel())[0,1]); t.append(max(abs(np.corrcoef(p[4:-4,4:-4].ravel(),q[4+j:60+j,4+i:60+i].ravel())[0,1]) for i in (-4,-2,-1,0,1,2,4) for j in (-2,0,2))); L.append(low[0][y:y+64,x:x+64].mean())
    print(f"f{a} level {np.mean(L):5.1f} grain {np.mean(s):.2f} fine {np.mean(h):+.2f} same in next frame {np.mean(t):.3f} (chance about .04)")
i=cv2.imread("render/graded/0385.png",-1); print("max value of the flash frame", i.max()/257)
