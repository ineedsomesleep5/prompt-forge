import sys; sys.path[:0] = ['core', 'work/ARMY']; import soldier as S, apose as A, copy, math, re, itertools
keys = S.ACT["LOWER"][2]; names = ("chest", "upperarm.L", "upperarm.R", "forearm.L", "forearm.R", "head")
def run(Rs, Ls, eR=None, eL=None):
    prev = {}; last = None; w = []; an = []
    for k, r, l in zip(keys, Rs, Ls):
        q = copy.deepcopy(k); q["spear"].update(R=r, L=l)
        if eR: q["elbowR"] = eR
        if eL: q["elbowL"] = eL
        log = []; D, H, W = A.asolve(q, log, prev); w += [int(re.findall(r"wrist (\d+)", x)[0]) for x in log]
        if last: an.append(max((round(math.degrees(D[b].to_quaternion().rotation_difference(last[b].to_quaternion()).angle)), b) for b in names))
        last = {b: D[b].copy() for b in names}
    return w, an
for r0, r1, gap in itertools.product((0., .12, .24), (0., .15, .3), (.30, .45)):
    Rs = [r0 + (r1 - r0) * i / 5 for i in range(6)]; w, an = run(Rs, [r + gap for r in Rs], (-.8, -.6, -.3), (.1, .6, -1)); print(r0, r1, gap, "wrist max", max(w), "sum", sum(w), "turn", an, flush=True)
