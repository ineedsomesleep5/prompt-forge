"""python seats/o1/samefall.py <rootA> <rootB> : how far do pieces lie apart between two snapshots (or . for live), frame by frame, own process per side"""
import sys, subprocess, numpy as np, os
FR = [1,40,80,120,150,165,170,171,185,200,206,225,240,260,300,330,336,337,341,360,390,420,440,446]
if sys.argv[1] == "_one":
    os.chdir(sys.argv[2]); sys.path[:0] = ["seats/o2", "common"]
    import motion, freefall_common as fc
    np.savez(sys.argv[3], **{str(f): np.concatenate([np.asarray(a, float).reshape(len(motion.T["kind"]), -1) for a in motion.state(float(fc.phys(f)))[:2]], 1) for f in FR}); sys.exit()
tmp = [os.path.abspath(f"seats/o1/_sf{k}.npz") for k in (0, 1)]
ps = [subprocess.Popen([sys.executable, __file__, "_one", os.path.abspath(r), t]) for r, t in zip(sys.argv[1:3], tmp)]; [p.wait() for p in ps]
a, b = (np.load(t) for t in tmp)
for f in FR:
    d = np.linalg.norm(a[str(f)][:, :3] - b[str(f)][:, :3], axis=1) * 1000; print(f, "max %.2f mm" % d.max(), "| over 0.1 mm:", int((d > .1).sum()), "| over 2 mm:", int((d > 2).sum()), np.flatnonzero(d > 2)[:8].tolist())
