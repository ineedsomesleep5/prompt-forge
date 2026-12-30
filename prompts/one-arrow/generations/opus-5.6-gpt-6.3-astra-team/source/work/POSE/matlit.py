import sys; sys.path.insert(0,'core'); from common import *
reset()
for part in ("KABUTO","MASK","CUIRASS","SLEEVES","LEGS","HANDS"):
    with bpy.data.libraries.load(P("publish",part+".blend"),link=True) as (a,b): b.collections=[c for c in a.collections if 'HALF' not in c]
done=set()
for m in sorted(bpy.data.materials,key=lambda m:m.name):
    if not m.node_tree or m.name in done or not m.name.replace('_plain','')[-1] in 'AB' and not m.name.startswith(('KABUTO','MASK','KIT','LEGS')): continue
    done.add(m.name); L=[]
    for n in m.node_tree.nodes:
        for s in n.inputs:
            if s.type=='RGBA' and not s.is_linked and s.enabled and n.type!='BSDF_PRINCIPLED':
                v=[round(x,4) for x in s.default_value][:3]
                if v not in L and v!=[.5,.5,.5]: L.append(v)
        if n.type=='VALTORGB': L+=[[round(x,4) for x in e.color][:3] for e in n.color_ramp.elements]
    print(m.name,L)
