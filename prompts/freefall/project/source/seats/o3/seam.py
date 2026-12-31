"""Do the pieces stand in the same place in two bakes at the seams? python seam.py <rootA> <rootB> frame ..."""
import sys, os, subprocess, json, numpy as np
if sys.argv[1]=='dump':
    R,out,fs=sys.argv[2],sys.argv[3],[float(x) for x in sys.argv[4:]]; sys.path[:0]=[R+'/seats/o2',R+'/common']
    import motion, freefall_common as fc
    c=np.load(R+'/seats/o1/camera.npz'); o={}
    for f in fs:
        p,q,s=[np.array(x) for x in motion.state(float(fc.phys(f)))[:3]]; i=int(np.argmin(abs(c['frame']-f))); X=(p-c['pos'][i])@c['rot'][i]; d=-X[:,2]; o[f'p{f:g}']=p; o[f'q{f:g}']=q; o[f's{f:g}']=s; o[f'd{f:g}']=d; o[f'xy{f:g}']=np.stack([X[:,0],-X[:,1]],1)/np.maximum(d,.02)[:,None]*c['lens'][i]/36*1920+[960,540]
    np.savez(out,**o); sys.exit()
A,B=sys.argv[1:3]; fs=sys.argv[3:]; H=os.path.dirname(os.path.abspath(__file__))
P=[subprocess.Popen([sys.executable,__file__,'dump',os.path.abspath(r),H+f'/stage/seam{k}.npz',*fs]) for k,r in enumerate((A,B))]; [p.wait() for p in P]
a,b=(np.load(H+f'/stage/seam{k}.npz') for k in (0,1)); z=np.load(H+'/../../layout/pieces.npz'); KJ=json.load(open(H+'/../../layout/kinds.json')); nm=np.array([k['name'] for k in KJ])[z['kind']]
for f in fs:
    f=f'{float(f):g}'; on=(a['d'+f]>.1)&(a['s'+f]>0)&(abs(a['xy'+f]-[960,540])<[1000,580]).all(1); mm=1000*np.linalg.norm(a['p'+f]-b['p'+f],axis=1); px=np.linalg.norm(a['xy'+f]-b['xy'+f],axis=1); I=np.flatnonzero(on); t=I[np.argsort(-px[I])[:4]]
    print(f'SEAM f{f}: in picture {on.sum()} | median {np.median(mm[on]):.2f} mm | moved more than 2 px at 1080p: {(px[on]>2).sum()}, more than 10 px: {(px[on]>10).sum()} | worst',[(str(nm[i]),int(i),f'{px[i]:.0f} px',f'{mm[i]:.0f} mm',f'{a["d"+f][i]:.2f} m away') for i in t])
