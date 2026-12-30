import sys,json; sys.path.insert(0,'work/CATCH/hand'); from rig import *; import wview
g=json.load(open('work/CATCH/hand/grasp.json'))['C']; rig=Rig(); m=Mesh(2); W=rig.weights(m); B=np.array(g['B']); p=np.array(g['p'])
fd=np.array(g['fdir']); G=B@R.from_rotvec(p[:3]).as_matrix(); h=G.T@(-fd); ax=np.cross([0,0,1.],h); wr=nrm(ax)*np.arcsin(np.linalg.norm(ax))
Rm,T=rig.fk(p,B,wr); v=dqs(m.v,W,Rm,T)
a=np.arange(24)/24*2*np.pi; r=GA; z=np.array([-.25,.12]); sv=np.array([[r*np.cos(t),r*np.sin(t),q] for q in z for t in a]); i=np.arange(24); sf=np.stack([i,np.roll(i,-1),np.roll(i,-1)+24,i+24],1)
ax_=nrm(np.array([-.09,.0,.0])); S={'grip':(sv,sf),'H':(v,m.f)}
c=np.array(g['wrist'])*.4; c[2]=-.045
wview.sheet(S,'stills/CATCH/hand0.png',c,.095,n=480)
