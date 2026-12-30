import re
p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
a = s.index("    caps = frost.apply(None,"); b = s.index("    for k in caps:", a)
s = s[:a] + """    todo = [o for o in c.all_objects if (o.name.split('_')[0] != 'POSE' or 'under' in o.name) and not skip(o)]; sode = [o for o in todo if 'sode' in o.name]; n = 0; fr_, cell = float(opt('--frost', .6)), .003      # 3 mm grid: soft edges on horns and rims
    caps = frost.apply(None, [o for o in todo if o not in sode], snow=float(opt('--snow', .33)), frost=fr_, mud=.45, caps=True, cell=cell) + frost.apply(None, sode, snow=float(opt('--sode', .20)), frost=.42, mud=.45, caps=True, cell=cell, seed=3)      # the guards swing: most of their snow has slid off
""" + s[b:]
s = s.replace("        if bad: bpy.data.objects.remove(k); n += 1", "        if not bad: bad = soften(k) < 60\n        if bad: bpy.data.objects.remove(k); n += 1")
s = s.replace("def winter(c, rig):", '''def soften(o, small=45, rounds=6):
    """snow cap without splinters: loose crumbs and one-cell tongues go, the edge is rounded and thinned out"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3):      # tongues: faces held by one neighbour only
        d = [f for f in bm.faces if sum(len(e.link_faces) > 1 for e in f.edges) < 2]
        if not d: break
        bmesh.ops.delete(bm, geom=d, context='FACES')
    bm.verts.ensure_lookup_table(); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st:
            q = st.pop(); isl.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl) < small: kill += isl
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    for _ in range(rounds):
        new = {}
        for v in bm.verts:
            bd = v.is_boundary; nb = [e.other_vert(v).co for e in v.link_edges if (not bd or e.is_boundary)]
            if nb: new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), .5 if bd else .35)
        for v, q in new.items(): v.co = q
    bm.to_mesh(o.data); n = len(bm.verts); bm.free()
    if n:
        o.data.shade_smooth(); m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 1
    return n
def winter(c, rig):''', 1)
open(p, 'w', encoding='utf8').write(s)
