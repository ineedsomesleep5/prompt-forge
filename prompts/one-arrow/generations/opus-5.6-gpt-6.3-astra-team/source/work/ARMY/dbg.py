import os; os.environ['ARMY_STAGE']='1'
src=open('work/ARMY/layout.py',encoding='utf8').read(); i=src.index("# 2) under the brim"); exec(src[:i].replace("print(","(lambda *a,**k:0)("))
import sys
for x in (10.,10.5,10.9,11.3): c=LC[np.argmin(np.abs(LC[:,0]-x))]; a=A_[np.argmin(np.abs(A_[:329,0]-x))]; print('x',x,'lens',c.round(3),'arrow',a.round(3),'ground',round(float(GZ(x,.4)),3))
for v in by_pose(["COLD","LEAN","BRACE","TURN","PORT","SHOUT","STEP"],"B"):
    print(v,SOL[v]["pose"],SOL[v]["outfit"]["hat"],SOL[v]["outfit"]["back"],'hat',np.round(SOL[v]["hat"],2),'hat R at rim',[round(float(HU[v][b].max()),2) for b in range(20,32)])
