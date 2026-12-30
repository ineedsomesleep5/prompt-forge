"""Key-frame test scene: SHELL greybox + LIGHT rig + stand-ins. python tools/bl.py build LIGHT seats/LIGHT/keys.py [-- clock=1]"""
import sys, math, random, os
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np
from mathutils import Vector, Matrix
import ct, power, rig, lampmat, neon
random.seed(4); s = ct.reset()
ct.append(ct.out("SHELL", "grey.blend"), "GREY"); ct.append(ct.out("LIGHT", "light.blend"), "LIGHT")
for n in ("GREY_clock",):
    if os.path.exists(ct.out("MACHINES", "clock.blend")): bpy.data.objects.remove(bpy.data.objects[n])
if os.path.exists(ct.out("MACHINES", "clock.blend")): ct.append(ct.out("MACHINES", "clock.blend"), "CLOCK")
D = ct.coll("DRESS")
for o in list(bpy.data.objects):          # greybox shop faces are one block each: no light from them
    if o.name.startswith("GREY_store_") and "ct_kind" in o: del o["ct_kind"]
# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], o.inputs[0]); return m, nt, b
def noise(nt, scale, detail=4, rough=.6, stretch=(1, 1, 1)):
    g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; nt.links.new(g.outputs["Position"], mp.inputs[0]); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; nt.links.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
def ramp(nt, f, pts):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(pts): e.new(.5)
    for x, (p, c) in zip(e, pts): x.position = p; x.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
    nt.links.new(f, r.inputs[0]); return r.outputs[0]
