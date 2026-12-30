"""Quick unique mesh + object count audit, before Cycles loads any textures."""
import bpy,collections,sys,json
from pathlib import Path
s=bpy.context.scene
root=Path(__file__).resolve().parents[2]
tag=sys.argv[sys.argv.index('--')+1]
groups=collections.defaultdict(collections.Counter);meshes=[];seen=set()
for o in s.objects:
    k=o.users_collection[0].name if o.users_collection else 'orphans'
    g=groups[k];g['objects']+=1
    if o.type=='MESH' and o.data not in seen:
        seen.add(o.data);m=o.data;tri=len(m.loops)-2*len(m.polygons)
        g['unique']+=1;g['tri']+=tri
        meshes.append((tri,o.name,m.users,k,[(mod.name,mod.type) for mod in o.modifiers]))
rows=dict(sorted(groups.items(),key=lambda r:-r[1]['tri']))
print('GROUPS',[(k,v['tri']) for k,v in rows.items() if v['tri']>=15000])
print('HEAVY',sorted(meshes,reverse=True)[:15])
(root/'bench'/(tag+'_geometry.json')).write_text(json.dumps({'groups':rows,'meshes':sorted(meshes,reverse=True)},indent=1))
