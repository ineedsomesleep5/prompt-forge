"""Sample saved keyframes in scrambled order. Run with bl.py build MACHINES out/clock.blend this_file."""
import sys, bpy, math, random
sys.path.insert(0,r'{{FOLDER}}/common')
import ct
scene=bpy.context.scene
ticks=sorted(e["frame"] for e in ct.events(type='tick') if e['id'].startswith('TICK_'))
hands=[[o for o in scene.objects if o.type=='EMPTY' and o.name.startswith('MACHINES_CLOCK_'+x)] for x in ['Seconds','Minutes','Hours']]
assert all(len(a)==4 for a in hands),[len(a) for a in hands]
checks=[1,34,ct.f(33),ct.f(59),ct.F_END,*ticks,*[q+7 for q in ticks]]
random.Random(7999).shuffle(checks)
for f in checks:
    scene.frame_set(f)
    h,m,s=ct.clock_time(f)
    for obs,angle in zip(hands,[s*6,m*6+s/10,h*30+m/2+s/120]):
        for ob in obs:
            d=math.degrees(ob.rotation_euler.z)
            assert abs((d+angle+180)%360-180)<.00012,(ob.name,f,d,angle)
    if f in (1,49,73,97,ct.f(33),ct.f(59),ct.F_END):
        print('f',f,'time',ct.clock_time(f),'angles',[round(math.degrees(a[0].rotation_euler.z),4) for a in hands])
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE')
print('PASS',len(checks),'samples on 12 hands. All image resources packed')
# Every window including the final three ticks. Ignore the designed rebound for the equality test.
parked=[];max_gap=0;overs=[]
for n,f0 in enumerate(ticks):
    angle0=18-6*(n+1)
    for f in range(f0,min(f0+ct.FPS,ct.F_END+1)):
        scene.frame_set(f)
        for group in hands:
            positions=[math.degrees(o.rotation_euler.z) for o in group]
            max_gap=max(max_gap,max(positions)-min(positions))
        spring=math.degrees(hands[0][0].rotation_euler.z)-angle0
        if f==f0+1:overs.append(spring)
        if f>=f0+6:parked.append(abs(spring))
assert max_gap<.0001 and max(parked)<.00012
assert max(overs)<-.19 and min(overs)>-.77
print('All',len(ticks),'tick windows checked. Maximum face discrepancy',max_gap,'degrees. Rebound range',min(overs),max(overs))
