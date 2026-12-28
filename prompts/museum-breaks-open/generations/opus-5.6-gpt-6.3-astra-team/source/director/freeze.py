r"""Freeze a world: worlds/<w>/<w>.blend -> final/<w>.blend, packed, full settings.  blender -b --factory-startup --threads 8 --python director/freeze.py -- <world> [source.blend]
Exit code 0 only if: 0 unpacked images, no libraries, no caches, only plates external and relative, camera + contract lens ok, no drivers that need scripts."""
import sys, os, shutil
import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
R = "D:/Blender Videos/museum"; sys.path.insert(0, R+"/shared"); import bpy, look, ramgate; ramgate.enter(heavy=False)
a = sys.argv[sys.argv.index("--")+1:]; W = a[0]; src = a[1] if len(a) > 1 else f"{R}/worlds/{W}/{W}.blend"; dst = (os.environ.get("FREEZE_DIR") or f"{R}/final")+f"/{W}.blend"; bad = []
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False); s = bpy.context.scene; s.render.engine = "CYCLES"; look.apply(s, W, None, True);
for i in bpy.data.images:                                                     # the published file itself: does its own plate path lead anywhere?
    if "/plates/" in i.filepath.replace("\\", "/") and not os.path.exists(bpy.path.abspath(i.filepath)): print("WARN path in the published file leads nowhere (pink ball outside r.mjs): %s -> %s" % (i.name, os.path.normpath(bpy.path.abspath(i.filepath))))
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True, copy=False)          # save first: relative paths need a home
for i in bpy.data.images:                                                     # finals read final/plates, relative to the file
    p = i.filepath.replace("\\", "/")
    if "/plates/" in p: i.filepath = "//plates/"+p.split("/plates/")[1].replace("_test/", "")
C = os.path.dirname(os.path.abspath(src)).replace("\\", "/")+"/cache"; used = False                                      # allowed baked caches travel along as final/cache_<world>/
for q in (*bpy.data.images, *bpy.data.cache_files, *bpy.data.volumes):
    p = os.path.normpath(bpy.path.abspath(q.filepath)).replace("\\", "/")
    if p.lower().startswith(C.lower()+"/"): q.filepath = "//cache_%s/" % W+p[len(C)+1:]; used = True; print("CACHE", q.name, q.filepath)
def strings():                                                                # paths written as text inside geometry nodes (hall, storm: simulation files, one per frame)
    for g in bpy.data.node_groups:
        for n in g.nodes:
            if n.bl_idname == "FunctionNodeInputString": yield g.name+"/"+n.name, n, "string"
            for k in n.inputs:
                if k.type == "STRING" and not k.is_linked: yield g.name+"/"+n.name+"/"+k.name, k, "default_value"
for nm, h, k in strings():
    v = getattr(h, k).replace("\\", "/")
    if v.startswith("//cache/"): setattr(h, k, "//cache_%s/" % W+v[8:]); used = True; print("CACHE TEXT", nm, getattr(h, k))
    elif (v.startswith("//") and not v.startswith("//cache_%s/" % W)) or v[1:3] == ":/": bad.append(("PATH in a text node", nm, v))
if used:
    D = os.path.join(os.path.dirname(dst), "cache_"+W); shutil.rmtree(D+".new", ignore_errors=True); shutil.copytree(C, D+".new"); shutil.rmtree(D, ignore_errors=True); os.replace(D+".new", D)
    mb = sum(os.path.getsize(os.path.join(a_, f_)) for a_, _, fs_ in os.walk(D) for f_ in fs_)/1e6; print("CACHE copied %.0f MB" % mb)
    if mb > 4000: bad.append(("CACHE too big", "%.0f MB" % mb))
bad += look.pack(W)
for owner in (*bpy.data.materials, *bpy.data.node_groups, *bpy.data.worlds, *bpy.data.lights):      # a picture sequence whose player has default values asks for p_0100.exr = magenta (adam, 26 Dec)
    nt = owner if isinstance(owner, bpy.types.NodeTree) else getattr(owner, "node_tree", None)
    for n in (nt.nodes if nt else []):
        im = getattr(n, "image", None)
        if im and im.source == "SEQUENCE":
            u = n.image_user; print("SEQUENCE", owner.name, n.name, im.name, "start", u.frame_start, "length", u.frame_duration, "offset", u.frame_offset)
            if "gate_X" in im and (u.frame_duration != 30 or u.frame_start != im["gate_X"]-30): bad.append(("SEQUENCE player has wrong values", owner.name, n.name, u.frame_start, u.frame_duration))
for t in bpy.data.texts:
    if t.use_module: bad.append(("TEXT MODULE", t.name))
for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.node_groups, bpy.data.cameras, bpy.data.lights, bpy.data.worlds, bpy.data.scenes, bpy.data.shape_keys, bpy.data.curves):
    for i in coll:
        for h in (i, getattr(i, "node_tree", None)):
            ad = h and h.animation_data
            for d in (ad.drivers if ad else []):
                e = d.driver.expression
                if d.driver.type == "SCRIPTED" and not d.driver.is_simple_expression: bad.append(("DRIVER needs script", i.name, d.data_path, e[:60]))
for m in bpy.data.objects:
    for md in m.modifiers:
        if md.type in {"FLUID", "CLOTH", "SOFT_BODY", "PARTICLE_SYSTEM", "DYNAMIC_PAINT", "MESH_CACHE"}: bad.append(("SIM/CACHE", m.name, md.type))
