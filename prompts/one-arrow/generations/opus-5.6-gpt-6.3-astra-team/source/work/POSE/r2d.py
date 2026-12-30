f='work/POSE/wear.py'; s=open(f,encoding='utf8').read(); L=s.split('\n')
i=next(k for k,l in enumerate(L) if l.lstrip().startswith('R2 = 30 * F;')); print(L[i][-260:]); print(L[i+1][:200])
L[i]='''    R2 = 34 * F; C = C * F; T = np.linspace(0, 2 * math.pi, C, endpoint=False); a = np.linspace(-2.0, 2.2, R2)[:, None]; TT = np.tile(T, (R2, 1)); u_ = a * 1.0      # two loose turns lying low on the collar, close to the neck: outside 19-20 cm across, so the neck shows between them and the jaw
    fold = .0035 * noise(TT, a * .3, seed + 3, 3) + .0030 * np.abs(noise(TT, a * .8, seed + 4, 6)) + .0042 * np.maximum(0, np.sin(a * 6.5 + 1.3 * noise(TT, a * .2, seed + 8, 3) + 1.1 * np.sin(TT * 2 + seed))) ** 1.5 - .0050 * np.exp(-((a - .15 - .25 * np.sin(TT + seed)) / .20) ** 2)
    big = .076 + .004 * np.abs(np.sin(TT)); ra, rz = .0150 + fold, .0235 + fold'''
L[i+1]='''    Z2 = 1.476 - .016 * np.cos(TT) + .005 * np.sin(2 * TT + seed); q_ = big + ra * np.cos(a); X = np.stack([q_ * np.sin(TT), -.028 - q_ * np.cos(TT), Z2 + rz * np.sin(a)], -1); o.append(grid("POSE_scarf", X, c, cloth_mat, (.62, .16), .0018, "neck"))'''
s='\n'.join(L); s=s.replace("G = np.maximum(G, smooth(G, 14)); G = smooth(G, 5) + .0075","G = np.maximum(G, smooth(G, 7)); G = smooth(G, 3) + .0060")
open(f,'w',encoding='utf8',newline='\n').write(s)
