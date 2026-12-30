import sys; sys.path.insert(0,'core'); from common import *; import fighters as FT, battle as BT, samurai as SM, path as PT, json
R={r["n"]:r for r in json.load(open(P("core","cams","FILM.json")))["f"]}; T0=PT.tw(385)
for n,m in FT.men().items():
    p=(m['M']@SM.place_matrix(BT.P[m['pose']])).translation; a=next((f for f in range(1,846) if (Vector(R[f]['loc'])-Vector((p.x,p.y,1))).length<9),0); h=next((f for f in range(1,846) if p.x-R[f]['loc'][0]<1.2),0); b=next((f for f in range(1,846) if p.x-R[f]['loc'][0]<.0),0)
    print('TP %-9s x %.1f y %.1f near f%d hero f%d gone f%d  ms %.1f %.1f %.1f'%(n,p.x,p.y,a,h,b,*[(PT.tw(q)-T0)*1000 for q in (a,h,b)]), BT.P[m['pose']]['place'])