if bpy.app.handlers.frame_change_pre or bpy.app.handlers.frame_change_post: bad.append(("HANDLERS (lost on reload)", len(bpy.app.handlers.frame_change_pre)))
cam = s.camera
if not cam: bad.append(("NO CAMERA",))
else:
    a0, b0 = look.RANGE[W]; F = [a0-30, a0-15, a0-1, a0, a0+15, b0-29, b0]
    for f in F:
        s.frame_set(f); c = s.camera.data
        print("CAM f%d lens %.2f sensor %.1f fit %s dof %s" % (f, c.lens, c.sensor_width, c.sensor_fit, c.dof.use_dof))
        if (f not in (a0+15, b0-29) and abs(c.lens-24) > .25) or abs(c.sensor_width-36) > .01: bad.append(("LENS at join", f, round(c.lens, 2), c.sensor_width))      # .25 mm = 1 %, less than one frame of flight (adam 1200: 23.84); after the join a smooth zoom is allowed
    lz = {}
    for f in range(a0-4, a0+18): s.frame_set(f); lz[f] = s.camera.data.lens
    st = {f: 100*(lz[f]/lz[f-1]-1) for f in lz if f-1 in lz}; print("LENS CURVE f%d-%d: %s | biggest change of the zoom from one frame to the next %.2f %%" % (a0-4, a0+17, " ".join("%.1f" % v for v in lz.values()), max(abs(st[f]-st[f-1]) for f in st if f-1 in st)))
    if True:                                                           # the early finals (up to X-31) may only be rendered if no plate is visible there
        G = {m.name for m in bpy.data.materials if m.node_tree and any(n.type == "GROUP" and n.node_tree and "gate_X" in n.node_tree for n in m.node_tree.nodes)}; users = [o for o in s.objects if o.type == "MESH" and any(q.material and q.material.name in G for q in o.material_slots)]
        if not users: bad.append(("NO GATE in the scene",))
        for f in (a0, (a0+b0)//2, b0-30):
            s.frame_set(f); v = [o.name for o in users if not o.hide_render]
            if v: print("WARN plate already visible at f%d: %s  -> no early frames for this world (final/early.json)" % (f, v[:4])); break
        lo, hi = a0-1, b0                                             # first frame that shows a plate (it opens once and stays open)
        while hi-lo > 1:
            m = (lo+hi)//2; s.frame_set(m); lo, hi = (lo, m) if any(not o.hide_render for o in users) else (m, hi)
        print("GATE VISIBLE FROM f%d -> frames %d-%d need no plates of the next world" % (hi, a0, hi-1))
        for f in range(b0-6, b0+1):                                   # the picture must not come nearer than the camera can see (starry 687-690, 26 Dec)
            s.frame_set(f); M = s.camera.matrix_world.inverted()
            for o in users:
                if o.hide_render or "gate_X" not in o: continue
                d = -(M @ o.matrix_world.translation).z; print("GATE f%d distance %.4f clip_start %.4f" % (f, d, s.camera.data.clip_start))
                if d < s.camera.data.clip_start*1.3: bad.append(("CLIP cuts the window", f, round(d, 4), round(s.camera.data.clip_start, 4)))
        s.frame_set(b0)
        if users and all(o.hide_render for o in users): bad.append(("GATE hidden at X-1",))
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
IMP = {"GeometryNodeImportVDB", "GeometryNodeImportPLY", "GeometryNodeImportOBJ", "GeometryNodeImportSTL", "GeometryNodeImportText"}
sim = [(o, m) for o in s.objects for m in o.modifiers if m.type == "NODES" and m.node_group and any(n.bl_idname in IMP for n in m.node_group.nodes)]
if sim:                                                                       # does every frame find its simulation file? (storm 1713-1715 had none, 26 Dec). Only the import is evaluated, the file on disk is already saved and stays as it is
    for o in s.objects:
        for m in o.modifiers:
            if (o, m) not in sim: m.show_viewport = False
    for g in {m.node_group for _, m in sim}:
        go = next(n for n in g.nodes if n.type == "GROUP_OUTPUT"); im = next(n for n in g.nodes if n.bl_idname in IMP); g.links.new(im.outputs[0], next(k for k in go.inputs if k.type == "GEOMETRY"))
    miss, seen_ = {}, 0
    for f in range(look.PLATES[W][0], look.RANGE[W][1]+1):
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o, m in sim:
            if o.hide_render: continue
            seen_ += 1; q = o.evaluated_get(dg).evaluated_geometry(); n = sum((len(q.mesh.vertices) if q.mesh else 0, len(q.pointcloud.points) if q.pointcloud else 0, 1 if q.volume else 0))
            if not n: miss.setdefault(o.name, []).append(f)
    print("SIMULATION FILES looked at %d times, objects %s" % (seen_, sorted({o.name for o, _ in sim})))
    if not seen_: bad.append(("SIMULATION FILES never visible, the check saw nothing",))
    for k, v in miss.items(): bad.append(("SIMULATION FILE missing", k, "%d frames: %s" % (len(v), v[:12])))
if not bad and users and not os.environ.get("FREEZE_DIR"):      # tell the final lanes which frames need no plates of the next world
    import json; ep = R+"/final/early.json"; e = json.load(open(ep)) if os.path.exists(ep) else {}; e[W] = [[a0, hi-1]] if hi > a0 else []
    json.dump(e, open(ep+".tmp", "w")); os.replace(ep+".tmp", ep); print("EARLY", e)
print("FREEZE %s %.0f MB problems: %d" % (W, os.path.getsize(dst)/1e6, len(bad)))
for b in bad: print("PROBLEM", b)
sys.stdout.flush(); os._exit(1 if bad else 0)
