def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_fort.py", [
 ('("roofsnow", (.62, .65, .70))): mat(n, c)', '("roofsnow", (.62, .65, .70)), ("plaster", (.36, .34, .31))): mat(n, c)\nfrom world import NT as WN\ndef sooty(m):            # one long white wall: tongues of soot licking up from below, burnt through in stretches of metres, never panel by panel\n    n = WN(m.node_tree); m.node_tree.nodes.clear(); p = n.node("ShaderNodeNewGeometry").outputs["Position"]; a = n.noise(n.vmath("MULTIPLY", p, (.16, .16, .05)), 1., 3); b = n.noise(n.vmath("MULTIPLY", p, (1.5, 1.5, .28)), 1., 5, .62); c = n.noise(p, 5., 4); k = n.map(n.math("ADD", n.math("ADD", n.math("MULTIPLY", a, 1.5), n.math("MULTIPLY", b, .7)), n.math("MULTIPLY", c, .18)), .98, 1.34)\n    col = n.mix(k, n.mix(n.map(c, .3, .7), (.36, .34, .31), (.24, .22, .20)), (.022, .019, .017)); n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .9}).outputs[0]})\nsooty(MATS["plaster"])'),
 ("    n = int((c - a).length / 1.6)\n", "    n = int((c - a).length / .8)\n"),
 ("hh = 2.7\n        if R.random() < .12: hh = R.uniform(.5, 1.9)\n        m = \"char\" if R.random() < .35 else \"clay\"; bw.quad([(p.x, p.y, z), (q.x, q.y, z2), (q.x, q.y, z2 + hh), (p.x, p.y, z + hh)], m)", "gap = lambda v: 2.7 - 2.3 * float(ground.ss(.20, .42, ground.fbm(np.array([v.y / 5.5]), np.array([v.x / 9.]), 88, 3))[0]) * (.7 + .3 * math.sin(v.y * 7.3)); h0, h1 = gap(p), gap(q); hh = 2.7 if min(h0, h1) > 2.6 else 0\n        bw.quad([(p.x, p.y, z), (q.x, q.y, z2), (q.x, q.y, z2 + h1), (p.x, p.y, z + h0)], \"plaster\")\n        if i % 3 == 0: bw.beam((p.x - .06, p.y, z), (p.x - .06, p.y, z + max(1.2, h0) + .25 * (h0 < 2.6)), .17, \"char\")"),
 ("import random, numpy as np, fort;", "import random, numpy as np, fort, ground;"),
 ("setup_render(w=1280, h=540, spp=24);", 'if "view" not in args(): sys.exit()\nsetup_render(w=1280, h=540, spp=24);')])
ed("work/WORLD/ground_sim.py", [
 ("pat = field(lambda x, y: fbm(x / 2.3 + .4 * fbm(x / .8, y / .8, 31, 2), y / 1.7, 37, 4), .05);", "pat = field(lambda x, y: .55 * fbm(x / 2.3 + .4 * fbm(x / .8, y / .8, 31, 2), y / 1.7, 37, 4) + .75 * fbm(x / 6.5, y / 4.4, 38, 3), .05);"),
 ("M = np.clip(.40 * f(M, .02) + .60 * f(M, .22) + .30 * act * np.clip(-pat, -.5, .5), 0, 1)", "M = np.clip(.26 * f(M, .02) + .74 * f(M, .28) + .85 * act * np.clip(-pat, -.45, .5), 0, 1)")])