def mul(nt, a, b): n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = "MULTIPLY"; n.inputs[0].default_value = 1; nt.links.new(a, n.inputs[6]); nt.links.new(b, n.inputs[7]); return n.outputs[2]
def lin(h): return tuple(((int(h[i:i + 2], 16) / 255) / 12.92 if int(h[i:i + 2], 16) / 255 <= .04045 else ((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4) for i in (0, 2, 4))
def grubby(name, base, rough=.75, scale=.7, dark=.35, bump=.15, streak=(1, 1, .18)):
    m, nt, b = nodes(name); n1 = noise(nt, scale, 6, .65, streak); n2 = noise(nt, 9, 3); c = ramp(nt, n1, [(.32, tuple(v * dark for v in base)), (.50, tuple(v * .8 for v in base)), (.68, base)]); c = mul(nt, c, ramp(nt, n2, [(.35, .62), (.6, 1.0)])); nt.links.new(c, b.inputs["Base Color"]); nt.links.new(ramp(nt, n1, [(.3, max(rough - .25, .2)), (.7, rough)]), b.inputs["Roughness"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .01; bu.inputs["Strength"].default_value = bump; nt.links.new(n2, bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"]); return m
grubby("GREY_sign", lin("8E6C8A"), .8, 2, .5); grubby("GREY_wall", lin("CDB6A4"), .8, .7, .55); grubby("GREY_ceil", lin("C2BDB0"), .9, .5, .45, .3, (1, 1, 1)); grubby("GREY_teal", lin("1F5C5E"), .45, 1.5, .5); grubby("GREY_store", lin("6b5348"), .7, .8, .3); grubby("GREY_brass", lin("8a6d3a"), .4, 3, .4); grubby("GREY_plant", lin("4a3c22"), .8, 4, .3); grubby("GREY_table", lin("9A8468"), .6, 3, .5); grubby("GREY_dark", lin("2a2826"), .5, 3, .5)
bpy.data.materials["GREY_brass"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .9
sm, nt, b = nodes("GREY_smoked"); nt.nodes.remove(b); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.30, .27, .24, 1); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .12; fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.45; mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0])
# floor: 0.6 m terrazzo tiles, rose bands, dust with damp clear areas
m, nt, b = nodes("GREY_floor"); g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0])
damp = noise(nt, .33, 5, .6); fine = noise(nt, 60, 2); grit = noise(nt, 7, 5, .7); chips = nt.nodes.new("ShaderNodeTexVoronoi"); chips.inputs["Scale"].default_value = 70; nt.links.new(g.outputs["Position"], chips.inputs[0]); cs = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(chips.outputs["Color"], cs.inputs[0])
terr = ramp(nt, cs.outputs[0], [(.0, lin("7d6c5a")), (.12, lin("B4A48C")), (.6, lin("CDBFA6")), (.93, lin("a8705a"))])
ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; nt.links.new(sp.outputs[1], ay.inputs[0]); band = ramp(nt, ay.outputs[0], [(0, 0.0), (1, 0.0)]); bm = nt.nodes.new("ShaderNodeMath"); bm.operation = "COMPARE"; bm.inputs[1].default_value = 5.6; bm.inputs[2].default_value = .3; nt.links.new(ay.outputs[0], bm.inputs[0])
mi = nt.nodes.new("ShaderNodeMix"); mi.data_type = "RGBA"; mi.blend_type = "MULTIPLY"; nt.links.new(bm.outputs[0], mi.inputs[0]); nt.links.new(terr, mi.inputs[6]); mi.inputs[7].default_value = (*lin("C98F8C"), 1)
dust = ramp(nt, damp, [(.40, .15), (.47, .55), (.62, .92)]); dm = nt.nodes.new("ShaderNodeMix"); dm.data_type = "RGBA"; nt.links.new(dust, dm.inputs[0]); nt.links.new(mi.outputs[2], dm.inputs[6]); dcol = ramp(nt, grit, [(.3, lin("4b443a")), (.55, lin("7e7565")), (.75, lin("95897a"))]); nt.links.new(dcol, dm.inputs[7])
wet = ramp(nt, damp, [(.36, .45), (.45, 1.0)]); col = mul(nt, dm.outputs[2], wet); nt.links.new(col, b.inputs["Base Color"]); ro = ramp(nt, damp, [(.35, .10), (.41, .20), (.47, .42), (.60, .75)]); ra = nt.nodes.new("ShaderNodeMath"); ra.operation = "ADD"; rg = nt.nodes.new("ShaderNodeMath"); rg.operation = "MULTIPLY_ADD"; rg.inputs[1].default_value = .30; rg.inputs[2].default_value = -.15; nt.links.new(grit, rg.inputs[0]); nt.links.new(ro, ra.inputs[0]); nt.links.new(rg.outputs[0], ra.inputs[1]); nt.links.new(ra.outputs[0], b.inputs["Roughness"])
bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .004; bu.inputs["Strength"].default_value = .35; nt.links.new(grit, bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
m, nt, b = nodes("GREY_puddle"); b.inputs["Base Color"].default_value = (.012, .011, .009, 1); b.inputs["Roughness"].default_value = .015; b.inputs["IOR"].default_value = 1.33; nn = noise(nt, 2.2, 2); bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .0006; bu.inputs["Strength"].default_value = .4; nt.links.new(nn, bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
# irregular outline for the puddles: fade to floor by noise
sg = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); e = noise(nt, 1.3, 4); cut = ramp(nt, e, [(.44, 0.0), (.47, 1.0)]); nt.links.new(cut, mx.inputs[0]); nt.links.new(sg.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0])
# ---------------------------------------------------------------- roof glass: dirty panes, some gone
g_, nt, b = nodes("DRESS_pane"); nt.nodes.remove(b); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nn = noise(nt, 1.1, 5, .7); c = ramp(nt, nn, [(.35, (.05, .055, .05)), (.65, (.24, .27, .25))]); nt.links.new(c, tr.inputs[0]); gl = nt.nodes.new("ShaderNodeBsdfDiffuse"); gl.inputs[0].default_value = (.14, .14, .11, 1); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .25; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0])
HOLES = [(np.array(h[:3]), h[3]) for h in ((-5.35, 3.2, 10.1, .8), (-2.3, 3.9, 10.7, .6), (-3, -1.4, 11.8, .6), (1.5, -2.5, 11.2, .7), (-3.5, 1.5, 11.6, .6), (47, 4, 10.5, .9), (55, -5, 11.5, .9), (60, 6, 12.1, .9))]
def panes(name, corners, nu, nv, miss):
    A, B, C, E = [np.array(c, float) for c in corners]; V, F = [], []        # A-B bottom, E-C top
    for i in range(nu):
        for j in range(nv):
            if random.random() < miss: continue
            q = [((1 - v) * ((1 - u) * A + u * B) + v * ((1 - u) * E + u * C)) for u, v in ((i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv))]
            if any(np.linalg.norm(np.mean(q, 0) - h) < r for h, r in HOLES): continue
            if random.random() < .14: q = q[:3] if random.random() < .5 else q[1:]
            k = len(V); V += q; F.append(tuple(range(k, k + len(q))))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(g_); ob = bpy.data.objects.new(name, me); D.objects.link(ob)
