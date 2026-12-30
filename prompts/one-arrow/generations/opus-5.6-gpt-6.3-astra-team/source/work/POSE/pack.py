"""POSE: all dressed men -> one file publish/F_ALL.blend (one append instead of 21: Blender's append time grows with everything that is already in the scene)"""
import sys,time; sys.path.insert(0,'core'); from common import *; import fighters as FT
reset(); t=time.time(); N=[n for n in FT.men() if os.path.exists(P("publish",f"F_{n}.blend"))]
for n in N: append_collection(f"publish/F_{n}.blend",f"F_{n}")
print('PACK load %.0fs'%(time.time()-t))
# shared things once: node groups and materials that are the same in every man
def key(g): return g.name.rsplit('.',1)[0] if g.name[-4:-3]=='.' and g.name[-3:].isdigit() else g.name
def sig(nt): return (len(nt.nodes),len(nt.links),tuple(sorted((x.bl_idname,)+tuple(round(v,5) if isinstance(v,float) else tuple(round(q,5) for q in v) if s.type in('RGBA','VECTOR') else 0 for s in x.inputs for v in [getattr(s,'default_value',0)] if s.type in('VALUE','RGBA','VECTOR')) for x in nt.nodes)))
seen={}; k=0
for g in sorted(bpy.data.node_groups,key=lambda g:g.name):
    q=(key(g),sig(g))
    if q in seen: g.user_remap(seen[q]); k+=1
    else: seen[q]=g
seen={}; j=0
for m in sorted(bpy.data.materials,key=lambda m:m.name):
    if not m.node_tree: continue
    q=(key(m),sig(m.node_tree),tuple(sorted(x.node_tree.name for x in m.node_tree.nodes if x.type=='GROUP' and x.node_tree)),tuple(sorted(x.image.filepath for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image)))
    if q in seen: m.user_remap(seen[q]); j+=1
    else: seen[q]=m
bpy.data.orphans_purge(do_recursive=True); print('PACK merged',k,'groups',j,'materials; left',len(bpy.data.materials),len(bpy.data.node_groups),'images',len(bpy.data.images)); publish("F_ALL"); print('PACK %.0fs'%(time.time()-t))
