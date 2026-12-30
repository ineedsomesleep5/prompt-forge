p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("6.5 / n, clamp=True)", "11. / n, clamp=True)")
rep("k.m('ADD', .11, k.m('MULTIPLY', lit, .13))", "k.m('ADD', .30, k.m('MULTIPLY', lit, .55))")
rep('    lamp(S, "KEY", (5.2, -2.6, 1.3), (.1, .1, 1.6), 1.3, 260, (1, .50, .20))', '    ky = lamp(S, "KEY", (5.2, -2.6, 1.3), (.1, .1, 1.6), 1.3, 260, (1, .50, .20)); S.key(ky.data, "energy", {124: 260., 150: 65.})')
rep("    g.light_linking.receiver_collection = mc\n", """    g.light_linking.receiver_collection = mc
    w = lamp(S, "GLINT", (3.1, -1.9, 1.95), (.1, .1, 1.62), .42, 420, (1, .72, .46)); wc = bpy.data.collections.new("ARCHER_eyesonly"); w.visible_diffuse = False; w.visible_transmission = False      # the same fire seen in the wet of the eyes: mirror light only
    for o in c.all_objects:
        if o.get("part") == "MASK" and "_eye" in o.name: wc.objects.link(o)
    w.light_linking.receiver_collection = wc
""")
open(p, 'w', encoding='utf8').write(s)
