"""Matching crops of the overhead diagnostic. This is not the v1c master, which omitted SMALL."""
import motion_audit as m
m.SOURCE=m.HERE/'tests/overhead2'
m.framing.cam=m.framing.ct.load('camera.json')['frames']
for name,f,pt,w,h in [('fan_test',969,'FAN',165,116),('security_test',261,'SECURITY',85,67)]+[('slat'+str(i),m.ev['VENT_%02d'%i]['frame'],'VENT_%02d'%i,76,62) for i in (1,2,3,4,5)]:
    try:m.strip(name,f,pt,w,h)
    except FileNotFoundError:print(name,'not all source frames present')
