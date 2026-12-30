"""which strips stand where around the lens during the passage: draws the strips as CAM sees them, no Blender"""
import numpy as np, cv2, sys; sys.path.insert(0,'core'); import arrow as A, cam, path
z=np.load('work/ARROW/centre.npz'); x=z['x']; ps=z['ps']; K1=int(z['K1']); ims=[]; pass
for f in (608,616,624,630,636,642,647,652,657):
    p=min(max((1+A.FOE_K)*(path.tip(f)[0]-64.),0),ps[-1]); J=min(np.searchsorted(ps,p),len(ps)-1); im=np.full((270,480,3),225,'u1'); T=np.array(A.foe_tip(f)); e=cam.at(f); C=np.array(e['loc']); r,u,d=map(np.array,(e['right'],e['up'],e['dir'])); k=e['lens']/36*480
    def pr(P): q=P-C; w=q@d; return np.stack([240+k*(q@r)/np.maximum(w,1e-3),135-k*(q@u)/np.maximum(w,1e-3)],-1),w
    def line(P,c,rad):
        s,w=pr(P)
        for i in range(len(s)-1):
            if w[i]>.01 and w[i+1]>.01 and np.abs(s[i:i+2]).max()<3000: cv2.line(im,tuple(int(a) for a in s[i]),tuple(int(a) for a in s[i+1]),c,max(1,int(2*rad*k/w[i])),cv2.LINE_AA)
    order=np.argsort([-np.linalg.norm(x[J,q].mean(0)+T-C) for q in range(x.shape[1])]); 
    line(np.array([A.point(f,s) for s in np.linspace(.08,1,60)]),(30,30,60),.0043); line(np.array([A.point(f,s) for s in np.linspace(0,.08,20)]),(160,140,130),.009);
    for q in order: line(x[J,q]+T,(70,120,180) if q<K1 else (110,170,215),6e-4)
    cv2.putText(im,f"{f} p={p:.2f}",(5,15),0,.45,(0,0,0),1); ims.append(im)
cv2.imwrite('stills/ARROW/simcam.png',np.vstack([np.hstack(ims[i:i+3]) for i in (0,3,6)]))
