from path import *
n=np.arange(851,866)
O=(rot[1:]*rot[:-1].inv()).magnitude()*c.FPS*180/np.pi
print('peak landing',np.max(O[800:925]))
print('peak hold',np.max(O[852:863]))
for f in [800,804,808,828,846,851,853,858,862,864,866,873,882,889,895,900,908,924]:
    sec=c.t(f);i=f-1
    print(f,'angle %.2f'%yaw[i],'turn %.2f'%O[i],*[np.round(projection(sec,p)[:2],3) for p in ((36.6,6.92,6.35),(39.45,6.82,7.44),(*c.PALM,c.Z1+2.1))])
for k,p in [('poster',(36.6,6.92,6.35)),('arrow',(39.45,6.82,7.44))]:
    uv=np.array([projection(c.t(f),p)[:2] for f in n])
    print(k,'full HD pixels/frame',np.round(np.linalg.norm(np.diff(uv,axis=0)*c.RES,axis=1),2))
