import sys; sys.path.insert(0,'core'); from common import *
reset(); seen={}
for part in ("KABUTO","MASK","CUIRASS","SLEEVES","LEGS","HANDS","KATANA_LITE"):
    with bpy.data.libraries.load(P("publish",part+".blend"),link=True) as (a,b): b.collections=[c for c in a.collections if 'HALF' not in c]
def desc(s):
    if s.is_linked: n=s.links[0].from_node; return n.type+':'+(n.node_tree.name if n.type=='GROUP' and n.node_tree else n.name)
    v=s.default_value
    try: return str([round(x,3) for x in v])
    except TypeError: return str(round(v,3))
for m in sorted(bpy.data.materials,key=lambda m:(m.library.filepath if m.library else '',m.name)):
    if not m.node_tree: continue
    ps=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']; gr=[n.node_tree.name for n in m.node_tree.nodes if n.type=='GROUP' and n.node_tree]
    print(os.path.basename(m.library.filepath) if m.library else '',m.name,len(m.node_tree.nodes),'groups',gr,'IMG',[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image][:3])
    for p in ps: print('     base',desc(p.inputs['Base Color']),'rough',desc(p.inputs['Roughness']),'metal',desc(p.inputs['Metallic']),'coat',desc(p.inputs['Coat Weight']),desc(p.inputs['Coat Roughness']))
