"""numpy preview: blade of frame f with a panorama in its flats.  args: png lon lat lat0 lonc latc zoom out [frame]  (degrees; lonc/latc = what the middle of the lower flat sees)"""
import sys, math, json, numpy as np, cv2; sys.path.insert(0,'core'); sys.path.insert(0,'work/ARROW'); import arrow as A, cam; import geo_np as G
png,out=sys.argv[1],sys.argv[7]; lon,lat,lat0,lc,bc,zoom=0,0,0,0,0,0
lon,lat,lat0=map(float,sys.argv[2].split(',')); lc,bc=map(float,sys.argv[3:5]); zu,zv=map(float,(sys.argv[5]+':'+sys.argv[5]).split(':')[:2]); f=float(sys.argv[6]); UA,UB=map(float,(sys.argv[8] if len(sys.argv)>8 else '0,0').split(',')); bul=.06
W_A=[(0,0),(.02,.55),(.06,1.75),(.12,3.4),(.22,5.9),(.36,8.8),(.5,11.0),(.62,12.35),(.72,12.95),(.79,12.7),(.855,11.2),(.91,8.2),(.955,5.3),(1,3.9)]; H_A=[(0,0),(.02,.32),(.06,.62),(.2,1.15),(.5,1.95),(.8,2.75),(.93,3.35),(1,3.7)]
im=cv2.imread(png); H0,W0=im.shape[:2]; J=json.load(open('work/ARROW/mirror.json')); ed,ex,ey=[np.array(J[k]) for k in ('ed','ex','ey')]
W,H=1920,1080; e=cam.at(f); T,ro=A.pose(f); T=np.array(T); C=np.array(e['loc']); r,u,d=[np.array(e[k]) for k in ('right','up','dir')]; k=e['lens']/36*W; can=np.full((H,W,3),(120,105,90),'u1')
t=np.linspace(.02,.9,900); w=G.pc(W_A,t)*1e-3; h=G.pc(H_A,t)*1e-3
for sg in (1,-1):
    q=np.linspace(0,.93,260); z=h[:,None]*(1-q)+bul*h[:,None]*np.sin(np.pi*q)*.5; X=-t[:,None]*.08+0*q; Y=sg*w[:,None]*q; P=np.stack([X,Y,z],-1); n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-15; n*=np.sign(n[...,2:]); c,s=math.cos(ro),math.sin(ro); R=np.array([[1,0,0],[0,c,-s],[0,s,c]]); Pw=P@R.T+T; nw=n@R.T
    I=Pw-C; I/=np.linalg.norm(I,axis=-1,keepdims=True); rf=I-2*(I*nw).sum(-1,keepdims=True)*nw; D=np.maximum(rf@ed,.15); a=np.degrees((rf@ex)/D)*zu+lc+(UA if sg>0 else 0); b=np.degrees((rf@ey)/D)*zv+bc+(UB if sg>0 else 0); print('flat',sg,'sees lon %.0f..%.0f lat %.0f..%.0f'%(np.percentile(a,3),np.percentile(a,97),np.percentile(b,3),np.percentile(b,97)))
    px=np.clip((a/lon+.5)*W0,0,W0-1).astype(int); py=np.clip((1-(b-lat0)/lat)*H0,0,H0-1).astype(int); col=im[py,px]; v=Pw-C; dz=v@d; sx=(W/2+k*(v@r)/dz).astype(int); sy=(H/2-k*(v@u)/dz).astype(int); ok=(sx>=0)&(sx<W)&(sy>=0)&(sy<H); can[sy[ok],sx[ok]]=col[ok]
par=dict(u0=lc/lon+.5,v0=(bc-lat0)/lat,zu=zu*57.3/lon,zv=zv*57.3/lat,uup=UA/lon,vup=UB/lat); print({k:round(v,3) for k,v in par.items()}); json.dump(par,open(out[:-4]+'.json','w')); cv2.imwrite(out,cv2.medianBlur(can,3)[200:1000,400:1920])
