"""SCENE --python work/ASM/p_grain.py -- R04 [test 337] [save]   the finest powder (point cloud, slow on the card) becomes the same grains as little round meshes"""
import bpy,sys,os,json,time; ROOT=os.getcwd(); sys.path[:0]=[ROOT+"/render",ROOT+"/core"]
a=sys.argv[sys.argv.index("--")+1:]; sec=a[0]; s=bpy.context.scene
def one(g):
    N,L=g.nodes,g.links; ra=next(n for n in N if n.type=="SET_POINT_RADIUS"); src=ra.inputs[0].links[0].from_socket; rad=ra.inputs["Radius"].links[0].from_socket; out=[l.to_socket for l in ra.outputs[0].links]
    ico=N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value=1.04; ico.inputs["Subdivisions"].default_value=2; sm=N.new("GeometryNodeSetShadeSmooth"); L.new(ico.outputs["Mesh"],sm.inputs[0]); sm.inputs["Shade Smooth"].default_value=True
    ip=N.new("GeometryNodeInstanceOnPoints"); L.new(src,ip.inputs["Points"]); L.new(sm.outputs[0],ip.inputs["Instance"]); c=N.new("ShaderNodeCombineXYZ"); [L.new(rad,c.inputs[i]) for i in range(3)]; L.new(c.outputs[0],ip.inputs["Scale"]); re=N.new("GeometryNodeRealizeInstances"); L.new(ip.outputs[0],re.inputs[0]); [L.new(re.outputs[0],o) for o in out]; N.remove(ra)
def count(f):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); r={}
    for o in s.objects:
        if o.name.startswith("CAM_FLY") and "grain" in o.name:
            g=o.evaluated_get(dg).evaluated_geometry(); r[o.name]=(o.hide_render,len(g.pointcloud.points) if g.pointcloud else 0,len(g.mesh.polygons) if g.mesh else 0,"blur",o.cycles.use_motion_blur)
    return r
FR=[int(x) for x in a[a.index("test")+1].split(",")] if "test" in a else []
for f in FR or [337]: print("CNT before",f,count(f),flush=True)
def shots(tag):
    import finalset,farm; finalset.apply(s,{**farm.table(sec,{}),"samples":int(os.environ.get("SPP","32"))}); SH=json.loads(s["shutter"]); r=s.render; os.makedirs("work/ASM/grain",exist_ok=True)
    for f in FR: s.frame_set(f); r.motion_blur_shutter=SH[str(f)]; r.filepath=f"{ROOT}/work/ASM/grain/{sec}_{f:04d}_{tag}.exr"; t=time.time(); bpy.ops.render.render(write_still=True); print("SHOT",tag,f,round(time.time()-t,1),flush=True)
gs=[g for g in bpy.data.node_groups if g.type=="GEOMETRY" and g.name.startswith("CAM_fly_") and any(n.type=="SET_POINT_RADIUS" for n in g.nodes)]; print("GROUPS",[g.name for g in gs])
for g in gs: one(g)
for f in FR or [337]: print("CNT after",f,count(f),flush=True)
if FR: shots("mesh")
if "save" in a:
    tmp=os.path.abspath(f"render/scenes/{sec}_tmp{os.getpid()}.blend"); bpy.ops.wm.save_as_mainfile(filepath=tmp,compress=True,copy=True,relative_remap=False); os.replace(tmp,f"render/scenes/{sec}.blend"); print("SAVED",sec,os.path.getsize(f"render/scenes/{sec}.blend"))
