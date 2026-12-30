"""lists the random album and tape titles that are really printed (reads only, writes nothing)"""
import sys; sys.path.insert(0, r"{{FOLDER}}/seats/SHOPS")
import art
got = []; p0 = art.put; art.put = lambda d, t, *a, **k: (got.append(t), p0(d, t, *a, **k))[1]
for i in range(48): got.clear(); art.cover(i, 64, 64); print("cd", i, got[0], end=" | ")
print()
for i in range(24): got.clear(); art.cover(200 + i, 64, 112, True); print("vhs", i, got[0], end=" | ")
