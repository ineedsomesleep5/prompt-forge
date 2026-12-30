import numpy as np, sys
for n in "ABCDEFG":
    d = np.load(f"tex/mann_{n}.npz"); V = d["body_V"]; H = d["head_V"]; S, E = d["J_shoL"], d["J_elbL"]
    z = V[np.abs(V[:, 2] - S[2]) < .02]; a = S + (E - S) * .5; u = (E - S) / np.linalg.norm(E - S); q = V[np.abs((V - a) @ u) < .008]; q = q[np.linalg.norm(q - a, axis=1) < .09]
    print(n, "shoulder width %.3f" % np.ptp(z[:, 0]), "head w %.3f" % np.ptp(H[:, 0]), "ratio %.2f" % (np.ptp(z[:, 0]) / np.ptp(H[:, 0])), "upper arm dia %.3f" % (2 * np.linalg.norm(q - q.mean(0), axis=1).mean() if len(q) else 0))