cx, ap = ct.COURT_C[0], ct.SKY_BASE_AP; h = ap * math.tan(math.radians(22.5)); P = [(cx + ap, -h), (cx + ap, h), (cx + h, ap), (cx - h, ap), (cx - ap, h), (cx - ap, -h), (cx - h, -ap), (cx + h, -ap)]
for i in range(8): a, b2 = P[i], P[(i + 1) % 8]; panes(f"DRESS_sky{i}", [(*a, ct.SKY_BASE_Z), (*b2, ct.SKY_BASE_Z), (cx + .01, 0.0, ct.SKY_APEX_Z), (cx - .01, 0, ct.SKY_APEX_Z)], 4, 5, .10)
panes("DRESS_froof", [(41.5, -12, 9.8), (41.5, 12, 9.8), (65.5, 12, 12.8), (65.5, -12, 12.8)], 16, 14, .06)
# ---------------------------------------------------------------- signs
def fascia(name, words, ev, x, side, z=3.45, h=.42, colours=("magenta",)):
    for i, (w, dx, dz, hh) in enumerate(words):
        M = neon.plane((x - side * -dx * 1.0, side * 5.93, z + dz), (side, 0, 0), (0, 0, 1)); L = neon.text(w, hh, center=True); ob = neon.sign(f"DRESS_{name}_{i}", [st for _, st in L], colours[i % len(colours)], f"{ev}_SIGN_0{min(i + 1, 3)}", D, M, hw=False, r=.009); ob["ct_rgb"] = lampmat.NEON[colours[i % len(colours)]]
def blade(name, runs, colour, ev, x, side):
    M = neon.plane((x, side * 5.0, 2.75), (0, -1, 0), (0, 0, 1))
    for k, (r, c) in enumerate(zip(runs, colour)): ob = neon.sign(f"DRESS_blade_{name}_{k}", r, c, f"{ev}_BLADE", D, M, hw=False, r=.009, lift=.05); ob["ct_rgb"] = lampmat.NEON[c]; ob["ct_power"] = .5
    for k, (r, c) in enumerate(zip(runs, colour)):
        M2 = neon.plane((x, side * 5.0, 2.75), (0, 1, 0), (0, 0, 1)); o2 = neon.sign(f"DRESS_blade_{name}_{k}b", r, c, f"{ev}_BLADE", D, M2, hw=False, r=.009, lift=.05); o2["ct_rgb"] = lampmat.NEON[c]; o2["ct_power"] = .5
    ct.box(f"DRESS_bladebox_{name}", (x - .035, x + .035), (side * 5.0 - .38, side * 5.0 + .38), (2.3, 3.2), D, bpy.data.materials["GREY_dark"])
