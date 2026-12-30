"""Arcade composition against the measured front edges of both tubes."""
from path import *
for f in [505,509,511,513,515,518,521,524,527,530,534,536,540]:
    sec=c.t(f)
    print(f,'y %.2f'%yaw[f-1],'px',*[round(float(projection(sec,(x,6.86,1.31))[0]*576),1) for x in (22.46,22.72,22.99,23.2,23.52,23.79)],'rocket',round(float(projection(sec,(*c.ROCKET,1.1))[0]*576)))
speed=np.linalg.norm(np.diff(P,axis=0),axis=1)*24
angular=(rot[1:]*rot[:-1].inv()).magnitude()*c.FPS*180/np.pi
print('v max',round(speed.max(),3),speed.argmax()+1,'turn-arc',round(angular[452:576].max(),3),'max yaw',round(yaw[452:576].max(),2))
