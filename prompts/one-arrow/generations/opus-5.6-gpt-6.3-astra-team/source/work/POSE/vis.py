import sys; sys.path.insert(0,'core'); import json, numpy as np; from mathutils import Quaternion, Vector
import fighters as FT, samurai as SM, battle as BT, path as PT
R=json.load(open('core/cams/FILM.json'))["f"]
for n,m in FT.men().items():
    p=(m["M"]@SM.place_matrix(BT.P[m["pose"]])).translation; q=Vector((p.x,p.y,1.1)); vis=[]; dmin=(9,0)
    for r in R:
        v=Quaternion(r["quat"]).inverted()@(q-Vector(r["loc"])); d=v.length; k=18/r["lens"]
        if -v.z>0.2 and abs(v.x)<-v.z*k+.6 and abs(v.y)<-v.z*k*.5625+.9: vis.append(r["n"]); dmin=min(dmin,(round(d,2),r["n"]))
    g=[]; 
    for f in vis:
        if g and f<=g[-1][1]+2: g[-1][1]=f
        else: g.append([f,f])
    print('%-9s x %.2f y %.2f closest %.2f m at f%d  visible %s'%(n,p.x,p.y,dmin[0],dmin[1],g))
