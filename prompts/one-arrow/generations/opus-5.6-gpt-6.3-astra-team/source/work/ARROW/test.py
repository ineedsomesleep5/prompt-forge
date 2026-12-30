"""macro views of one arrow in arrow space.  -- views=head,front,fea,.. arrow=A set=soot:1,frost:0 spp=48 scale=.5"""
import sys, os, glob; sys.path.insert(0, 'core')
from common import *
a = dict(x.split("=", 1) for x in args()); reset(); w, h = 1920, 1080; k = float(a.get("scale", .5)); s = setup_render(None, int(w * k), int(h * k), int(a.get("spp", 48)))
wd = bpy.data.worlds.new("W"); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); hd = glob.glob(P("assets/ph", a.get("hdri", "kloppenheim_02"), "*.[eh][xd]r"))[0]
e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hd); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(a.get("env", 1))
tag = a.get("arrow", "A"); c = append_collection("publish/ARROW.blend", "ARROW_" + tag)
for o in c.all_objects:
    o.rotation_euler = (math.radians(float(a.get("roll", 62))), 0, 0)
    for q in a.get("set", "").split(","):
        if q: o[q.split(":")[0]] = float(q.split(":")[1]); o.update_tag()
area("FIREL", (1.5, -.6, .3), (0, 0, 0), .5, 6, (1, .42, .12)); area("SKY", (.2, .8, 1.2), (-.3, 0, 0), .8, 8, (.75, .88, 1))
V = dict(head=((.03, -.16, .06), (-.045, 0, 0), 60, 8), front=((.15, -.06, .035), (-.03, 0, 0), 45, 16), edge=((-.02, -.05, .05), (-.035, .004, 0), 60, 11), neck=((-.06, -.09, .03), (-.10, 0, 0), 60, 11), mid=((-.22, -.13, .04), (-.30, 0, 0), 50, 8), fea=((-.80, -.20, .08), (-.92, 0, .0), 50, 8), nock=((-1.06, -.06, .05), (-.965, 0, .0), 50, 11), all=((-.3, -1.0, .2), (-.5, 0, 0), 30, 8), back=((-1.25, -.10, .06), (-.8, 0, 0), 35, 8))
for v in a.get("views", "head,front,fea").split(","):
    l, t, f, fs = V[v]; o = camera(l, t, f, fs, name="C_" + v); render(P("stills/ARROW", f"{a.get('tag','t')}_{tag}_{v}.png"))
