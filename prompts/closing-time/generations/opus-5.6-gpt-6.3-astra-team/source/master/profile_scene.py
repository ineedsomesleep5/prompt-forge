"""Profile only imported geometry and packed image data in a master or section."""
import bpy, json, sys, math
from pathlib import Path
from mathutils import Vector
from collections import Counter
root=Path(__file__).resolve().parent
s=bpy.context.scene
coll=Counter(); groups=[];seen=set();seen_id=set();obj=[]
for o in s.objects:
    if o.type not in ('MESH','CURVE','SURFACE','FONT'):continue
    k=o.users_collection[0].name
    b=[o.matrix_world@Vector(v) for v in o.bound_box]
    n=max(0,len(o.data.loops)-2*len(o.data.polygons)) if o.type=='MESH' else 0
    obj.append(dict(name=o.name,group=k,unique=o.data not in seen,tris=n,kind=o.type,lo=[round(min(v[i] for v in b),2) for i in range(3)],hi=[round(max(v[i] for v in b),2) for i in range(3)]))
    if o.data in seen:continue
    seen.add(o.data);coll[k]+=n
im={v.name:round(math.prod(v.size)*4*(4 if v.is_float else 1)/1e6,2) for v in bpy.data.images if v.source=='FILE' and v.users}
report=dict(file=bpy.data.filepath,version=s['ct_build'],triangles=coll,images_mb=im,objects=obj)
out=root/'audit'/(Path(bpy.data.filepath).stem+'_profile.json')
out.write_text(json.dumps(report,indent=1),encoding='utf8')
print('COUNT',len(s.objects),sum(coll.values()),coll.most_common(17))
print('TEXTURES',sum(im.values()),im)
print('HEAVY',sorted([(v['tris'],v['name']) for v in obj if v['unique']],reverse=True)[:22])
print('TABLE',[(o.name,o.get('ct_ev')) for o in bpy.data.collections['TABLE'].all_objects] if bpy.data.collections.get('TABLE') else [])
