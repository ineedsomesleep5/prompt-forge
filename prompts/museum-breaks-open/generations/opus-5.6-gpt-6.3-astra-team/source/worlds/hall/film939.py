"""lilies 939..943: a sheet of pond water runs off the lens when the camera breaks out of the pond (ticket 27 Dec 00:03).  Load handler round shared/run.py: final/lilies.blend is only read, the change lives in memory.
Five small planes 6 cm before the lens, one per frame, seen by camera rays only (no shadow, no reflection, no light).  Shape of the water: tests/film939/film_####.npy from film939.shape.py.  Dry places are clear (transparent), 938 and 944 have no plane at all.
blender -b --factory-startup --python worlds/hall/film939.py -- --world lilies --blend final/lilies.blend --frames 939,940,941,942,943 --res-pct 100 --spp 64 ..."""
import bpy, sys, os, runpy
from bpy.app.handlers import persistent
R = "D:/Blender Videos/museum"; sys.path.insert(0, R+"/shared"); MA = 16/15; Z = .06; IOR = 3.
ABS = (4.8, 1.1, 3.9)
@persistent
def fix(*_):
    sc = bpy.context.scene; cam = sc.camera
    if not cam or "FILM_0939" in bpy.data.objects or not any(m.name.startswith("LL_") for m in bpy.data.materials): return
    from gate import E, node, out, put, vm, vec, xyz
    import gate, numpy as np
    # ---- haze and mist are made for camera rays only: a ray that went through the film (exactly one refraction, nothing else before) counts as one too
    done = 0
    for m in list(bpy.data.materials)+list(bpy.data.worlds):
        nt = m.node_tree
        if not nt: continue
        for lp in [n for n in nt.nodes if n.type == "LIGHT_PATH"]:
            ls = [l.to_socket for l in lp.outputs["Is Camera Ray"].links]
            if not ls: continue
            q = lambda k: E(nt, lp.outputs[k]); one = q("Transmission Depth").gt(.5)*(1-q("Transmission Depth").gt(1.5))*(1-q("Ray Depth").gt(1.5))*(1-q("Is Shadow Ray")); v = q("Is Camera Ray").max(one)
            for s_ in ls: nt.links.new(v.s, s_); done += 1
    for f in range(939, 944):
        a = np.load(R+"/worlds/hall/tests/film939/film_%04d.npy" % f).astype(np.float32); a[..., 3] = 1.; h, w = a.shape[:2]; im = bpy.data.images.new("FILM_%04d" % f, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
        m = bpy.data.materials.new("FILM_%04d" % f); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        t = node(nt, "ShaderNodeTexImage", {0: out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))}, extension="EXTEND", interpolation="Linear"); t.image = im; c = node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}); dx, dy, th = out(c, 0), out(c, 1), out(c, 2); lt = 1-((dx*dx+dy*dy)/.5625).min(1.)**2*.55      # steep edges let less light through
        # the wanted direction T = I + bend; the normal that makes one refraction (index IOR) turn I into T is I - IOR*T
        inc = out(node(nt, "ShaderNodeNewGeometry"), 4); I = vm(nt, "SCALE", inc, -1.); vt = lambda v: out(node(nt, "ShaderNodeVectorTransform", {0: v}, vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")); Io = xyz(nt, vm(nt, "NORMALIZE", vt(I)))
        T = vm(nt, "NORMALIZE", vec(nt, Io[0]/Io[2].abs()+dx, Io[1]/Io[2].abs()+dy, -1.)); N = vm(nt, "NORMALIZE", vm(nt, "SUBTRACT", vec(nt, *Io), vm(nt, "SCALE", T, IOR))); Nw = vm(nt, "NORMALIZE", out(node(nt, "ShaderNodeVectorTransform", {0: N}, vector_type="VECTOR", convert_from="OBJECT", convert_to="WORLD")))
        d = th.max(0); col = node(nt, "ShaderNodeCombineColor", {i: (d*-ABS[i]).exp()*lt for i in range(3)}).outputs[0]
        rf = node(nt, "ShaderNodeBsdfRefraction", {0: col, 1: 0., 2: IOR, "Normal": Nw.s if hasattr(Nw, "s") else Nw}); mx = node(nt, "ShaderNodeMixShader", {0: th.step(0., .0015), 1: node(nt, "ShaderNodeBsdfTransparent").outputs[0], 2: rf.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: mx.outputs[0]})
        L = cam.data.lens; hy = 18./L*Z*MA; hx = hy*.8; me = bpy.data.meshes.new(m.name); me.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
        for i, q_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q_
        me.materials.append(m); o = bpy.data.objects.new(m.name, me); sc.collection.objects.link(o); o.parent = cam; o.location = (0, 0, -Z)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False
        for k in (f-1, f, f+1): o.hide_render = o.hide_viewport = k != f; o.keyframe_insert("hide_render", frame=k); o.keyframe_insert("hide_viewport", frame=k)
        gate.set_interp(o, "CONSTANT", "hide")
    print("FILM939 in place, lens %.2f, clip %.4f, camera ray links %d, size %dx%d" % (cam.data.lens, cam.data.clip_start, done, w, h), flush=True)
if __name__ == "__main__":
    bpy.app.handlers.load_post.append(fix); runpy.run_path(R+"/shared/run.py", run_name="__main__")
