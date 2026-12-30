p = "common/decay.py"; s = open(p, encoding="utf8").read()
def r(a, b, n=1):
    global s
    assert a in s, a[:70]; s = s.replace(a, b) if n == 0 else s.replace(a, b, 1)
r('VER = "9"', 'VER = "10"')
a = s.index("        water = g.sst(0.0, .10, d)"); b = s.index("        # --- water: dirty, still, nearly black where it is deep")
s = s[:a] + '''        water = g.sst(0.0, .10, d)
        rim = g.sst(-1.35, -.75, d + (mid - .5) * 1.1 + (fine - .5) * .4)   # 5 to 15 cm of soaked stone round the water (outside, one unit is 10 cm)
        damp = g.sat(g.mx(rim, I["Damp"])); wet_ = g.mx(damp, water)
        # --- silt lines: painted where the damp ends and where older puddles dried, broken up here
        tide = g.sat(I["Silt"] * g.sst(.30, .52, g.noise(q, 6.1, 3) * .6 + mid * .4) * (.7 + fine * .6)) * I["Tide"]
        # --- dust: a matt grey film even on the worn lanes, washed off by the water, soaked dark in the damp
        thick = (I["Dust"] + .15) * (1 - g.sst(-5.0, -1.0, d) * .45) * (.5 + low * 1.0)
        a = g.sat(1 - g.exp(-(thick * (.25 + mid * 1.5)) * 4.6) + (fine - .5) * .22); c = g.mx(g.abs(g.dot(N, g.geo("Incoming"))), .12)
        a = 1 - (1 - g.sat(a)) ** (1 / g.m("POWER", c, .7)); a = a * (1 - damp * .72) * (1 - water * .80); a = g.sat(g.mx(a, tide * .85))
        col = g.mixc(FLOOR_DUST, FLOOR_LINT, g.sst(.42, .72, mid * .6 + fine * .4)); col = g.mixc(col, (.170, .164, .150), g.sst(.55, 1.05, I["Dust"]) * .5)
        col = g.mixc(col, (.040, .038, .034), damp * .90); col = g.mixc(col, (.050, .047, .041), tide * .8)
        dn = g.bump(fine * .9 + mid * 1.1 + a * 1.2, .0008, .6 - damp * .45)
        dustS = g.mixs(damp * g.fresnel(1.40, dn) * .9, g.diffuse(col, 1.0, dn), g.glossy((1, 1, 1), .30 - damp * .16 + (mid - .5) * .10, dn))
        sed = g.sst(.46, .70, low * .55 + mid * .45) * g.sst(0.0, 2.5, d) * .35          # settled silt under the water
        base = g.mixs(g.mx(a, sed), I["Shader"], dustS)
''' + s[b:]
r("silt = g.diffuse(g.mixc((.060, .057, .050), (.095, .090, .080), mid), 1.0)", "silt = g.diffuse(g.mixc((.016, .0155, .014), (.034, .032, .028), mid), 1.0)")
r("body = g.mixs(clear * .92, silt, base)", "body = g.mixs(clear * .95, silt, base)")
r("F = g.fresnel(1.333, wn)", "F = g.fresnel(1.42, wn)                                             # water over polished stone: a little more mirror than water alone")
r('("Murk", "Float", .07), ("Film", "Float", .45), ("Ragged"', '("Murk", "Float", .09), ("Film", "Float", .16), ("Ragged"')
r('("Film", "Float", .45), ("Murk", "Float", .07)', '("Film", "Float", .16), ("Murk", "Float", .09)')
r("g.diffuse((.14, .134, .121), 1.0))", "g.diffuse((.10, .096, .087), 1.0))")
r("def _wet_group(film=True):", '''FLOOR_DUST = (.128, .123, .112)  # the thin film people walked in, one stop under DUST
FLOOR_LINT = (.088, .084, .076)
FLOOR_DRY, FLOOR_WET = .66, .29  # what is left of the stone's own colour: dry, and under water or in the damp
def _wet_group(film=True):''')
a = s.index("def _wet_under(m, depth, damp):"); b = s.index("def _apply_wet(")
s = s[:a] + '''def _wet_under(m, depth, damp):
    """The stone itself: a stop darker when dry, 0.3 of its colour and glossy when soaked, on the material's own Principled nodes."""
    g0 = G(m.node_tree); g0.k = 260; q = g0.geo("Position"); rag = (g0.noise(q, 31, 4, .62) - .5) * 1.1; w = g0.sat(g0.mx(g0.sst(-1.35, -.75, depth + rag), damp)); under = g0.sst(0.0, .3, depth)
    for p in principled(m):
        def dark(g, c):
            h = g.node("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.12; g.put(h.inputs["Value"], FLOOR_DRY + (FLOOR_WET - FLOOR_DRY) * w); g.put(h.inputs["Color"], c); return V(g, h.outputs[0])
        _wrap(m, p, "Base Color", dark)
        _wrap(m, p, "Roughness", lambda g, r: r + (g.noise(g.geo("Position"), 9, 3) * .14 + .05 - r) * w)
        _wrap(m, p, "Specular IOR Level", lambda g, s: s * (1 - under * .85))

''' + s[b:]
open(p, "w", encoding="utf8").write(s)
p = "seats/DECAY/wetmap.py"; s = open(p, encoding="utf8").read(); r("'BIAS', .25", "'BIAS', -.03"); r("F > -.46 + .22 * n1", "F > -.78 + .24 * n1"); open(p, "w", encoding="utf8").write(s)
open("seats/DECAY/floor_patch.py", "w", encoding="utf8").write('''"""test only: bakes SHELL's terrazzo and food tile again with the current common/decay.py and maps, on the staged floor objects"""
import sys, bpy
def run():
    sys.path.insert(0, r"{{FOLDER}}/seats/SHELL"); import mats
    for ob, fn in (("SHELL_floor_ground", lambda: mats.terrazzo("T_terrazzo")), ("SHELL_floor_food", lambda: mats.ceramic("T_foodtile"))):
        o = bpy.data.objects.get(ob)
        if o is None: continue
        o.data.materials[0] = fn(); n = o.data.materials[0].node_tree.nodes.get("DK_Wet"); print("FLOOR", ob, n.node_tree.name, "linked", n.outputs[0].is_linked)
''')
print("shader ok")
