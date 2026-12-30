import sys; sys.path.insert(0,'core'); from common import *
for f in ["BODY","HANDS"]:
    with bpy.data.libraries.load(P("publish",f+".blend")) as (a,b): print(f,a.collections,a.objects[:40]); b.collections=list(a.collections)
    for c in b.collections:
        for o in c.all_objects: print(c.name,o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',len(o.data.polygons) if o.type=='MESH' else '',[g.name for g in o.vertex_groups][:40], [m.type for m in o.modifiers], dict((k,o[k]) for k in o.keys() if isinstance(o[k],(str,float,int))))
