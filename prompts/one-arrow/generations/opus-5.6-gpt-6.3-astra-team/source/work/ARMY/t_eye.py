import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, parts as Q, amats; from soldier import tomesh
reset(); s = setup_render(w=900, h=420, spp=16); m = amats.all_()
for j, seed in enumerate((124, 133)):
    mb = Q.PB(); Q.head(mb, m, (.10, .03, .025), seed, 0); V = np.concatenate(mb.v); uv = np.concatenate(mb.uv); me = tomesh("h", V, np.concatenate(mb.f), np.concatenate(mb.m), mb.mats, dict(rco=V, pc=np.concatenate(mb.c), wear=np.concatenate(mb.w), rnd=np.concatenate(mb.r), cuv=np.c_[uv, uv[:, :1] * 0], oz=V[:, 2])); o = bpy.data.objects.new("h", me); o["rnd"] = .5; o.location.x = j * .2; s.collection.objects.link(o)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.8, .85, 1, 1); bg.inputs[1].default_value = .8
area("K", (.4, -1, 2.0), (.1, -.1, 1.64), .3, 12, (1, .9, .8)); camera((.1, -.62, 1.645), (.1, 0, 1.632), 62)
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 8; render("stills/ARMY/eye.png")
