"""Saved escalator checks, including a per-frame rail clearance test for the published camera path."""
import sys,bpy,random,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import drive_chain as d
import ct
scene=bpy.context.scene
cup=bpy.data.objects['MACHINES_ESC_Eastlight crushed']
cam=ct.load('camera.json')['frames']
minimum=(1000,0)
for r in cam:
    x,y,z=r['pos']
    if ct.ESC_X0-.9<x<ct.ESC_X1+.9:
        surface=d.elevation(x)
        for c in (ct.ESC_Y_UP,ct.ESC_Y_DOWN):
            for side in (-1,1):
                dx=max(0,abs(y-(c+side*.609))-.044)
                dz=max(0,z-surface-.983)
                minimum=min(minimum,(math.hypot(dx,dz),r['f']))
print('Minimum distance to conservative projected vertical handrail wall',minimum)
assert minimum[0]>.15
rng=random.Random(714)
frames=list({*range(d.begin-3,d.run+28),*range(d.run,ct.f(37),5),ct.F_START,d.stop,ct.F_END,ct.f(33),635})
rng.shuffle(frames)
err=0
treads=[o for o in scene.objects if o.type=='MESH' and o.data.name.startswith('MACHINES_ESC_Pressure die casting')]
assert len(treads)>=120
for f in frames:
    scene.frame_set(f)
    for sign in [1,-1]:
        pts=sorted((o.location.x,o.location.z) for o in treads if o.location.y*sign<0 and o.scale.x>.9 and ct.ESC_X0-.205<=o.location.x<=ct.ESC_X1+.205)
        assert len(pts)>=28,(len(pts),f)
        for (x,z),(a,b) in zip(pts,pts[1:]):
            err=max(err,abs(math.hypot(a-x,b-z)-d.pitch))
        assert abs(pts[0][1]-.01)<.001 and abs(pts[-1][1]-.01-ct.Z1)<.001,(f,sign,pts[0],pts[-1])
    if f in (d.begin,d.jam,d.run,635,ct.f(33)):print('cup',f,tuple(round(a,3) for a in cup.matrix_world.translation))
assert err<.004,err
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE')
print('PASS',len(frames),'scrambled saved samples, max link discrepancy',err)
