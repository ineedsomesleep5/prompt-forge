"""do the slats move smoothly?  numbers per film frame + contact sheet of f624-655 as CAM sees them (CPU only)"""
import sys, numpy as np, cv2; sys.path.insert(0,'core'); import arrow as A, cam, path
z=np.load('work/ARROW/centre.npz'); x=z['x'].astype('f8'); ps=z['ps']; K1=int(z['K1']); F=np.arange(603,662)
def at(f):
    p=np.clip((1+A.FOE_K)*(path.tip(f)[0]-64.),0,ps[-2]); j=min(max(np.searchsorted(ps,p)-1,0),len(ps)-2); t=(p-ps[j])/(ps[j+1]-ps[j]); return x[j]*(1-t)+x[j+1]*t
X=np.stack([at(f) for f in F]); v=np.linalg.norm(np.diff(X,axis=0),axis=-1).max(-1)*1e3          # mm per frame, fastest node of each slat
a=np.linalg.norm(np.diff(X,2,axis=0),axis=-1).max(-1)*1e3
for i in range(0,len(F)-2,3): print(F[i],'fastest %.0f mm/f (slat %d)  jerk %.0f mm (slat %d)'%(v[i].max(),v[i].argmax(),a[i].max(),a[i].argmax()))
L=np.linalg.norm(np.diff(x,axis=2),axis=-1); print('stretch: 99.9%% %.2f max %.2f'%(np.percentile(L,99.9)/np.median(L[0]),L.max()/np.median(L[0])))
