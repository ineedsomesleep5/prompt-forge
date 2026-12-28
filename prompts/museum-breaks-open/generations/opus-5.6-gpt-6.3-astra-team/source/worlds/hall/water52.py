"""hall 50..90: the flood gets ripples of three sizes, torn foam and light (repair ticket 26 Dec 23:40).  Load handler round shared/run.py: final/hall.blend is only read, the change lives in memory.
Everything hangs on one number W: 0 up to frame 49, 1 from 52 to 76, then slowly down, 0 from 91.  With W = 0 the water is the old one, number for number.  Shapes, drops, camera, timing and all other objects are not touched.
blender -b --factory-startup --python worlds/hall/water52.py -- --world hall --blend final/hall.blend --frames 60,68 ..."""
import bpy, sys, os, runpy
from bpy.app.handlers import persistent
R = "D:/Blender Videos/museum"; sys.path.insert(0, R+"/shared")
KW = ((49, 0.), (50, .3), (51, .65), (52, 1.), (76, 1.), (91, 0.))      # long way out: with 86..91 the water would fall from brightness 119 to 29 in five frames (measured), a flash
A = dict(chop=.085, rip=.042, fine=.0080, base=.18, crest=.34, f0=.24, foam=.010, hg=.60, body=.70, edge=.20, amb=.013, thin=.045, hol=.010, lamp=85., white=1.)
A.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("W52", "").split(",") if "=" in k})
@persistent
def fix(*_):
    m = bpy.data.materials.get("HL_flood"); o = bpy.data.objects.get("HL_flood")
    if not m or not o or "w52" in m: return
    m["w52"] = 1
    from gate import E, node, out, put, vm, vec, xyz
    import gate, numpy as np
    from mathutils import Vector
    def keyed(nt, name, fn, f0=48, f1=92):
        n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name
        for f in range(f0, f1+1): n.outputs[0].default_value = fn(f); n.outputs[0].keyframe_insert("default_value", frame=f)
        gate.set_interp(nt, "LINEAR", 'nodes["%s"]' % name); return E(nt, n.outputs[0])
    wf = lambda f: float(np.interp(f, [k[0] for k in KW], [k[1] for k in KW]))
    # ---- mesh: how far does the surface stand out of its own neighbourhood (+ crest, - hollow), metres
    g = o.modifiers[0].node_group; sm = [n for n in g.nodes if n.type == "SET_MATERIAL"][0]; src = sm.inputs[0].links[0].from_socket
    P = out(node(g, "GeometryNodeInputPosition")); bl = node(g, "GeometryNodeBlurAttribute", {"Iterations": 14, "Weight": 1.}, data_type="FLOAT_VECTOR"); g.links.new(P.s, next(i for i in bl.inputs if i.name == "Value" and i.enabled)); Q = E(g, next(q for q in bl.outputs if q.enabled))
    cu = vm(g, "DOT_PRODUCT", vm(g, "SUBTRACT", P, Q), E(g, node(g, "GeometryNodeInputNormal").outputs[0]), o=1); st = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "curv"}, data_type="FLOAT", domain="POINT"); g.links.new(src, st.inputs[0]); put(g, cu, [i for i in st.inputs if i.name == "Value" and i.enabled][0]); g.links.new(st.outputs[0], sm.inputs[0])
    # ---- material: find the old parts
    nt = m.node_tree; pr = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); M1 = pr.inputs["Base Color"].links[0].from_node; f_s = M1.inputs[0].links[0].from_socket; body_s = M1.inputs[6].links[0].from_socket; fc_s = M1.inputs[7].links[0].from_socket; nm_s = pr.inputs["Normal"].links[0].from_socket; hg_s = nt.nodes["hitglow"].outputs[0]; b1 = pr.outputs[0].links[0].to_node; b1_to = [l.to_socket for l in b1.outputs[0].links]; im = next(n.image for n in nt.nodes if n.type == "TEX_IMAGE")
    up = set(); todo = [l.from_node for i in nm_s.node.inputs for l in i.links]      # the old bump keeps the old foam (it would work the new one out three times more)
    while todo:
        n = todo.pop()
        if n not in up and n != f_s.node: up.add(n); todo += [l.from_node for i in n.inputs for l in i.links]
    f_to = [l.to_socket for l in f_s.links if l.to_node not in up]; nm_to = [l.to_socket for l in nm_s.links]; hg_to = [l.to_socket for l in hg_s.links]
    at = lambda n, k=2: out(node(nt, "ShaderNodeAttribute", attribute_name=n), k)
    noise = lambda v, s, d=2., r=.5, k=0: out(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": s, "Detail": d, "Roughness": r}), k)
    def mix(k, a, b): n = node(nt, "ShaderNodeMix", {0: k}, data_type="RGBA"); put(nt, a if not isinstance(a, tuple) else (*a, 1), n.inputs[6]); put(nt, b if not isinstance(b, tuple) else (*b, 1), n.inputs[7]); return out(n, 2)
    def ftex(v, s, off): t = node(nt, "ShaderNodeTexImage", {0: vm(nt, "ADD", vm(nt, "SCALE", v, 1./s), off)}, projection="BOX", projection_blend=.35); t.image = im; c = node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}); return out(c, 0), out(c, 1)
    W = keyed(nt, "w52", wf); q = at("flow", 1); f0 = at("foam"); cv = at("curv"); wq = vm(nt, "ADD", q, vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(q, 1.1, 3., .55, 1), (.5, .5, .5)), .75))
    crest = cv.step(.012, .066); hollow = cv.step(-.006, -.045)
    # ---- ripples: 40, 10 and 3 cm, heights in metres, sharper on top, stronger and weaker in gusts
    r40 = (1-((noise(vm(nt, "MULTIPLY", wq, (1., .72, 1.)), 2.3, 2.)-.5)*4.4).abs()).max(-.6); r10 = 1-((noise(vm(nt, "MULTIPLY", q, (1., .8, 1.)), 8.5, 2.)-.5)*3.2).abs(); r3 = noise(q, 30., 1.5); gu = noise(q, .55, 2.).step(.34, .66)*.55+.45
    # ---- foam: streaks along the flow, white water on the crests and on the rims of the hollows; the texture has equal shares 0..1, so cover = share of the surface
    sk = noise(vm(nt, "MULTIPLY", wq, (1.9, .42, 1.3)), 1., 3., .6).step(.40, .68); co = (sk*A["base"]+crest*A["crest"]+f0*A["f0"]+A["foam"]).min(.93)*W; ga = co.step(.02, .10)
    L1, B1 = ftex(wq, 2.6, (.13, .57, .31)); L2, B2 = ftex(q, .85, (.71, .23, .44)); f1 = ((L1-(1-co))*11.+.5).clamp()*L2.step(.10, .24); f2 = ((L2-(1-co*.72))*8.+.5).clamp(); fa = (f1.max(f2*.88)*ga).clamp(); F = E(nt, f_s).max(fa)
    h = (r40*A["chop"]+r10*A["rip"]+r3*A["fine"])*gu*(1-fa*.55)*W+fa*(B2*.75+.25)*.018; NM = node(nt, "ShaderNodeBump", {"Height": h, "Strength": 1., "Distance": 1., "Normal": E(nt, nm_s)}).outputs[0]
    bu = B1*.35+B2*.65; fcn = mix(W, E(nt, fc_s), mix(bu.step(.25, .72), (.30*A["white"], .45*A["white"], .51*A["white"]), (.84, .90, .92)))
    HG = E(nt, hg_s)+W*A["hg"]*(noise(q, .7, 2.).step(.3, .7)*.4+.6); BD = vm(nt, "ADD", E(nt, body_s), vm(nt, "SCALE", (.012, .070, .080), W*A["body"]))
    for s_ in f_to: nt.links.new(F.s, s_)
    for s_ in nm_to: nt.links.new(NM, s_)
    for s_ in hg_to: nt.links.new(HG.s, s_)
    nt.links.new(BD.s, M1.inputs[6]); nt.links.new(fcn.s, M1.inputs[7])
    eg = out(node(nt, "ShaderNodeLayerWeight", {0: .5, "Normal": NM}), 1).max(0); em = node(nt, "ShaderNodeEmission", {0: (.022, .50, .60, 1), 1: W*(1-F)*(eg*eg._m("SQRT")*A["edge"]+A["amb"]+crest*A["thin"]+hollow*A["hol"])}); ef = node(nt, "ShaderNodeEmission", {0: (.55, .82, .92, 1), 1: fa*W*.016}); a1 = node(nt, "ShaderNodeAddShader", {0: em.outputs[0], 1: ef.outputs[0]}); a2 = node(nt, "ShaderNodeAddShader", {0: b1.outputs[0], 1: a1.outputs[0]})
    for s_ in b1_to: nt.links.new(a2.outputs[0], s_)
    # ---- one soft lamp behind the waves that only the flood sees: glints on the ripples, light through the crests
    if A["lamp"] > 0:
        c = bpy.data.collections.new("HL_w52"); c.objects.link(o); l = bpy.data.lights.new("HL_w52", "AREA"); l.shape = "RECTANGLE"; l.size = 5.; l.size_y = 3.; l.color = (.88, .96, 1.); q_ = bpy.data.objects.new("HL_w52", l); bpy.context.scene.collection.objects.link(q_); q_.location = (3.6, -3.2, 9.4); q_.rotation_euler = (Vector((-.6, -10.5, 1.))-q_.location).to_track_quat("-Z", "Y").to_euler(); q_.light_linking.receiver_collection = c; q_.visible_camera = False
        for f in range(48, 93): l.energy = A["lamp"]*wf(f); l.keyframe_insert("energy", frame=f)
        gate.set_interp(l, "LINEAR")
    print("W52 in place:", len(f_to), "foam", len(nm_to), "normal", len(hg_to), "glow links", A, flush=True)
if __name__ == "__main__":
    bpy.app.handlers.load_post.append(fix); runpy.run_path(R+"/shared/run.py", run_name="__main__")
