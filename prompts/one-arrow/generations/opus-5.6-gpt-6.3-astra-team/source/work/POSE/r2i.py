p = "work/POSE/wear.py"; s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("if v.index not in ok], context='VERTS'); bm.normal_update();", "if v.index not in ok], context='VERTS'); bm.normal_update(); sg = sum((v.co.x * v.normal.x + v.co.y * v.normal.y) for v in bm.verts) / max(1, len(bm.verts)); print('FILL normals', round(sg, 4)); bmesh.ops.reverse_faces(bm, faces=list(bm.faces)) if sg < 0 else None; bm.normal_update();")
open(p, "w", encoding="utf8").write(s)
