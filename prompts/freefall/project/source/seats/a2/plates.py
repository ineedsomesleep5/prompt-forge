"""Render optical reference views from within the real scene, via the queue."""
import sys, ctypes, importlib.util
if sys.platform=='win32':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import lab as b
from lab import area,cam,S,L,A,T,bpy
def source(key,p):
    spec=importlib.util.spec_from_file_location(key,p)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[key]=mod
    spec.loader.exec_module(mod)
    return mod

def plates():
    p=D.parent/'a1'/'build.py'
    assert p.is_file()
    sys.path.insert(0,str(p.parent))
    house=source('a1_realhouse',p)
    house.build(S,L)
    S.world.color=(.012,.007,.004)
    area((0,-1,11),(0,4,1),3.5,3.5,(1,.59,.28),425.)
    area((0,-.5,12),(0,2,19),2.7,2.7,(1,.64,.375),625.)
    area((-3.7,4,10.5),(0,0,0),2.,2.,(.78,.877,1.),105.)
    args=sys.argv[sys.argv.index('--')+1:]
    if 'house' in args:
        cam((0,-.98,8.5),(0,11,7.15),13.5)
        b.snap('house01',28,(816,600))
        cam((0,-.98,14.8),(0,9.1,8.35),11.)
        b.snap('house02',28,(816,600))
    if 'stage' in args:
        cam((.012,0,6.15),(0,-.05,.04),10.)
        b.snap('stage01',28,(816,600))
    if 'floor' in args:
        import lighting
        lighting.build(S,L)
        S.frame_set(320)
        import math
        for lamp in [o for o in S.objects if o.name.startswith('A2_pin')]:lamp.hide_render=True
        for j in range(24):
            theta=j*math.tau/24
            # Unoccluded practicals in the overhead lens plate.
            pt=(2.66*math.cos(theta),2.66*math.sin(theta),4.3)
            lighting.light(L,'Plate return_%d'%j,31.,(1,.47,.154),pt,.093,shadows=False)
        for k,pt,aim,mm in [
                (5,(.024,-.46,10.3),(0,.92,0.),7.85),
                (6,(0.,-.45,9.15),(0,1.75,0.),8.18)]:
            cam(pt,aim,mm)
            b.snap(f'stage{k:02}',32,(816,600))
    if 'wreck' in args:
        cam((.585,-7.365,.19),(0,6,4.2),14.)
        b.snap('wreck01',28,(816,600))

if __name__=='__main__':plates()
