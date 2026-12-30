from framing import *
e={e['id']:e for e in ct.events()}
for k in ['ROCKET','SECURITY','VENT_01','VENT_02','VENT_03','VENT_04','VENT_05','FAN','GHOST1','GHOST2','TURNTABLE','SPINNER']:
    p=(49,-6.5,8.5) if k=='GHOST1' else (58,-5.5,8.7) if k=='GHOST2' else e[k]['pos']
    hits=[]
    for f in range(1,1441):
        x,y,z=project(f,p)
        if .008<x<.992 and .015<y<.985 and z>.2:hits.append((f,float(x),float(y),float(z),float(1920*cam[f-1]['lens']/36/z)))
    if not hits:print(k,'out');continue
    best=max(hits,key=lambda v:v[-1]);visible=[v for v in hits if v[-1]>best[-1]*.6]
    print(k,'f',visible[0][0],visible[-1][0],'best f,x,y,depth,px/m',*(round(x,3) for x in best))
    if k in e:
        for f in (e[k]['frame'],e[k]['frame']+24):
            a=project(f,p);print(' f',f,*[round(float(x),2) for x in a])
f=ct.f(ct.BEATS['fashion'][1]-.20)
print('fashion',f,ct.cam_rough(f)[0],cam[f-1]['pos'])
