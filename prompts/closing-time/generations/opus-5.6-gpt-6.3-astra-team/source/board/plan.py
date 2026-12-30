"""floor plan to scale from ct.py -> board/plan.png"""
import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import ct, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as P
fig, ax = plt.subplots(2, 1, figsize=(24, 17)); a, b = ax
def octo(ax, c, ap, **k): r = ap / np.cos(np.pi / 8); ax.add_patch(P.RegularPolygon(c, 8, radius=r, orientation=np.pi / 8, fill=False, **k))
def rect(ax, x0, x1, y0, y1, **k): ax.add_patch(P.Rectangle((x0, y0), x1 - x0, y1 - y0, **k))
octo(a, ct.COURT_C, ct.COURT_AP, lw=2); octo(a, ct.COURT_C, ct.COURT_VOID_AP, lw=1, ls="--"); octo(a, ct.COURT_C, ct.SKY_BASE_AP, lw=1, ls=":", color="b")
for s in (1, -1):
    a.plot(ct.CONC_X, [s * ct.STORE_Y] * 2, "k", lw=2); a.plot(ct.CONC_X, [s * ct.VOID_Y] * 2, "gray", ls="--"); a.plot(ct.CONC_X, [s * ct.UPPER_Y] * 2, "gray", lw=1)
a.plot([ct.ANCHOR_X] * 2, [-6, 6], "k", lw=3); a.plot([ct.ANCHOR_X, -10.5], [6, 6], "k"); a.plot([ct.ANCHOR_X, -10.5], [-6, -6], "k")
for k, (n, s, x0, x1) in ct.STORES.items():
    y = sorted((s * 6, s * 13)); rect(a, x0, x1, *y, fc="#ffe0c0" if k in ("RECORD", "TV", "FASHION", "ARCADE") else "#eee", ec="k"); a.text((x0 + x1) / 2, s * 9, n.replace(" ", "\n"), ha="center", va="center", fontsize=9)
rect(a, ct.ESC_X0, ct.ESC_X1, -1.6, 1.6, fc="#ccd", ec="k"); a.plot([ct.ESC_X0, ct.ESC_X1], [0, 0], "k", lw=1)
rect(a, *ct.FOOD_X, -12, 12, fill=False, lw=2); a.plot([41.5] * 2, [-7, 7], "w", lw=5); rect(a, *ct.AISLE["x"], *ct.AISLE["y"], fc="#dfd", ec="g")
rect(a, -.42, .42, -.42, .42, fc="c"); a.add_patch(P.Circle(ct.FOUNTAIN, ct.FOUNTAIN_R, fc="#cef")); a.add_patch(P.Circle(ct.TREE, ct.TREE_PLANTER_R, fc="#8c8"))
for x, y in ct.PALMS: a.add_patch(P.Circle((x, y), .7, fc="#ca8"))
for i, x, y, hx, hy in ct.PUDDLES: a.add_patch(P.Ellipse((x, y), 2 * hx, 2 * hy, fc="#46a", alpha=.35)); a.text(x, y, i, fontsize=9, color="b")
for x, y, _ in ct.BENCHES: a.plot(x, y, "s", color="brown", ms=9)
for n, (x, on, off) in ct.BANKS.items(): a.axvline(x, color="orange", lw=1, alpha=.6); a.text(x, 14.2, f"{n}\n{on}\n{off}", ha="center", fontsize=8, color="#a50")
for n, q in dict(ROCKET=ct.ROCKET, DIR=ct.DIRECTORY, PALM=ct.PALM, TABLE=ct.TABLE).items(): a.plot(q[0], q[1], "r*", ms=13); a.text(q[0], q[1] + .4, n, fontsize=9)
Q = [ct.cam_rough(f) for f in range(1, 1441)]; pos = np.array([q[0] for q in Q]); tg = np.array([q[1] for q in Q])
a.plot(pos[:, 0], pos[:, 1], "r", lw=1.5); b.plot(pos[:, 0], pos[:, 2], "r", lw=1.5)
for s in range(0, 60, 2):
    i = s * 24; d = tg[i] - pos[i]; d = d / np.linalg.norm(d) * 1.6
    a.annotate("", pos[i, :2] + d[:2], pos[i, :2], arrowprops=dict(arrowstyle="->", color="r")); a.text(*pos[i, :2], s, fontsize=9, color="darkred"); b.annotate("", (pos[i, 0] + d[0], pos[i, 2] + d[2]), (pos[i, 0], pos[i, 2]), arrowprops=dict(arrowstyle="->", color="r")); b.text(pos[i, 0], pos[i, 2], s, fontsize=9)
b.plot([-20.5, 29.5], [0, 0], "k", lw=2); b.plot([-10.5, -7.9], [4.8, 4.8], "k"); b.plot([7.5, 41.5, 65.5], [4.8, 4.8, 4.8], "k", lw=2); b.plot([7.5, 41.5], [4.2, 4.2], "gray"); b.plot([7.5, 41.5], [9.4, 9.4], "k")
b.plot([ct.ESC_X0, 30.5, 38.81, ct.ESC_X1], [0, 0, 4.8, 4.8], "b", lw=3); b.plot(ct.FOOD_X, ct.FOOD_ROOF_Z, "b"); b.plot([-7.3, -1.5, 4.3], [9.6, 13, 9.6], "b"); b.plot([-20.5, -20.5], [0, 9.4], "k", lw=3)
c0 = pos[0]; b.plot([c0[0], ct.PENDANT[0]], [c0[2], ct.PENDANT[2]], "orange"); a.plot([c0[0], ct.PENDANT[0]], [c0[1], ct.PENDANT[1]], "orange"); b.plot([0, 0], [0, 3.8], "c", lw=5)
i = 33 * 24; b.plot([pos[i, 0], 0], [pos[i, 2], 3.4], "m", lw=1); j = 57 * 24; b.plot([pos[j, 0], -5], [pos[j, 2], 9], "g", lw=1)
for z in ax: z.set_aspect("equal"); z.set_xlim(-22, 67)
a.set_ylim(-14, 17); b.set_ylim(-1, 14); a.set_title("EASTLIGHT MALL plan. red: rough camera with seconds, orange: opening sight line to the pendant"); b.set_title("section along the axis"); plt.tight_layout(); plt.savefig(ct.ROOT + "/board/plan.png", dpi=75)
