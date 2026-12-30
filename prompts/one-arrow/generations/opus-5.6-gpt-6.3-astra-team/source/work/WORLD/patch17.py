p = "work/WORLD/build_flakes.py"; s = open(p, encoding="utf-8").read(); a = "n.node(\"ShaderNodeOutputMaterial\", {\"Surface\": a})"; assert s.count(a) == 1
s = s.replace(a, "a = n.node(\"ShaderNodeMixShader\", {0: n.math('MULTIPLY_ADD', f, -.30, .58), 1: a, 2: n.node(\"ShaderNodeBsdfTransparent\", {0: (.97, .985, 1., 1.)}).outputs[0]}).outputs[0]; " + a); open(p, "w", encoding="utf-8").write(s)
