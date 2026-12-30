import sys, os; sys.path.insert(0,'core'); import bpy, math, json
from mathutils import Vector
import fighters as FG, battle as BT, samurai as SM, path, cam
def man(name, tau):
    m = FG.men()[name]; p = BT.P[m["pose"]]; M = m["M"].copy(); M.translation.z += FG.ground(*M.translation.xy) + .02; q = BT.moved(p, .11 * math.tanh(tau / .11)); return M @ SM.place_matrix(p), SM.solve(q), p.get("weapon")
r=lambda v:[round(x,2) for x in v]
for n in FG.men():
    try: W,D,w=man(n,-.02)
    except Exception as e: print("MEN",n,"-",e); continue
    h=W@D["head"]@Vector((0,-.1,1.62)); X=W@D["sword"]; L={"naginata":1.66,"yari":2.15}.get(w,.72); tip=X@Vector((0,0,L)); b=X@Vector((0,0,-.3 if not w else -1.))
    d,f=cam.near(tip,(250,440)); dh,fh=cam.near(h,(250,440)); px=cam.project(h,max(250,fh-14))
    print("MEN",n,FG.men()[n]["pose"],w,"head",r(h),"tip",r(tip),"butt",r(b),"tip-lens %.2f f%d"%(d,f),"head-lens %.2f f%d"%(dh,fh),"14f before: x%.2f y%.2f"%px[:2])
