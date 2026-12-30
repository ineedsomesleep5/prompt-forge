"""shake.py FILE  what the buffeting does in the picture (1920 px), and whether it repeats"""
import json,sys,numpy as np
F=json.load(open(sys.argv[1]))['f']; Q=np.array([e['quat'] for e in F]); L=np.array([e['lens'] for e in F]); P=np.array([e['loc'] for e in F])
w,x,y,z=Q.T; D=-np.stack([2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)],1); yaw=np.unwrap(np.arctan2(D[:,1],D[:,0])); pit=np.arcsin(D[:,2])
def hp(v,s=5): k=np.exp(-.5*(np.arange(-20,21)/s)**2); k/=k.sum(); return v-np.convolve(np.pad(v,20,mode='edge'),k,'valid')
px=L/36*1920; a=hp(yaw)*px; b=hp(pit)*px
for n,(p,q) in dict(start=(1,90),B2=(130,168),B3=(170,312),B4=(313,432),banner=(470,494),B6=(520,580),split=(600,655),B7=(690,745),eye=(790,846)).items(): print(f"{n:7s} rms px yaw {a[p:q].std():.1f} pitch {b[p:q].std():.1f} max {max(abs(a[p:q]).max(),abs(b[p:q]).max()):.1f}")
v=b[170:470]; v=(v-v.mean())/v.std(); c=np.correlate(v,v,'full')[len(v)-1:]/len(v); k=8+np.argmax(c[8:150]); print('strongest repeat: after',k,'frames, correlation',round(float(c[k]),2))
