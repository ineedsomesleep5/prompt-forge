"""Blender, via tools/bl.py build MIX only. Measure near passes on the actual static set.
Load only objects with potentially relevant geometry from the assembled library.
"""
import bpy,sys,re,json,os,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
import ct
camera=ct.load('camera.json')
directory=Path(os.environ.get('CT_MIX_ASSEMBLY',root/'master')).resolve()
directory.relative_to((root/'master').resolve())
details=json.loads((directory/'build.json').read_text('utf-8-sig'))
assembly=(root/details['master']['path']).resolve()
assembly.relative_to((root/'master').resolve())
if os.environ.get('CT_MIX_STATIC',str(assembly))!=str(assembly):raise RuntimeError('Static reference changed')
out=root/'sound'/'qc'
rules=[('chair','chair|stool'),('table','tabl[ei]_i[0-9]|table_top|tables|diner|table_legs|tabletops'),
       ('planter','planter|potted|trunk|tree_|plant_|palm_|pot_|frond'),
       ('water','fountain|rim_stone|bowl|basin'),('bench','bench|seat_'),
       ('sign','sign|blade|banner|directory|wayfind|billboard|kiosk'),
       ('rail','handrail|banister|rail|balustr|newel|escalator|esca_|esc_|stringer|skirt|comb'),
       ('display','spinner|cabinet|rocket|breaker|vending|bin_|guard|bin |photo.?booth|display|pedestal|telephone|payphone')]
def category(s):
    if s.startswith(('LIGHT','CAM_','GREY_')) or re.search('dust|motes|emit|steam|wetness|carpet|_step|_tread|sparkle|^TABLE_hero',s,re.I):return None
    for tag,expr in rules:
        if re.search(expr,s,re.I):return tag
cap=2.00
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(assembly),link=False) as (lib,data):
    names=lib.objects
    data.objects=[n for n in names if category(n)]
    (out/'library_names.txt').write_text('\n'.join(sorted(names)),encoding='utf-8')
s=bpy.context.scene
for o in data.objects:
    if o is not None and o.type in {'MESH','CURVE','FONT'}: s.collection.objects.link(o)
s.frame_set(ct.f(.5*sum(ct.BEATS['escalator'])))
dg=bpy.context.evaluated_depsgraph_get()
rows=camera['frames']
xyz=np.array([r['pos'] for r in rows])
right=np.array([Quaternion(r['quat'])@Vector((1,0,0)) for r in rows])
speed=np.linalg.norm(np.gradient(xyz,axis=0)*ct.FPS,axis=1)
results=[]
for original in s.objects:
    cat=category(original.name)
    if not cat or original.hide_render or original.type not in {'MESH','CURVE','FONT'}:continue
    ob=original.evaluated_get(dg)
    matrix=ob.matrix_world.copy()
    bb=np.array([matrix@Vector(v) for v in ob.bound_box])
    low,high=bb.min(axis=0),bb.max(axis=0)
    d=np.linalg.norm(np.maximum(np.maximum(xyz-high,low-xyz),0),axis=1)
    possible=np.flatnonzero((d<cap)&(speed>.2))
    if not len(possible):continue
    mesh=ob.to_mesh()
    if len(mesh.polygons):
        verts=[matrix@v.co for v in mesh.vertices]
        tree=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in mesh.polygons],all_triangles=False)
        samples=[]
        for f in possible:
            pt,norm,face,dist=tree.find_nearest(Vector(xyz[f]),cap)
            if pt is None or dist<=.001:continue
            pan=float((np.array(pt)-xyz[f])@right[f]/dist)
            samples.append([int(f+1),round(float(dist),4),round(pan,4),round(float(speed[f]),3),*[round(float(q),4) for q in pt]])
        if samples:
            results.append(dict(name=original.name,group=cat,
                size=(high-low).round(3).tolist(),samples=samples))
    ob.to_mesh_clear()
results.sort(key=lambda r:r['samples'][0][0])
file=out/'geometry.json'
tmp=file.with_suffix('.new')
tmp.write_text(json.dumps(dict(build=details.get('built'),assembly=directory.relative_to(root).as_posix(),static=details['master'],camera=camera['version'],max_m=cap,
    fields=['frame','distance_m','pan','speed_m_s','x','y','z'],objects=results),ensure_ascii=False),encoding='utf-8')
tmp.replace(file)
print('MIX LOCATIONS',len(data.objects),'possible',len(results),'within',cap)
for k,_ in rules:
    hits=[x for x in results if x['group']==k]
    if not hits:continue
    closest=min((r[1],r[0],o['name']) for o in hits for r in o['samples'])
    print(k,len(hits),closest)
