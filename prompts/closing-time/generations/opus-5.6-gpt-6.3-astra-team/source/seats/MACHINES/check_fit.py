"""Inspect physical clearance of the rocker and controls without the master or rendering."""
import sys,bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
sc=bpy.context.scene
body=bpy.data.objects['MACHINES_RIDE_Eccentric']
root=body.parent
controls=bpy.data.objects['MACHINES_RIDE_Pay box']
start=ct.events(id='ROCKET_MOTOR')[0]['frame']
def tree(objs):
    verts=[];faces=[];mapid=[]
    for o in objs:
        if o.type!='MESH':continue
        m=o.matrix_world
        n=len(verts)
        verts.extend(m@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(n+i for i in p.vertices));mapid.append(o.name)
    return BVHTree.FromPolygons(verts,faces),mapid
def pairs(a,b):
    return set((a[1][i],b[1][j]) for i,j in a[0].overlap(b[0]))
sc.frame_set(start)
other=tree(list(controls.children_recursive)+[o for o in root.children if any(d in o.name for d in ('Pivot cap','Pivot bolt','Step grip','Non skid','Foot plate','Gearbox','Plinth','Pay frame'))])
hits=set()
for f in [start+x for x in (0,6,10,16,23,29,35,41,45,50,56,64)]:
    sc.frame_set(f)
    moving=tree(body.children_recursive)
    hits.update(pairs(other,moving))
print('Rocker contact with controls and platform',sorted(hits))
interior=tree([o for o in body.children_recursive if any(n in o.name for n in ['Seat','Wheel','Spoke','Vinyl','Rolled','Dash','Rear seat','Back pad'])])
bell=tree([o for o in body.children_recursive if any(n in o.name for n in ['Gelcoat','Coaming','Tub return','Wind deflector'])])
print('Cockpit seams',pairs(interior,bell))
dust=[o for o in sc.objects if 'Loose dust' in o.name]
stationary=tree([o for o in root.children_recursive if o not in body.children_recursive and o not in dust])
sc.frame_set(ct.F_END)
airborne=[]
for o in dust:
    z=stationary[0].ray_cast(o.matrix_world.translation+Vector((0,0,.04)),Vector((0,0,-1)),.1)[0]
    if z is None:
        if o.matrix_world.translation.z>.039:airborne.append((o.name,o.location[:]))
print('Final floating piles',airborne)
assert not hits
