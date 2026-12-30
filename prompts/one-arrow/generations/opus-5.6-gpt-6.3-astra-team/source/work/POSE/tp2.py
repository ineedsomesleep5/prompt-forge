import sys; sys.path.insert(0,'core'); from common import *; import fighters as FT, battle as BT, samurai as SM, path as PT, json
R={r["n"]:r for r in json.load(open(P("core","cams","FILM.json")))["f"]}
for f in (300,325,345,360,375,385,395,410,425): print('TIP f%d %.2f'%(f,PT.tip(f)[0]-R[f]['loc'][0]))
T0=PT.tw(385); print('MOM',{n:round((FT.moment(n)-T0)*1000,1) for n in FT.men()}); print('S',[(f,round(FT.clock(f,'cross1'),4)) for f in (320,330,334,340,350,363,367,375,380,385,392,400,410,430)])
import re
for n in FT.men():
    w=0; txt=''
    for k in range(-10,11):
        r=[]; q=BT.moved(BT.P[FT.men()[n]['pose']],k*.01); D=SM.solve(q,r); g=[float(re.search(r'gap ([\d.]+)',x)[1]) for x in r]; b=[float(x.split('wrist-bend')[1]) for x in r if 'wrist' in x]; 
        if k in(-8,-5,-3,0,3,5): txt+=' %d:%s/%s'%(k*10,'+'.join('%.0f'%x for x in g),'+'.join('%.0f'%x for x in b))
    print('GAP %-9s'%n,txt)
