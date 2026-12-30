"""Check the saved rocker, independently travelling dust and power metadata."""
from pathlib import Path
import sys, random, math, bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shopfloor import *
import ride,power
sc=bpy.context.scene
ev.update({e['id']:e for e in ct.events()})
motor=ev['ROCKET_MOTOR'];dust=ev['ROCKET_DUST']
q=bpy.data.objects['MACHINES_RIDE_Eccentric']
assert q['machine_cue']==motor['id']
car=bpy.data.objects['MACHINES_RIDE_Fairground']
print('Root',tuple(car.location),'yaw',math.degrees(car.rotation_euler.z))
g=[o for o in sc.objects if 'Loose dust' in o.name]
assert len(g)>20
bulbs=[o for o in sc.objects if 'Running light' in o.name]
dead=[o for o in bulbs if o['ct_fate']=='dead']
assert len(bulbs)==28 and 7<=len(dead)<=11,(len(bulbs),len(dead))
print('Running lamps',len(bulbs),'dark',len(dead))
for o in bulbs:
    cv=power.curve_of(o)
    assert o['ct_ev']=='ROCKET' and list(o['ct_chase'])[1:]==[4,4]
    assert (max(cv.lit)<.001)==(o in dead)
start=motor['frame']
frames=list(range(start-3,start+83))+[1,motor['end'],motor['end']+32,ct.F_END,*range(1,ct.F_END,39)]
random.Random(14).shuffle(frames)
pitch={};fall={}
for f in frames:
    sc.frame_set(f)
    assert max(abs(x-y) for x,y in zip(q.rotation_euler,ride.motion(f)))<.0001,(f,tuple(q.rotation_euler),tuple(ride.motion(f)))
    pitch[f]=math.degrees(q.rotation_euler.y)
    z=[o.matrix_world.translation.z for o in g]
    assert min(z)>.004,(f,min(z))
    fall[f]=sum(p<.45 for p in z)
    if f<dust['frame']:assert min(z)>.91
    if f>dust['end']+44:assert max(z)<.451,(f,max(z))
high=min(range(start,start+20),key=pitch.get);low=max(range(start+16,start+34),key=pitch.get)
print('First crest and low',[(f,pitch[f]) for f in (high,low)])
print('Dust below .45 m',[(f,fall[f]) for f in range(dust['frame'],dust['end']+35,4)])
print('PASS',len(frames),'scrambled frames of ride and',len(g),'dust parcels')
