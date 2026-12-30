import sys; sys.path.insert(0,'core'); from common import *
reset()
for part in ("KABUTO","MASK","CUIRASS","SLEEVES","LEGS","HANDS","KATANA_LITE","HAIR"):
    with bpy.data.libraries.load(P("publish",part+".blend"),link=True) as (a,b): b.collections=[c for c in a.collections]
    for c in b.collections:
        print("##",part,c.name)
        for o in c.all_objects:
            m=o.data; print("  ",o.name,o.type,len(m.polygons) if o.type=='MESH' else '', "bone=",o.get('bone'),"hand=",o.get('hand'),"mats",[x.material.name if x.material else None for x in o.material_slots],[ (x.type,x.name) for x in o.modifiers],"keys" if getattr(m,'shape_keys',None) else "")
