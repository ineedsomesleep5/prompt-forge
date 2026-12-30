"""Local interference check for the small mechanisms against the SHELL ceiling fixtures.
Uses world-space triangle BVHs. Reports intended fastener contacts for examination too."""
import sys,bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
sc=ct.reset()
small=ct.append(ct.out('MACHINES','small.blend'),'SMALL')
shell=ct.append(ct.out('SHELL','shell.blend'),'SHELL')
food=ct.append(ct.out('TABLE','food.blend'),'FOOD')
sc.frame_set(1)
print('Shell',len(shell.all_objects),'items')
def tree(objects,tag=''):
    verts=[];faces=[];mapid=[]
    for o in objects:
        if o.type!='MESH':continue
        m=o.matrix_world
        n=len(verts)
        verts.extend(m@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(n+i for i in p.vertices));mapid.append(o.name)
    return BVHTree.FromPolygons(verts,faces),mapid
def pairs(a,b):
    return set((a[1][i],b[1][j]) for i,j in a[0].overlap(b[0]))
parts=tree([o for o in shell.all_objects if o.name.startswith(('SHELL_lamp_bodies','SHELL_technical','SHELL_food_','SHELL_bulkheads','SHELL_B','SHELL_ESC','SHELL_F1','SHELL_F2','SHELL_F3'))])
lights=[o for o in shell.all_objects if o.get('ct_kind')=='tube']
for q in small.all_objects:
    if not q.parent:
        t=tree(q.children_recursive)
        print(q.name,tuple(round(x,2) for x in q.location),'pairs',sorted(pairs(t,parts)))
        near=sorted([(round((o.location-q.location).length,3),o.name,tuple(round(x,3) for x in o.location)) for o in lights])
        print('Nearest lamp',near[0])
raft=[o for o in food.all_objects if 'TABLE_raft' in o.name]
assert raft
def bounds(o):
    c=[o.matrix_world@Vector(v) for v in o.bound_box]
    return tuple((min(p[i] for p in c),max(p[i] for p in c)) for i in range(3))
def gap(fan,raft):
    (x,y,z)=fan.location
    return sum(max(0,lo-a,a-hi)**2 for (lo,hi),a in zip(bounds(raft)[:2],(x,y)))**.5
for fan in [o for o in small.all_objects if 'Ceiling fan ' in o.name]:
    # .98 m includes the maximum extension of the web as it revolves.
    clearance=min((gap(fan,r),r.name) for r in raft)
    print(fan.name,'minimum plan distance to all rafts',clearance)
    assert clearance[0]>.98
for o in small.all_objects:
    if 'Purlin clip' in o.name:
        mn=min((o.matrix_world@Vector(v)).z for v in o.bound_box)
        mx=max((o.matrix_world@Vector(v)).z for v in o.bound_box)
        print('Hanger z',round(mn,3),round(mx,3),'at',tuple(round(x,2) for x in o.matrix_world.translation[:2]))
