# which particles of the barrel fall on the picture places of the round puffs at 285
import sys, numpy as np; sys.path.insert(0,'.'); import white; from skin import view, cam
f=285; q=np.load("C:/Users/Guest/museum_water_cache/water_wave/barJ/s_%04d.npz"%f); w=white.load(q,q["n"],float(q["h"]),q["o"]); u,z=view(w["X"],cam(f))
for a,b in ((980,1165),(1160,1155),(915,1240),(1040,1080)):
    m=(np.hypot(u[:,0]-a,u[:,1]-b)<28)&(z>1); i=np.nonzero(m)[0]; print((a,b),len(i)); [print("   ",w["X"][j].round(1),"z %.0f age %.2f s %.2f m %.2f"%(z[j],w["age"][j],w["s"][j],w["m"][j])) for j in i[np.argsort(z[i])][:6]]
