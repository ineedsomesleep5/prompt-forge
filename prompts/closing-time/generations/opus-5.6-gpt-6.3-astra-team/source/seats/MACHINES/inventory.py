"""Read-only inventory of a pinned section at the proof frame. Only writes MACHINES diagnostics."""
import bpy,sys,json,math,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=bpy.context.scene
k=Path(bpy.data.filepath).stem[-1]
f={'C':385,'D':480}[k]
s.frame_set(f)
# Match the render stack in memory. No file changes. The only extra stacks on v2
# are a TRIANGULATE on wheelchair and SUBSURF on trashbags.
mm=[]
for obj in s.objects:
    for mod in obj.modifiers:
        if mod.show_render!=mod.show_viewport or getattr(mod,'levels',0)!=getattr(mod,'render_levels',getattr(mod,'levels',0)):
            mm.append([obj.name,mod.type,mod.show_render,mod.show_viewport,getattr(mod,'render_levels',None)])
            mod.show_viewport=mod.show_render
            if mod.type=='SUBSURF':mod.levels=mod.render_levels
deps=bpy.context.evaluated_depsgraph_get()
imgs={};nodes={}
def ntree(nt,seen):
    result=set()
    if not nt or nt in seen:return result
    seen.add(nt)
    for n in nt.nodes:
        if n.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and n.image:result.add(n.image.name)
        if n.type=='GROUP':result.update(ntree(n.node_tree,seen))
    return result
for m in bpy.data.materials:
    nodes[m.name]=list(ntree(m.node_tree,set()))
for i in bpy.data.images:
    if i.source not in ('FILE','GENERATED'):continue
    loaded=i.has_data
    w,h=i.size[:];ch=i.channels;bits=32 if i.is_float else 8
    imgs[i.name]=dict(w=w,h=h,ch=ch,bits=bits,depth=i.depth,users=i.users,decoded=w*h*ch*bits/8/1048576,packed=(i.packed_file.size if i.packed_file else 0)/1048576,preloaded=loaded)
    if not loaded and i.packed_file and not i.is_dirty:i.buffers_free()
print('IMAGES',len(imgs),sum(i['decoded'] for i in imgs.values()),'MiB',flush=True)
objs=[];counts={};mats=collections.defaultdict(set);seen={};groups=collections.Counter()
def add(e,mw,instance=False,hidden=False):
    o=e.original
    if o.type not in ('MESH','FONT','CURVE','SURFACE','META','VOLUME','POINTCLOUD','CURVES'):return
    data=e.data
    if not data:return
    uid=str(data.as_pointer())
    if uid not in counts:
        geo=data;temp=False
        if not isinstance(data,bpy.types.Mesh):
            try:geo=e.to_mesh();temp=True
            except:geo=None
        if geo:
            ntri=len(geo.loop_triangles);verts=len(geo.vertices);edges=len(geo.edges);loops=len(geo.loops);faces=len(geo.polygons)
            extra=0
            sz=dict(FLOAT_VECTOR=12,FLOAT2=8,FLOAT_COLOR=16,INT=4,INT8=1,BOOLEAN=1,BYTE_COLOR=4,FLOAT=4)
            for a in geo.attributes:
                if a.name in ('position','.edge_verts','.corner_vert','.corner_edge','material_index'):continue
                extra+=len(a.data)*sz.get(a.data_type,4)
            est=(12*verts+8*edges+8*loops+8*faces+extra)/1048576
            counts[uid]=[ntri,verts,edges,loops,faces,round(est,5),data.name]
        else:counts[uid]=[0,0,0,0,0,0,data.name]
        if temp:e.to_mesh_clear()
    bbox=e.bound_box
    if bbox is None:return
    from mathutils import Vector
    corners=[mw@Vector(p) for p in bbox]
    lo=[round(min(p[i] for p in corners),5) for i in range(3)]
    hi=[round(max(p[i] for p in corners),5) for i in range(3)]
    coll=o.users_collection[0].name if o.users_collection else '-'
    hidden=hidden or o.hide_render or (o.users_collection and all(c.hide_render for c in o.users_collection))
    materials=[slot.material.name for slot in e.material_slots if slot.material]
    for m in materials:mats[m].add(o.name)
    rec=dict(name=o.name,group=coll,uid=uid,instance=bool(instance),hidden=bool(hidden),lo=lo,hi=hi,mats=materials,mods=[(m.type,m.show_render,m.show_viewport) for m in o.modifiers],source=o.data.name,kind=o.type,vis=[o.visible_camera,o.visible_glossy],active=bool(o.animation_data or o.parent and o.parent.animation_data))
    objs.append(rec)
    if not hidden and uid not in seen:
        seen[uid]=o.name;groups[coll]+=counts[uid][0]
hit=set()
for inst in deps.object_instances:
    ob=inst.object
    hit.add(ob.original.name)
    add(ob,inst.matrix_world,inst.is_instance)
for o in bpy.data.objects:
    if o.name not in hit:
        add(o.evaluated_get(deps),o.matrix_world,False,o.hide_render or o.name not in s.objects)
report=dict(k=k,frame=f,images=imgs,tex={k:v for k,v in nodes.items() if v},meshes=counts,objects=objs,nScene=len(s.objects),nAll=len(bpy.data.objects),geo=dict(groups),modMismatch=[o.name for o in s.objects if any(m.show_render!=m.show_viewport or getattr(m,'levels',0)!=getattr(m,'render_levels',getattr(m,'levels',0)) for m in o.modifiers)])
report['modMismatch']=mm
label=Path(bpy.data.filepath).parent.name
out=HERE/'tests'/(('inventory_' if label=='v2' else label+'_')+k+'.json')
out.write_text(json.dumps(report))
print('TOTAL',len(objs),'unique',len(counts),'mods',len(report['modMismatch']),'instances',sum(o['instance'] for o in objs),'hidden',sum(o['hidden'] for o in objs))
print('GROUPS',groups.most_common(25))
print('HEAVY',sorted([(q[0],q[6]) for q in counts.values()],reverse=True)[:15])
print('TEXTURES',sorted([(i,round(t['decoded'],2),round(t['packed'],2)) for i,t in imgs.items()],key=lambda a:-a[1])[:40])
