import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np
reset(); s = setup_render(w=1500, h=520, spp=14)
for k, i in enumerate(range(12, 24)):
    with bpy.data.libraries.load(P(f"work/ARMY/data/sashi_{i:03d}.blend")) as (a, b): b.objects = [n for n in a.objects if n.endswith("_0") or n.endswith("_1")]
    for o in b.objects: s.collection.objects.link(o); o.location = (k * .62, 0, -1.7 if o.name.endswith("_1") else 0); o.rotation_euler[2] = -1.571 + .5 * (k % 3 - 1); o["rnd"] = k / 12
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .58, .7, 1); bg.inputs[1].default_value = .6; area("K", (2, 5, 2), (3, 0, .5), 2, 400, (1, .6, .35))
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 8; camera((3.4, -10, .0), (3.4, 0, .05), 45); render("stills/ARMY/sashi.png")
