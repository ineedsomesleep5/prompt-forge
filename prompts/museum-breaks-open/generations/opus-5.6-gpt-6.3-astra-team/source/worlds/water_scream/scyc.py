"""Blender side: loads base.blend, puts the water meshes of the frame in, renders linear EXR + depth.
blender -b --factory-startup --threads 8 --python wcyc.py -- --frames 169 --dir <mesh folder> --out <folder> --pct 50 --spp 32 [--world wave]"""
import bpy, sys, os, time, argparse, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WW = os.path.join(os.path.dirname(HERE), "water_wave"); sys.path[:0] = [HERE, WW, r"D:\Blender Videos\museum\shared"]
import ramgate; ramgate.enter()
import look
p = argparse.ArgumentParser(); p.add_argument("--frames"); p.add_argument("--dir"); p.add_argument("--out"); p.add_argument("--pct", type=int, default=50); p.add_argument("--spp", type=int, default=32); p.add_argument("--crop"); p.add_argument("--wait", type=int, default=0); p.add_argument("--blend", default=os.path.join(HERE, "base.blend")); a = p.parse_args(sys.argv[sys.argv.index("--")+1:])
bpy.context.preferences.system.memory_cache_limit = 256; bpy.ops.wm.open_mainfile(filepath=a.blend, load_ui=False); s = bpy.context.scene; look.gpu(s); look.apply(s, "scream", a.spp, True)
try: import gate; gate.ROOT = r"D:\Blender Videos\museum\final"; print("GATE", gate.refresh("scream"))
except Exception as e: print("GATE", e)
from wv_lib import N, mat, mout, key, image, tex, obj
import wv_mats as M
import wmat
M.fog = lambda n, w, lam=0: w
def ringmat():
    """the old sheet's own material, and the new water laid over it by the attribute mx"""
    old = bpy.data.materials["SC_water"].copy(); old.name = "SC_rings"; nt = old.node_tree; out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output); src = out.inputs[0].links[0].from_socket; got = []
    m0, o0 = wmat.mat, wmat.mout; wmat.mat = lambda name: (old, N(nt)); wmat.mout = lambda n, sh: got.append(sh); wmat.water("SC_rings", two=True); wmat.mat, wmat.mout = m0, o0
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "mx"; mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(at.outputs["Fac"], mix.inputs[0]); nt.links.new(src, mix.inputs[1]); sh = got[0]; nt.links.new(sh.outputs[0] if hasattr(sh, "outputs") else sh, mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0]); return old
MATS = dict(ring=ringmat()); C0 = s.collection
def nowin(X30=391):
    """the picture in the exit gate stays hidden (for the soft opening at 391, as director\\work\\nowin.py)"""
    W = []
    for o in bpy.data.objects:
        ad = o.animation_data
        if o.type != "MESH" or not ad or not ad.action or not any(q in o.name.lower() for q in ("win", "gate")): continue
        C = [c for l in ad.action.layers for st in l.strips for b in st.channelbags if b.slot == ad.action_slot for c in b.fcurves if c.data_path in ("hide_render", "hide_viewport")]
        if any(c.data_path == "hide_render" and c.evaluate(X30-1) > .5 and c.evaluate(X30) < .5 for c in C):
            for c in C: c.mute = True
            o.hide_render = True; W.append(o.name)
    print("NOWIN hidden", W, flush=True); assert len(W) == 1, W
def put(name, d, m):
    """mesh from arrays: V, F (triangles), attributes"""
    me = bpy.data.meshes.new(name); V, F = d["V"], d["F"]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32)*F.shape[1]); me.shade_smooth()
    for k in d:
        if k in ("V", "F"): continue
        v = d[k].astype(np.float32); t = me.attributes.new(k, "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT", "POINT"); t.data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
    me.update(calc_edges=True); me.materials.append(m); o = bpy.data.objects.new(name, me); C0.objects.link(o); return o
def points(name, d, m):
    me = bpy.data.pointclouds.new(name); me.resize(len(d["V"])); me.attributes["position"].data.foreach_set("vector", d["V"].ravel()); r = me.attributes.get("radius") or me.attributes.new("radius", "FLOAT", "POINT"); r.data.foreach_set("value", d["R"].astype(np.float32)); me.materials.append(m); o = bpy.data.objects.new(name, me); C0.objects.link(o); return o
def parts(q):
    """every pass is its own part of the file"""
    import OpenImageIO as oi; e = oi.ImageInput.open(q); r_ = {}; i = 0
    while e.seek_subimage(i, 0): sp = e.spec(); r_[" ".join(sp.channelnames)] = e.read_image(i, 0, 0, sp.nchannels, "float"); i += 1
    e.close(); return r_
vl = s.view_layers[0]; vl.use_pass_z = True; r = s.render; r.use_compositing = False
if a.crop: x, y, w, h = (float(v) for v in a.crop.split(",")); r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x/1440, (x+w)/1440, 1-(y+h)/1800, 1-y/1800
os.makedirs(a.out, exist_ok=True); mine = []
for f in [int(q) for q in a.frames.split(",")]:
    t0 = time.time(); fn = os.path.join(a.dir, "m_%04d.npz" % f)
    while a.wait and not os.path.exists(fn):
        if os.path.exists(os.path.join(a.dir, "STOP")): raise SystemExit(0)
        if time.time()-t0 > a.wait: raise SystemExit("NO MESH "+fn)
        time.sleep(.3)
    for o in mine: q = o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(q, bpy.types.Mesh) else bpy.data.pointclouds).remove(q)
    mine = []; z = np.load(fn); keys = sorted({k.split("/")[0] for k in z.files})
    for k in keys:
        d = {q.split("/")[1]: z[q] for q in z.files if q.startswith(k+"/")}
        if k.startswith("P_"): mine.append(points("WW_"+k, d, MATS[k[2:].split("-")[0]]))
        elif len(d["F"]): mine.append(put("WW_"+k, d, MATS[k.split("-")[0]]))
        if k.endswith("-far"): mine[-1].visible_camera = False
    r.resolution_percentage = a.pct; s.cycles.samples = a.spp; s.cycles.adaptive_min_samples = min(a.spp, 24); s.frame_set(f); look.frame_look(s, "scream", f); wmat.frame(s, f); t1 = time.time(); q = os.path.join(a.out, "c_%04d.exr" % f); i = r.image_settings; i.media_type = "MULTI_LAYER_IMAGE"; i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "32"; i.exr_codec = "ZIP"; r.use_file_extension = False; r.filepath = q; bpy.ops.render.render(write_still=True); t2 = time.time()
    I = bpy.data.images["Render Result"]; i.media_type = "IMAGE"; look.png(s); I.save_render(os.path.join(a.out, "c_%04d.png" % f), scene=s)
    A = parts(q); os.remove(q); c_ = next(A[k] for k in A if "Combined" in k); zz = next(A[k] for k in A if "Depth" in k); np.save(q[:-4]+"_t.npy", np.concatenate([c_[..., :3], zz[..., :1]], -1).astype(np.float32)); os.replace(q[:-4]+"_t.npy", q[:-4]+".npy")
    print("FRAME %d load %.1fs render %.1fs save %.1fs, %s" % (f, t1-t0, t2-t1, time.time()-t2, [(o.name, len(o.data.vertices) if hasattr(o.data, "vertices") else len(o.data.points)) for o in mine]), flush=True)