fascia("RECORD", [("GROOVE", 1.05, 0, .46), ("ORBIT", -1.25, 0, .46)], "RECORD", 12.1, -1, colours=("magenta", "cyan")); fascia("TV", [("VIDEO", -1.2, 0, .46), ("LAGOON", 1.15, 0, .46)], "TV", 15.5, 1, colours=("turquoise", "blue")); fascia("FASHION", [("MARLOWE & VINE" if "&" in neon.GLYPH else "MARLOWE  VINE", 0, 0, .34)], "FASHION", 21.4, -1, colours=("warmwhite",)); fascia("ARCADE", [("COSMIC", -1.3, 0, .46), ("QUARTER", 1.35, 0, .46)], "ARCADE", 25.5, 1, colours=("violet", "green"))
ci = neon.circle; blade("RECORD", [[ci(0, 0, .33)], [ci(0, 0, .20)], [ci(0, 0, .07)]], ("magenta", "cyan", "magenta"), "RECORD", 9.4, -1); blade("TV", [[neon.fillet([(-.3, -.22), (.3, -.22), (.3, .25), (-.3, .25), (-.3, -.2)], .06)], [neon.wave(-.22, .22, 0, .07, .15)]], ("turquoise", "blue"), "TV", 12.5, 1)
blade("FASHION", [[neon.arc(0, .05, .2, .33, 200, 520)], [neon.wave(-.1, .1, -.3, .03, .1)]], ("rose" if "rose" in neon.COLOURS else "pink", "warmwhite"), "FASHION", 18.9, -1); blade("ARCADE", [[ci(0, .05, .28)], [np.array([(-.33, -.3), (0, .36), (.33, -.3), (-.3, -.3)])]], ("violet", "orange"), "ARCADE", 22.5, 1)
# ---------------------------------------------------------------- shop interiors
def screen(name, x, y, z, w, h_, face, ev, col_, kind="crt", power_=1.0):
    dy = .01 * (1 if face[1] > 0 else -1) if abs(face[1]) > .5 else 0; ob = ct.box(name, (x - w / 2, x + w / 2), (y, y + dy), (z - h_ / 2, z + h_ / 2), D) if dy else ct.box(name, (x, x + .01 * face[0]), (y - w / 2, y + w / 2), (z - h_ / 2, z + h_ / 2), D)
    ob.data.materials.append(lampmat.signbox(col_, None, 1.35, .5)); ct.tag_lamp(ob, ev, kind, power_); ob["ct_rgb"] = col_; return ob
pal = [(.10, .22, 1.0), (.55, .62, .80), (.10, .22, 1.0), (.50, .58, .75), (.16, .45, .9), (.8, .55, .3), (.45, .5, .62)]
for i in range(28): r, c = divmod(i, 7); ct.box(f"DRESS_tvb{i}", (13.9 + c * .585 - .28, 13.9 + c * .585 + .28), (6.82, 7.3), (.5 + r * .5 - .235, .5 + r * .5 + .235), D, bpy.data.materials["GREY_dark"]); screen(f"DRESS_tv{i}", 13.9 + c * .585, 6.815, .5 + r * .5 + .02, .44, .34, (0, -1, 0), f"TV_{i + 1:02d}", pal[random.randrange(7)])
for i in range(6): x = 22.9 + i * .88; ct.box(f"DRESS_cab{i}", (x - .33, x + .33), (7.1, 7.9), (0, 1.85), D, bpy.data.materials["GREY_dark"]); screen(f"DRESS_cabs{i}", x, 7.09, 1.32, .46, .36, (0, -1, 0), f"CAB_0{i + 1}", random.choice([(.9, .2, .5), (.2, .9, .5), (.9, .6, .15), (.3, .35, 1.0)])); screen(f"DRESS_cabm{i}", x, 7.09, 1.72, .6, .18, (0, -1, 0), f"CAB_0{i + 1}", random.choice([(1, .3, .2), (.4, .3, 1), (.2, .8, 1)]), "sign", .3)
def hal(name, x, y, z, ev, col_=(1, 1, 1), p=1.0): ob = ct.box(name, (x - .05, x + .05), (y - .05, y + .05), (z, z + .03), D, lampmat.bulb(5)); ct.tag_lamp(ob, ev, "halogen", p); ob["ct_rgb"] = col_
for i, x in enumerate((9.9, 12.1, 14.3)): hal(f"DRESS_hr{i}", x, -7.6, 2.95, "RECORD", (1, .92, .85), .8)
for i, x in enumerate((19.6, 21.4, 23.2)): hal(f"DRESS_hf{i}", x, -7.2, 2.95, "FASHION", (1, 1, 1), .9)
hal("DRESS_hv0", 17.8, 8.3, 2.95, "TV", (1, 1, 1), .45); hal("DRESS_ha0", 25.5, 9.0, 2.95, "ARCADE", (.45, .12, 1.0), .7)
for s_, y0 in ((-1, -7.4), (1, 7.6)):           # some shapes inside the shops
    for x0, x1 in ((9.2, 15), (18.8, 24)) if s_ < 0 else ((12.3, 13.4), (17.9, 18.8)):
        for k in range(int((x1 - x0) / 1.1)): x = x0 + .5 + k * 1.1; ct.box(f"DRESS_rack{s_}{x:.1f}", (x - .4, x + .4), (y0 - .25 - random.random(), y0 + .1), (0, random.uniform(.8, 1.7)), D, bpy.data.materials["GREY_store"])
