"""AgX + Medium High Contrast in numpy (Blender's own LUT), to choose colours without a render: agx(lin709 Nx3) -> sRGB 0..255"""
import numpy as np
D = "{{BLENDER_DIR}}/5.2/datafiles/colormanagement/luts/AgX_Base_sRGB.cube"
rows = [l.split() for l in open(D, encoding="utf-8") if l.strip() and (l[0].isdigit() or l[0] == "-")]; T = np.array(rows, float); n = round(len(T)**(1/3)); T = T.reshape(n, n, n, 3)      # b, g, r
R2X = np.array([[.4123908, .3575843, .1804808], [.2126390, .7151687, .0721923], [.0193308, .1191948, .9505322]]); X2020 = np.array([[1.7166512, -.3556708, -.2533663], [-.6666844, 1.6164812, .0157685], [.0176399, -.0427706, .9421031]])
IN = np.array([[.856627153315983, .0951212405381588, .0482516061458583], [.137318972929847, .761241990602591, .101439036467562], [.11189821299995, .0767994186031903, .811302368396859]])
EG = np.array([[1.5250528, -.3159135, -.1226583], [-.5091526, 1.3333274, .1382844], [.0957153, .0508974, .7879558]])
lo, hi = -12.47393, 12.5260688117
def agx(c, contrast=1.2):
    c = np.maximum(np.atleast_2d(np.asarray(c, float)), 0); r = np.maximum(c@R2X.T@X2020.T, 0)@IN.T; l = (np.log2(np.maximum(r, 1e-10))-lo)/(hi-lo); l = (l-.4)*contrast+.4
    r = (2**(l*(hi-lo)+lo))@np.linalg.inv(IN).T; xyz = r@np.linalg.inv(X2020).T; e = np.maximum(xyz@EG.T, 1e-10); q = np.clip((np.log2(e)-lo)/(hi-lo), 0, 1)*(n-1)
    i = np.minimum(q.astype(int), n-2); f = q-i; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): o = o+T[i[:, 2]+d, i[:, 1]+b, i[:, 0]+a]*(np.where(a, f[:, 0], 1-f[:, 0])*np.where(b, f[:, 1], 1-f[:, 1])*np.where(d, f[:, 2], 1-f[:, 2]))[:, None]
    lin = np.clip(o, 0, 1)**2.4; return np.round(np.where(lin <= .0031308, lin*12.92, 1.055*lin**(1/2.4)-.055)*255).astype(int)
if __name__ == "__main__":
    print("grey .18", agx([.18]*3), "white 1", agx([1.]*3))
    for g, b in ((0, 0), (.02, .001), (.05, .002), (.105, .0035), (.16, .004), (.22, .008), (.30, .01), (.36, .04), (.45, .02), (.55, .03), (.55, .10), (.72, .10), (.72, .30)):
        print("1 %.3f %.4f " % (g, b), "  ".join("%3d,%3d,%3d" % tuple(agx([[s, s*g, s*b]])[0]) for s in (.02, .06, .15, .4, 1, 2.5, 6, 14)))
