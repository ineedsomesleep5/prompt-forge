"""WORLD: flakes.npz -> publish/WORLD_FLAKES.blend: collections WF_near (8 clumps, 6k-296k faces), WF_mid (6, 1-11k), WF_low (6, ~40).  All 1 m wide (scale = diameter)."""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; from world import NT, new_mat
GLOW = .85; reset(); d = np.load(P("tmp", "WORLD", "flakes.npz")); m, n = new_mat("WORLD_flake")
tc = n.node("ShaderNodeTexCoord").outputs["Object"]; f = n.noise(tc, 26., 3); r = n.node("ShaderNodeObjectInfo").outputs["Random"]; col = n.mix(f, (.80, .81, .82), (.72, .75, .78)); b = n.node("ShaderNodeBump", {"Height": f, "Strength": .35, "Distance": .02}).outputs[0]
di = n.node("ShaderNodeBsdfDiffuse", {"Color": col, "Normal": b}).outputs[0]; tr = n.node("ShaderNodeBsdfTranslucent", {"Color": col, "Normal": b}).outputs[0]; gl = n.node("ShaderNodeBsdfAnisotropic", {"Color": (.95, .97, 1.), "Roughness": .16, "Normal": b}).outputs[0]
a = n.node("ShaderNodeMixShader", {0: .55, 1: di, 2: tr}).outputs[0]; fr = n.node("ShaderNodeFresnel", {"IOR": 1.31, "Normal": b}).outputs[0]; a = n.node("ShaderNodeMixShader", {0: n.math('MULTIPLY', fr, 1.6, clamp=True), 1: a, 2: gl}).outputs[0]; # ice throws light forward: against the glow ahead (+X, low) a flake shines, it never turns into a dark speck
inc = n.node("ShaderNodeNewGeometry").outputs["Incoming"]; dx, dy, dz = n.node("ShaderNodeSeparateXYZ", {0: n.vmath('SCALE', inc, scale=-1.)}).outputs; band = n.math('MULTIPLY', n.map(dx, -.1, .85), n.map(n.math('ABSOLUTE', n.math('SUBTRACT', dz, .10)), .05, .62, 1., .0))
glow = n.math('MULTIPLY', n.math('MULTIPLY_ADD', band, GLOW, .07), n.math('MULTIPLY_ADD', f, 1.1, .45)); glow = n.math('MULTIPLY', glow, n.math('SUBTRACT', 1., n.math('MULTIPLY', n.node("ShaderNodeAttribute", attribute_name="br").outputs["Fac"], .45))); em = n.node("ShaderNodeEmission", {"Color": n.mix(band, (.62, .75, 1.), (1., .74, .53)), "Strength": glow}).outputs[0]
br = n.node("ShaderNodeAttribute", attribute_name="br").outputs["Fac"]; a = n.node("ShaderNodeAddShader", {0: a, 1: em}).outputs[0]; m.cycles.emission_sampling = 'NONE'; a = n.node("ShaderNodeMixShader", {0: n.math('ADD', n.math('MULTIPLY_ADD', f, -.30, .44), n.math('MULTIPLY', br, .46)), 1: a, 2: n.node("ShaderNodeBsdfTransparent", {0: (.97, .985, 1., 1.)}).outputs[0]}).outputs[0]; n.node("ShaderNodeOutputMaterial", {"Surface": a})
def add(c, name, v, f): me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); c.objects.link(o)
for k, cn in (("near", 8), ("mid", 6)):
    c = coll("WF_" + k)
    for i in range(cn): add(c, f"WF_{k}{i}", d[f"{k}{i}_v"], d[f"{k}{i}_f"])
c = coll("WF_low"); R = np.random.default_rng(3)
for i in range(6):          # a few crossed, ragged plates
    V, F = [], []
    for j in range(2 + i // 2):
        a = np.linspace(0, 2 * np.pi, 7)[:-1] + R.random(); p = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (R.uniform(.25, .5, 6)[:, None]) + [[0, 0, 0]] * 6; q = np.linalg.qr(R.normal(size=(3, 3)))[0]; p = np.concatenate([[[0, 0, .1]], p]) @ q + R.normal(0, .12, 3); k = len(V); V += p.tolist(); F += [(k, k + 1 + s, k + 1 + (s + 1) % 6) for s in range(6)]
    V = np.array(V); V /= np.ptp(V, 0).max(); add(c, f"WF_low{i}", V, np.array(F))
publish("WORLD_FLAKES")
if "view" in args():       # contact sheet at macro distance
    setup_render(w=1600, h=800, spp=64); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.09, .12, .16, 1)
    for i, o in enumerate(list(bpy.data.collections["WF_near"].objects) + list(bpy.data.collections["WF_mid"].objects)[:6] + list(bpy.data.collections["WF_low"].objects)[:2]): o.location = ((i % 8) * 1.15, 0, -(i // 8) * 1.2); o.rotation_euler = (.9 + i, .4, i * .7)
    [setattr(o, "hide_render", True) for o in list(bpy.data.collections["WF_low"].objects)[2:]]
    area("K", (8, 6, 3), (4, 0, -.6), 3, 2600, (1, .7, .45)); area("F", (-2, -6, 4), (4, 0, -.6), 4, 900, (.6, .75, 1)); camera((4, -12, -.5), (4, 0, -.6), 46); render("stills/WORLD/flakes.png")