for x, side, w, c, ev in ((10.0, 1, 1.8, (1, .75, .4), "PRETZEL"), (16.9, -1, 1.6, (.8, .85, 1), "JEWEL"), (27.1, -1, 2.4, (1, .62, .45), "SHOES"), (20.5, 1, 1.5, (.45, .8, 1), "TRAVEL")): screen(f"DRESS_s_{ev}", x, side * 5.93, 3.45, w, .42, (0, -side, 0), ev, c, "sign", .7)
for x, side, w, c, ev in ((11.2, 1, 3.0, (1, .5, .4), "TOYS"), (24.2, 1, 3.0, (1, .85, .6), "BOOKS"), (11.8, -1, 3.0, (.6, .9, .75), "DRUG"), (24.2, -1, 2.2, (1, .75, .35), "PHOTO"), (30.5, -1, 2.8, (1, .55, .35), "KITCHEN")): screen(f"DRESS_u_{ev}", x, side * 6.93, 8.05, w, .45, (0, -side, 0), ev, c, "sign", .7)
# rocket bulbs, palm, menus, fountain
for i in range(14): a = i / 14 * 6.283; ob = ct.box(f"DRESS_rb{i}", (27 + .9 * math.cos(a) - .02, 27 + .9 * math.cos(a) + .02), (4.5 + .45 * math.sin(a) - .02, 4.5 + .45 * math.sin(a) + .02), (.62, .66), D, lampmat.bulb(7)); ct.tag_lamp(ob, "ROCKET", "bulb", 1); ob["ct_chase"] = [i, 4, 5]
M = neon.plane((ct.PALM[0], ct.PALM[1], ct.Z1), (0, 1, 0), (0, 0, 1)); tr_ = neon.sign("DRESS_palm", [neon.smooth([(-.1, .2), (0, 1.0), (.12, 1.7), (.05, 2.4)]), neon.smooth([(.08, .2), (.18, 1.0), (.28, 1.7), (.2, 2.4)])], "pink", "PALM", D, M, hw=False, r=.011); tr_["ct_rgb"] = lampmat.NEON["pink"]
for i in range(8): a = math.radians(-20 + i * 32); dx, dz = math.cos(a), math.sin(a) * .6 + .25; ob = neon.sign(f"DRESS_frond{i}", [neon.smooth([(.12, 2.45), (.12 + dx * .5, 2.45 + dz * .7 + .15), (.12 + dx * 1.05, 2.45 + dz * .7 - .15)])], "green", f"FROND_0{i + 1}", D, M, hw=False, r=.011); ob["ct_rgb"] = lampmat.NEON["green"]; ob["ct_power"] = .5
for i, (x, y, f_) in enumerate(((45.5, 12.0, (0, -1, 0)), (53.5, 12.0, (0, -1, 0)), (61.5, 12.0, (0, -1, 0)), (65.5, 6.0, (-1, 0, 0)), (65.5, -6.0, (-1, 0, 0)), (61.5, -12.0, (0, 1, 0)), (53.5, -12.0, (0, 1, 0)), (45.5, -12.0, (0, 1, 0)))): screen(f"DRESS_menu{i}", x, y, 7.45, 4.5, .55, f_, f"MENU_0{i + 1}", random.choice([(1, .8, .5), (1, .6, .35), (.8, .95, .9), (1, .45, .3)]), "sign", .8)
for i, (x, y, c) in enumerate(((3.4, 2.3, (1, .85, .6)), (4.4, 1.9, (.15, 1, .35)), (5.0, 3.1, (1, .85, .6)))): hal(f"DRESS_fo{i}", x, y, .72, f"FOUNTAIN_0{i + 1}", c)
ct.film_camera(s); power.apply(s)
p = r"{{FOLDER}}/seats/LIGHT/test/keys.blend"; bpy.ops.wm.save_as_mainfile(filepath=p); print("SAVED", p)
