p = "work/POSE/wear.py"; s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("and 1.225 < (W @ v.co).z < 1.44}", "and 1.24 < (W @ v.co).z < 1.44}")
rep("rad + .065, wall - .012)", "rad + .065, wall - .016)")
rep("; out = 0\n", "; out = 0; bad = set()\n")
rep("out += h[0] is not None and h[3] < r - .001", "x = h[0] is not None and h[3] < r + .006; out += x; bad.update([v.index] if x else [])")
rep('    print("FILL", n,', '''    if bad:
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bad |= {e.other_vert(bm.verts[i]).index for i in list(bad) for e in bm.verts[i].link_edges}; bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bad], context='VERTS'); bm.to_mesh(me); bm.free()
    print("FILL", n, "cut", len(bad),''')
open(p, "w", encoding="utf8").write(s)
