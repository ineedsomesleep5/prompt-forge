import json,math,sys
R={r["n"]:r for r in json.load(open('core/cams/FILM.json'))["f"]}
who={'cross1':(37.8,.64),'cross2':(38.2,-.62),'charge1':(43.5,1.2),'run1':(46.5,1.6),'stagger1':(43.9,-1.5),'grap':(41,-1.8),'thrust2':(41.9,3.6),'parry2':(39.0,3.4),'crawl1':(36.1,-.9),'smash1':(34.3,2.4),'kneel1':(34.9,1.1)}
for a in sys.argv[1:]: n,x,y=a.split(','); who[n]=(float(x),float(y))
for f in (344,353,358,363,372,385,392,400,410,420,430):
    L=R[f]['loc']; print(f,' '.join('%s %.0f..%.0f'%(n,-math.degrees(math.atan2(y+.35-L[1],x-L[0])),-math.degrees(math.atan2(y-.35-L[1],x-L[0]))) for n,(x,y) in who.items() if x>L[0]+.4))
