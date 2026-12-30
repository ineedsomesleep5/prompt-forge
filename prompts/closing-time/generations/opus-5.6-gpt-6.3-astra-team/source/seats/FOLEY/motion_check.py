"""Read back authored keys in SHOPS and MACHINES. Run only with tools/bl.py build FOLEY."""
from pathlib import Path
import sys,math,csv,json,hashlib
import bpy
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'common'))
import ct
frames={x['id']:x for x in ct.events()}
stage={}
def curves(owner):
    data=owner.animation_data
    for layer in data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(data.action_slot)
            if bag:
                yield from bag.fcurves
def save():
    tmp=here/'checks'/'motion_readback.tmp'
    tmp.write_text(json.dumps(stage,indent=2))
    tmp.replace(here/'checks'/'motion_readback.json')
def read(seat,key):
    ct.reset()
    f=root/'seats'/seat/'out'/(key+'.blend')
    c=ct.append(str(f),key.upper())
    stage[key]=dict(path=str(f.relative_to(root)),mtime=f.stat().st_mtime,
                    bytes=f.stat().st_size,mtime_ns=f.stat().st_mtime_ns)
    return c.all_objects
shops=read('SHOPS','shops')
p=shops.get('SHOPS_pivot_VINYL')
if p is not None:
    fc=next(x for x in curves(p) if x.data_path=='rotation_euler' and x.array_index==2)
    offsets=[]
    with (here/'checks'/'motion_vinyl.csv').open() as file:
        for row in csv.DictReader(file):
            f=frames['VINYL']['frame']+int(row['local_sample'])*ct.FPS/48000
            speed=abs(fc.evaluate(f+.025)-fc.evaluate(f-.025))/.05
            offsets.append(abs(-fc.evaluate(f)-float(row['turns'])*math.tau)/speed)
    stage['shops']['vinyl']=dict(catches=len(offsets),max_frame_error=max(offsets),max_ms=max(offsets)*1000/ct.FPS)
    print('VINYL',stage['shops']['vinyl'])
else: print('Vinyl pivot unavailable')
e=frames['FASHION_RIBBON']
for i in range(3):
    o=shops.get('SHOPS_FASHION_ribbon_'+str(i))
    if o is None:continue
    keys=o.data.shape_keys
    tracks=list(curves(keys))
    k0=next(c for c in tracks if '"s"' in c.data_path)
    k1=next(c for c in tracks if '"c"' in c.data_path)
    diffs=[]
    for f in range(e['frame'],e['end']+60,2):
        t=(f-e['frame'])/ct.FPS
        env=min(1,t/1.4)*(.62+.38*math.sin(t*1.7+i+1)*math.sin(t*.63))*min(1,1-(f-e['end'])/60)
        a=math.tau*(2.3+.4*i)*t+.5*math.sin(t*1.1)
        diffs.append(max(abs(k0.evaluate(f)-env*math.cos(a)),abs(k1.evaluate(f)-env*math.sin(a))))
    stage['shops'][o.name]=dict(keys=len(diffs)*2,max_weight_error=max(diffs))
    print(o.name,stage['shops'][o.name])
clock=read('MACHINES','clock')
hands=[o for o in clock if o.type=='EMPTY' and o.name.startswith('MACHINES_CLOCK_Seconds')]
swing=[]
for hand in hands:
    c=next(x for x in curves(hand) if x.data_path=='rotation_euler' and x.array_index==2)
    for key,e in frames.items():
        if e['type']!='tick':continue
        f=e['frame']
        diff=(c.evaluate(f)-c.evaluate(f-1)+math.pi)%math.tau-math.pi
        swing.append((key,hand.name,round(abs(math.degrees(diff)),4)))
stage['clock'].update(hands=len(hands),ticks_checked=len(swing),smallest_tick_deg=min(a[2] for a in swing),weak=[a for a in swing if a[2]<3])
print('CLOCK',str(stage['clock'])[:275])
save()

# New mechanical assemblies. Derive the tiny dust-landing delays relative
# to release from the real last location key, never copy the release itself.
sys.path.insert(0,str(here))
import moving
ride=read('MACHINES','ride')
carrier=ride.get('MACHINES_RIDE_Eccentric')
if carrier is None:
    carrier=next(o for o in ride if o.get('machine_cue')=='ROCKET_MOTOR')
ro=frames['ROCKET_MOTOR']
ts=np.arange(ro['frame'],ro['end'])
rate=next(x for x in curves(carrier) if x.data_path=='rotation_euler' and x.array_index==1)
sample=np.array([rate.evaluate(int(f)) for f in ts])
prediction=moving.pitch((ts-ro['frame'])/ct.FPS)
worst=float(np.max(np.abs(prediction-sample)))
assert worst<.0001,worst
stage['ride'].update(pitch_frames=len(ts),max_abs_rad=worst)
dust=frames['ROCKET_DUST']
land=[]
for o in sorted([obj for obj in ride if 'Loose dust' in obj.name],key=lambda x:x.name):
    track=next(x for x in curves(o) if x.data_path=='location' and x.array_index==2)
    f,z=track.keyframe_points[-1].co
    off=round(f)-dust['frame']
    assert off>0 and z<.4,(o.name,off,z)
    land.append(dict(offset=off,platform=bool(z>.1)))
assert len(land)>20
stage['ride'].update(impacts=len(land),min_offset=min(r['offset'] for r in land),max_offset=max(r['offset'] for r in land))
# CAMERA pins the component size and mtime_ns when publishing its assembly.
# Keep older prints reproducible when another version of the ride is on disk.
sign=str(stage['ride']['mtime_ns'])+'_'+str(stage['ride']['bytes'])
tmp=here/'checks'/('ride_contacts_'+sign+'.tmp')
tmp.write_text(json.dumps(dict(clusters=land),indent=1));tmp.replace(tmp.with_suffix('.json'))
print('RIDE',stage['ride'])
save()
small=read('MACHINES','small')
fan=next(o for o in small if o.get('machine_cue')=='FAN')
curve=next(c for c in curves(fan) if c.data_path=='rotation_euler' and c.array_index==2)
control=frames['FAN']
ts=np.arange(control['frame'],control['end']+1)
spin=np.array([.138-curve.evaluate(int(f)) for f in ts])
prediction=moving.fan_angle((ts-control['frame'])/ct.FPS)
worst=float(np.max(np.abs(spin-prediction)))
stage['small'].update(fan_frames=len(ts),max_abs_rad=worst)
assert worst<.0001,worst
print('SMALL',stage['small'])
save()
