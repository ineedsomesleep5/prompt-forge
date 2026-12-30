p = "seats/DECAY/props.py"; s = open(p, encoding="utf8").read(); L = s.split("\n")
i = next(k for k, l in enumerate(L) if "fx, fy = ct.FOUNTAIN; coins(C" in l); L[i] = '    fx, fy = ct.FOUNTAIN; reg("coins in the fountain, wishes nobody collected (SHELL\'s, under its water)", (fx, fy - .9, .10), .024, "")      # SHELL owns the bowl, the coins and the water at z .315'
j = next(k for k, l in enumerate(L) if "DECAY_fountain_water" in l); L[j] = ""
s = "\n".join(L); a = "np.full(90, .1725)"; assert a in s; s = s.replace(a, "np.full(90, .3155)"); open(p, "w", encoding="utf8").write(s); print("fountain ok")
