"""Open SMALL and verify all five vents, rotor coasting, web and camera servo in scrambled order."""
from pathlib import Path
import bpy, random, sys, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shopfloor import *
import small
scene=bpy.context.scene
ev.update({e['id']:e for e in ct.events()})
active={o.get('machine_cue'):o for o in scene.objects if o.get('machine_cue')}
assert set(active)=={'FAN','SECURITY',*('VENT_%02d'%i for i in range(1,6))},active
web=bpy.data.objects['MACHINES_SMALL_Web']
fan=ev['FAN'];sec=ev['SECURITY']
fkeys=[1,ct.F_END,fan['frame'],fan['end'],fan['frame']+96,fan['frame']+120,fan['end']+24,sec['frame'],sec['end']]
fkeys+=list(range(ev['VENT_01']['frame']-1,sec['end']+15))
fkeys+=list(range(1,ct.F_END,21))
fkeys+=[v['frame']+d for v in ev.values() if v['id'].startswith('VENT_') for d in (-1,1,8,23)]
rng=random.Random(120);rng.shuffle(fkeys)
rates={}
for f in fkeys:
    scene.frame_set(f)
    for i in range(1,6):
        o=active['VENT_%02d'%i]
        fac=sum(k.value for k in o.data.shape_keys.key_blocks[1:])
        target=small.flutter(i,f)
        assert abs(fac-target)<.003,(i,f,fac,target)
    yaw=active['SECURITY'].rotation_euler.z
    assert abs(yaw-small.pan(f))<.000033,(f,yaw,small.pan(f))
    d=active['FAN'].rotation_euler.z
    assert abs(d-(.138-small.spin(f)))<.00002,(f,d,small.spin(f))
    webfac=web.data.shape_keys.key_blocks['Drag'].value
    if f<=fan['frame']-1:assert webfac<.003,(f,webfac)
    elif fan['frame']+60<=f<fan['end']:assert webfac>.70,(f,webfac)
    rates[f]=d
print('FAN RPM during fifth second and coast-start',[(rates[f]-rates[f+24])*60/tau for f in (fan['frame']+96,fan['end'])])
print('SECURITY pan in degrees',math.degrees(small.pan(sec['end']+9)-small.pan(sec['frame'])))
print('PASS',len(fkeys),'scrambled samples of 5 dampers, webcam servo and ceiling fan with dragging web')
