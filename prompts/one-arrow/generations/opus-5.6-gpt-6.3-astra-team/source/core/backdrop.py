"""BEHIND A, f745-846: what stands far out of focus at the left of his helmet, on the snowy slope beside the army: three soft fires and their glow in the mist. Spears and shields before them are the ARMY's (own shafts on top of those made a plank wall).
Owner: WORLD.  Called by core/snow.py.  Placed with the film camera of f793 (the lens hardly moves after f771); outside the picture before about f764, switched on unseen at f745.  Nothing here lights anything."""
import bpy, math
import numpy as np
from mathutils import Vector
from world import NT
from ground import terrain
RANGE = (745, 846); FLAME, GLOW = 5.0, .42
#        screen x at f793, distance, height, width, seed
FIRES = ((.045, 25., 5.2, 4.6, 1.), (.250, 32., 6.6, 5.6, 5.), (.43, 27., 4.4, 4.2, 9.))
#          centre u, height, half width of the tongues of one fire
TONGUES = ((-.50, .46, .20), (-.20, .86, .25), (.10, 1.00, .28), (.36, .62, .22), (.60, .34, .15))
def _fire(S):
    m = bpy.data.materials.new("WORLD_back_fire"); m.use_nodes = True; m.node_tree.nodes.clear(); n = NT(m.node_tree); tw = S.clock(m.node_tree, "tw").outputs[0]; at = n.node("ShaderNodeAttribute", attribute_name="uvs"); u, v, sd = n.node("ShaderNodeSeparateXYZ", {0: at.outputs["Vector"]}).outputs; t = n.math('MULTIPLY', tw, 1.5)
    cv = lambda a, b, c: n.node("ShaderNodeCombineXYZ", {0: a, 1: b, 2: c}).outputs[0]; up = lambda f, s, k: n.math('ADD', n.math('SUBTRACT', n.math('MULTIPLY', v, f), n.math('MULTIPLY', t, s)), k); dry = None
    for j, (c, h, w) in enumerate(TONGUES):          # each tongue sways and licks on its own
        H = n.math('MULTIPLY', h, n.map(n.noise(cv(n.math('MULTIPLY', t, .9), n.math('MULTIPLY', sd, 1.7), j * 3.7), 1., 2), .32, .68, .55, 1.12)); y = n.math('DIVIDE', v, H)
        wob = n.math('MULTIPLY', n.math('SUBTRACT', n.noise(cv(up(2.1, 1., j * 3.1), sd, j * 1.9), 1., 2), .5), n.math('MULTIPLY_ADD', y, 1.05, .10)); fine = n.math('MULTIPLY', n.math('SUBTRACT', n.noise(cv(up(6.5, 2.2, j * 5.3), n.math('MULTIPLY_ADD', u, 2., sd), j * 2.3), 1., 2), .5), n.math('MULTIPLY_ADD', y, .42, .10)); x = n.math('ABSOLUTE', n.math('ADD', n.math('SUBTRACT', u, c), n.math('ADD', wob, fine)))
        W = n.math('MULTIPLY', n.math('MULTIPLY', w, n.math('POWER', n.math('MAXIMUM', n.math('SUBTRACT', 1., y), 0.), .85)), n.map(y, 0., .28, .70, 1.)); k = n.math('MULTIPLY', n.map(n.math('SUBTRACT', W, x), -.03, .15), n.map(y, .80, 1., 1., 0.)); dry = k if dry is None else n.math('SUBTRACT', 1., n.math('MULTIPLY', n.math('SUBTRACT', 1., dry), n.math('SUBTRACT', 1., n.math('MULTIPLY', k, .85))))
    br = n.map(n.noise(cv(n.math('MULTIPLY_ADD', u, 2.6, sd), up(3.4, 1.4, 0.), sd), 1.6, 4), .32, .68, .16, 1.); k = n.math('MULTIPLY', n.math('MULTIPLY', dry, br), n.map(v, 0., .05))
    e = n.node("ShaderNodeEmission", {"Color": n.mix(k, (1., .19, .02), (1., .55, .17)), "Strength": n.math('MULTIPLY', k, FLAME * 1.25)}); n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeAddShader", {0: n.node("ShaderNodeBsdfTransparent").outputs[0], 1: e.outputs[0]}).outputs[0]}); m.cycles.emission_sampling = 'NONE'; return m
def _glow():
    m = bpy.data.materials.new("WORLD_back_glow"); m.use_nodes = True; m.node_tree.nodes.clear(); n = NT(m.node_tree); u, v, sd = n.node("ShaderNodeSeparateXYZ", {0: n.node("ShaderNodeAttribute", attribute_name="uvs").outputs["Vector"]}).outputs; r2 = n.math('ADD', n.math('MULTIPLY', u, u), n.math('POWER', n.math('MULTIPLY_ADD', v, 2., -.9), 2.)); g = n.math('MULTIPLY', n.math('EXPONENT', n.math('MULTIPLY', r2, -3.6)), n.map(r2, .55, 1., 1., 0.)); g = n.math('MULTIPLY', g, n.map(n.noise(n.node("ShaderNodeCombineXYZ", {0: u, 1: v, 2: sd}).outputs[0], 2.2, 3), .3, .7, .55, 1.))
    e = n.node("ShaderNodeEmission", {"Color": (1., .42, .13), "Strength": n.math('MULTIPLY', g, GLOW)}); n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeAddShader", {0: n.node("ShaderNodeBsdfTransparent").outputs[0], 1: e.outputs[0]}).outputs[0]}); m.cycles.emission_sampling = 'NONE'; return m
def _card(name, base, right, w, h, sd, mat, C):
    P = [base + right * (a * w / 2) + Vector((0, 0, b * h)) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; me = bpy.data.meshes.new(name); me.from_pydata(P, [], [(0, 1, 2, 3)]); t = me.attributes.new("uvs", 'FLOAT_VECTOR', 'POINT'); t.data.foreach_set("vector", np.array([(-1, 0, sd), (1, 0, sd), (1, 1, sd), (-1, 1, sd)], np.float32).ravel()); me.materials.append(mat); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def build(S, C):
    if not S.needs(*RANGE): return []
    c = S.cam_at(793); L, R, F = c.loc.copy(), c.right.copy(), c.fwd.copy(); r2 = Vector((R.x, R.y, 0)).normalized(); out = []; fire, glow = _fire(S), _glow()
    def spot(u, D): p = L + F * D + R * ((u - .5) * 36 / c.lens * D); return Vector((p.x, p.y, float(terrain(p.x, p.y))))
    for i, (u, D, h, w, sd) in enumerate(FIRES):
        b = spot(u, D); out.append(_card(f"WORLD_back_fire{i}", b + Vector((0, 0, .1)), r2, w, h, sd, fire, C)); out.append(_card(f"WORLD_back_glow{i}", b + Vector((F.x, F.y, 0)) * .6 - Vector((0, 0, 1.2)), r2, w * 5.2, h * 2.1, sd, glow, C))
    for o in out: o["nolod"] = True; o.cycles.use_motion_blur = False; o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False
    S.show(out, *RANGE); print("BACKDROP", len(FIRES), "fires", flush=True); return out
