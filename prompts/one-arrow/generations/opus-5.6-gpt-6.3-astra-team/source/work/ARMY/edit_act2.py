import re
p='work/ARMY/soldier.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index('    B_("BRACE", head=(10, 10, 0))'); j=s.index(']),\n # lowers his spear',i)
s=s[:i]+'''    B_("BRACE", head=(10, 10, 0)), B_("BRACE", head=(-45, 6, -3), chest=(-6, 5, 1), spine=(-3, 4, 0), pelvis_r=(-14, 5, 0)), B_("BRACE", head=(-104, 2, -6), chest=(-19, 4, 0), spine=(-12, 4, 0), pelvis_r=(-20, 5, 0)), B_("BRACE", head=(-115, 0, -7), chest=(-21, 4, 0), spine=(-13, 4, 0), pelvis_r=(-21, 5, 0)), B_("BRACE", head=(-68, 0, -4), chest=(-13, 4, 0), spine=(-7, 4, 0), pelvis_r=(-17, 5, 0)), B_("BRACE", head=(-20, 2, 0), chest=(-1, 5, 0), spine=(0, 4, 0))'''+s[j:]
i=s.index('    B_("COLD", head=(6, 24, 4))'); j=s.index(']),\n}',i)
s=s[:i]+'''    B_("COLD", head=(6, 24, 4)), B_("COLD", head=(34, 12, 3), chest=(4, 11, 2)), B_("COLD", head=(84, 3, 5), chest=(16, 8, 1), spine=(7, 8, 1), pelvis_r=(9, 6, 1)), B_("COLD", head=(105, -1, 5), chest=(21, 7, 0), spine=(11, 7, 1), pelvis_r=(11, 6, 1)), B_("COLD", head=(70, -3, 3), chest=(14, 7, 0), spine=(7, 7, 1), pelvis_r=(9, 6, 1)), B_("COLD", head=(24, -3, 1), chest=(4, 8, 0), spine=(2, 8, 1))'''+s[j:]
# dense keys from the solved ones: bones turn on arcs, nothing is solved twice, so nothing jumps
rep("    for q_, key in enumerate(keys):\n        log = []; D, H, Wp = A.asolve(key, log); print(name, q_, log, flush=True); M = np.array([np.array(D[b]) for b in BN]);","""    SOLV = []
    for q_, key in enumerate(keys): log = []; D, H, Wp = A.asolve(key, log); print(name, q_, log, flush=True); SOLV.append(({k_: v_.copy() for k_, v_ in D.items()}, {k_: v_.copy() for k_, v_ in H.items()}, Wp["spear"]))
    def mixm(a_, b_, t_, h_=None):      # rigid blend that keeps the joint h_ on a straight line
        a_, b_ = SM.Matrix(a_), SM.Matrix(b_); h_ = SM.Vector(h_ if h_ is not None else (0, 0, 0)); R_ = a_.to_quaternion().slerp(b_.to_quaternion(), t_).to_matrix(); return SM.Matrix.Translation((a_ @ h_).lerp(b_ @ h_, t_)) @ R_.to_4x4() @ SM.Matrix.Translation(-h_)
    DENSE = []; US = []
    for q_ in range(len(keys) - 1):
        a_, b_ = SOLV[q_], SOLV[q_ + 1]; ang_ = max(math.degrees(a_[0][k_].to_quaternion().rotation_difference(b_[0][k_].to_quaternion()).angle) for k_ in ("head", "chest", "upperarm.L", "upperarm.R", "forearm.L", "forearm.R")); n_ = max(1, math.ceil(ang_ / 21))
        for j_ in range(n_): t_ = j_ / n_; sp_ = a_[2]; sq_ = b_[2]; DENSE.append(({k_: mixm(a_[0][k_], b_[0][k_], t_, J[k_][0] if k_ in J else None) for k_ in a_[0]}, {k_: mixm(a_[1][k_], b_[1][k_], t_, HANDS[k_ + 'v'].mean(0)) for k_ in a_[1]}, (sp_[0].lerp(sq_[0], t_), sp_[1].lerp(sq_[1], t_).normalized(), dict(sp_[2], R=sp_[2]["R"] * (1 - t_) + sq_[2]["R"] * t_)))); US.append(q_ + t_)
    DENSE.append(SOLV[-1]); US.append(len(keys) - 1); print(name, "dense keys", len(DENSE), flush=True)
    for q_, (D, H, sp_) in enumerate(DENSE):
        Wp = dict(spear=sp_); M = np.array([np.array(D[b]) for b in BN]);""")
rep("dict(keys=SPK, side=o[\"side\"])","dict(keys=SPK, side=o[\"side\"], u=US)")
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/layout.py'; s=open(p,encoding='utf8').read()
rep('a["keys"] = J["keys"]; M =','a["keys"] = J["keys"]; US = J.get("u", list(range(6))); FS = a["f"]; a["f"] = [round(float(np.interp(u_, range(len(FS)), FS)), 2) for u_ in US]; k4 = int(np.argmin(np.abs(np.array(US) - 4))); M =')
s=s.replace('J["keys"][4]','J["keys"][k4]')
rep('t = float(np.interp(f_, a["f"], range(6))); i_ = min(int(t), 4)','t = float(np.interp(f_, a["f"], range(len(US)))); i_ = min(int(t), len(US) - 2)')
rep("f=(198, 213, 224, 232, 243, 254), spear=1","f=(194, 209, 221, 231, 240, 253), spear=1"); rep("f=(184, 197, 207, 216, 227, 238), spear=4","f=(182, 195, 206, 216, 227, 240), spear=4")
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/lookact.py'; s=open(p,encoding='utf8').read()
if "step_" not in s:
    rep("for j, p in enumerate(PK):","step_ = max(1, len(PK) // 7) if (len(a) < 3 or a[2] == 'back') else 1\nfor j, p in enumerate(PK):\n    if j % step_: continue")
    open(p,'w',encoding='utf8').write(s)
