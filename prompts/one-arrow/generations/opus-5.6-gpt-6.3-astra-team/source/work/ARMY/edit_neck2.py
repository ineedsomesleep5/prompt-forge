p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("[1.45, 1.49, 1.535, 1.575, 1.64, 1.70], [.128, .102, .080, .080, .088, 0.]","[1.45, 1.49, 1.535, 1.575, 1.61, 1.66], [.128, .102, .080, .078, .066, 0.]")   # no ledge at the back of the head
rep("R = np.maximum(R, dr) + .4 * np.minimum(R, dr) * 0;","R = .010 * np.logaddexp(R / .010, dr / .010) - .0025;")
rep("[1.45, 1.49, 1.54, 1.58, 1.64], [.128, .104, .086, .086, .088]","[1.45, 1.49, 1.54, 1.58, 1.64], [.128, .104, .086, .084, .078]")
rep("top = 1.578 + .040 * fr ** 1.6","top = 1.578 + .045 * fr ** .9")          # up to the cheekbones
rep(".125 * 0" if ".125 * 0" in s else "sag = .010 *","sag = .010 *")
rep("[.128, .122, .104, .098, .122, .176]) + fold","[.122, .122, .104, .098, .122, .176]) + fold; zc = 1.768 - S; un_ = headr(np.clip(zc, 1.45, 1.74), T) + .026; un_ = np.where(zc > 1.70, .110, un_); un_ = np.maximum(un_, np.interp(zc, [1.45, 1.49, 1.535, 1.60, 1.65], [.140, .118, .108, .098, .0])); R = .006 * np.logaddexp(R / .006, un_ / .006) - .0015")
rep("1.752 - S + sag","1.768 - S + sag")
rep("sk = np.array([(.150, .078, .047), (.115, .058, .034), (.180, .098, .062)][seed % 3])","sk = np.array([(.150, .078, .047), (.115, .058, .034), (.180, .098, .062)][seed % 3]) * .50")
rep("np.array([.27, .225, .19])","np.array([.125, .100, .085])")
open(p,'w',encoding='utf8').write(s)
t=open('work/ARMY/t_head.py',encoding='utf8').read()
t=t.replace("o.location.z = -(j // 4) * .66;","o.location.z = -(j // 4) * .66;").replace("camera((.95, 4.2, 1.40), (.95, 0, 1.26), 60); render(\"stills/ARMY/heads.png\")","camera((.95, 4.2, 1.52), (.95, 0, 1.36), 55); render('stills/ARMY/heads.png'); camera((.95, -4.2, 1.52), (.95, 0, 1.36), 55); render('stills/ARMY/headsF.png')")
open('work/ARMY/t_head.py','w',encoding='utf8').write(t)
