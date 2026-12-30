p="core/frost.py"; s=open(p,encoding="utf-8").read()
if "round the cut edge" not in s:
    s=s.replace("top.ravel()[u]], 1)\n","""top.ravel()[u]], 1)
        e = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1); e, ec = np.unique(e, axis=0, return_counts=True); be = e[ec == 1]; bv = np.unique(be); dg_ = np.zeros(len(V)); np.add.at(dg_, be.ravel(), 1)
        for _ in range(5): sm_ = np.zeros_like(V); np.add.at(sm_, be[:, 0], V[be[:, 1]]); np.add.at(sm_, be[:, 1], V[be[:, 0]]); V[bv] = .45 * V[bv] + .55 * sm_[bv] / dg_[bv, None]          # round the cut edge: no stair steps of the grid
        al = np.zeros((len(V), 3)); an = np.zeros(len(V))
        for a_, b_ in ((0, 1), (1, 0)): np.add.at(al, e[:, a_], V[e[:, b_]]); np.add.at(an, e[:, a_], 1)
        inn = np.setdiff1d(np.arange(len(V)), bv); V[inn] = .6 * V[inn] + .4 * al[inn] / an[inn, None]
""",1)
open(p,"w",encoding="utf-8").write(s)
