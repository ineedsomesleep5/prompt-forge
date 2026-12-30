p="work/WORLD/build_flakes.py"; s=open(p,encoding="utf-8").read()
if "forward" not in s:
    s=s.replace('n.node("ShaderNodeOutputMaterial", {"Surface": a})','''# ice throws light forward: against the glow ahead (+X, low) a flake shines, it never turns into a dark speck
inc = n.node("ShaderNodeNewGeometry").outputs["Incoming"]; dx, dy, dz = n.node("ShaderNodeSeparateXYZ", {0: n.vmath('SCALE', inc, scale=-1.)}).outputs; band = n.math('MULTIPLY', n.map(dx, -.1, .85), n.map(n.math('ABSOLUTE', n.math('SUBTRACT', dz, .10)), .05, .62, 1., .0))
glow = n.math('MULTIPLY', n.math('MULTIPLY_ADD', band, GLOW, .07), n.math('MULTIPLY_ADD', f, 1.1, .45)); em = n.node("ShaderNodeEmission", {"Color": n.mix(band, (.62, .75, 1.), (1., .74, .53)), "Strength": glow}).outputs[0]
a = n.node("ShaderNodeAddShader", {0: a, 1: em}).outputs[0]; m.cycles.emission_sampling = 'NONE'; n.node("ShaderNodeOutputMaterial", {"Surface": a})''',1).replace("reset(); d =","GLOW = .62; reset(); d =")
open(p,"w",encoding="utf-8").write(s)
p="work/WORLD/build_trees.py"; s=open(p,encoding="utf-8").read()
s=s.replace("dd = dd + g.normal(0, .24, 3) + (0, 0, .03)","dd = dd + g.normal(0, .16, 3) + (0, 0, .03)").replace("1 if g.random() < (.75 if lev < 3 else .5) else 2 if lev < 2 else 0","(1 if g.random() < .5 else 2) if lev < 3 else (1 if g.random() < .6 else 0)")
s=s.replace("H, .42, .08, 44, True)","H, .42, .06, 120, True)")
open(p,"w",encoding="utf-8").write(s)
