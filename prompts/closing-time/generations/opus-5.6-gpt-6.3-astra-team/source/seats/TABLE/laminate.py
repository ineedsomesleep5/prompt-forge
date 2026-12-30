"""Laminate print for the hero tabletop (runs alone, beside dust_maps.py)."""
import numpy as np, os, cv2
from scipy.ndimage import gaussian_filter
H=os.path.dirname(os.path.abspath(__file__)); N=3040; PX=4.0; O=H+"/tex/"
# laminate: 1991 confetti print. warm grey-white with small mauve and teal shapes and a fine linen grain
import sys
hero=len(sys.argv)>1; r=np.random.default_rng(91); sc=2; im=np.full((N,N,3),(0x5E,0x5A,0x36) if hero else (0xCB,0xD6,0xDB),np.uint8)
cols=[(0x9C,0x9E,0x5C),(0xA6,0x88,0xB2),(0xB4,0xB9,0xBC),(0x86,0xA4,0xC4)]; pts=[]
if hero: cols=[(0x88,0x90,0x94),(0x82,0x7C,0x8C),(0x80,0x80,0x62),(0x78,0x88,0x92)]      # aged: the print has gone the colour of the dust
while len(pts)<(750 if hero else 1500):
    p=r.uniform(0,N,2)
    if all((p[0]-q[0])**2+(p[1]-q[1])**2>(13*PX)**2 for q in pts[-1500:]): pts.append(p)
    if r.random()<.0004: break
for p in pts:
    k=r.integers(0,4); a=r.uniform(0,6.28); L=r.uniform(3,5.5)*PX*(.667 if hero else 1); k=1 if hero and k==0 else k; co=cols[r.choice(4,p=[.3,.3,.25,.15])]; d=np.array([np.cos(a),np.sin(a)]); e=np.array([-d[1],d[0]])
    if k==0: cv2.fillPoly(im,[np.array([p+d*L*.55,p-d*L*.35+e*L*.5,p-d*L*.35-e*L*.5]).astype(np.int32)],co,cv2.LINE_AA)
    elif k==1: cv2.line(im,(p-d*L*.6).astype(int).tolist(),(p+d*L*.6).astype(int).tolist(),co,int((.8 if hero else 1.1)*PX),cv2.LINE_AA)
    elif k==2:
        q=np.array([p+d*(t-.5)*L*2+e*np.sin(t*9.4)*L*.28 for t in np.linspace(0,1,24)]); cv2.polylines(im,[q.astype(np.int32)],False,co,int((.75 if hero else .9)*PX),cv2.LINE_AA)
    else: cv2.circle(im,p.astype(int).tolist(),int(L*.22),co,-1,cv2.LINE_AA)
f=im.astype(np.float32); w=gaussian_filter(r.standard_normal((N,N)).astype(np.float32),(0.6,6))+gaussian_filter(r.standard_normal((N,N)).astype(np.float32),(6,0.6)); f*=(1+.010*w/w.std())[...,None]
for i in range(500):   # knife and tray scratches
    p=r.uniform(0,N,2); a=r.normal(.4,.8); L=r.exponential(26)*PX; cv2.line(f,p.astype(int).tolist(),(p+L*np.array([np.cos(a),np.sin(a)])).astype(int).tolist(),tuple(float(v) for v in f[int(p[1])%N,int(p[0])%N]*r.uniform(.86,.97)),1,cv2.LINE_AA)
cv2.imwrite(O+('laminate_hero.jpg' if hero else 'laminate.jpg'),np.clip(f,0,255).astype(np.uint8)[::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
