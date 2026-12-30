"""real men from behind and from the front, unposed: t_back.py -- ids (kinds or actor names)   -> stills/ARMY/back.png"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, parts as Q, amats, soldier as SO; from soldier import tomesh, outfit, assemble, snowcap, ACT
a = args(); reset(); s = setup_render(w=1920, h=1040, spp=16); m = amats.all_(); N = len(a)
for j, x in enumerate(a):
    if x in ACT: b, ov = ACT[x][0], ACT[x][1]; i0 = [k for k, w in enumerate(SO.WHO) if w[0] == "B"][0]; o = dict(outfit(i0), **b); o.update(c1=SO.CLO["B"][2], c2=SO.CLO["B"][6], c3=SO.CLO["B"][3]); o.update(ov)
    else: o = outfit(int(x))
    mb, info = assemble(o, m, 0); V = np.concatenate(mb.v); F = np.concatenate(mb.f); uv = np.concatenate(mb.uv); mi = np.concatenate(mb.m); mats = list(mb.mats); sv, sf, sd = snowcap(V, F, o["seed"], o["snow"], cell=.0045); mats.append(m['snow']); n = len(V)
    at = dict(rco=np.r_[V, sv], pc=np.r_[np.concatenate(mb.c), np.full((len(sv), 3), .75)], wear=np.r_[np.concatenate(mb.w), sd], rnd=np.r_[np.concatenate(mb.r), np.zeros(len(sv))], cuv=np.r_[np.c_[uv, uv[:, :1] * 0], np.c_[sv[:, :2], sv[:, 0] * 0]], oz=np.r_[V, sv][:, 2])
    me = tomesh(f"h{j}", np.r_[V, sv], np.r_[F, sf + n], np.r_[mi, np.full(len(sf), len(mats) - 1)], mats, at); print(x, o["hat"], o["hv"], o["back"], len(F), len(sf), flush=True)
    for b in (0, 1): ob = bpy.data.objects.new(f"h{j}{b}", me); ob["rnd"] = (j * .37) % 1; ob["dk"] = 0.; ob.location = ((j % 6) * .74, 0, -(j // 6) * .60 - b * 1.2 * (1 if N > 6 else .5)); ob.rotation_euler[2] = (np.pi if b else 0) + .3 * (j % 3 - 1); s.collection.objects.link(ob)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .58, .7, 1); bg.inputs[1].default_value = .45; area("K", (6, 3, 3), (1.8, 0, 1.), 1.5, 420, (1, .62, .36)); area("F", (-3, 5, 3), (1.8, 0, 1.), 2, 90, (.7, .8, 1))
# only the upper third of every man
for o in list(s.collection.objects):
    if o.type == 'MESH':
        import bmesh; me = o.data
        if me.users > 0 and not me.get("cut"): bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 1.28 or abs(v.co.x) > .36], context='VERTS'); bm.to_mesh(me); bm.free(); me["cut"] = 1
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 12; hh = 2.4 if N > 6 else 1.2; camera((1.85, 9, 1.52 - hh / 2 + .28), (1.85, 0, 1.52 - hh / 2 + .28), 72 if N > 6 else 74); render('stills/ARMY/back.png')
