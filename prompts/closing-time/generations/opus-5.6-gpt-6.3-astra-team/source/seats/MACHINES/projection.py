"""Measure visible tube bounds at the front arcade once camera or event timing changes."""
from framing import *
p=json.loads((Path(__file__).resolve().parents[1]/'SHOPS'/'placement.json').read_text(encoding='utf-8-sig'))
events={r['id']:r for r in ct.events()}
def edges(q,f):
    origin=np.array(q['pos']);a=np.radians(q['yaw'])
    out=[]
    for y in (-.265,.265):
        for z in (-.20,.20):
            x=.067-.219*z
            u,v,d=project(f,origin+np.array((x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a),1.325+z*.976)))
            if d>0:out.append((u*ct.RES[0],v*ct.RES[1]))
    if len(out)<4:return (-500,-500)
    return min(x for x,y in out),max(x for x,y in out)
if __name__=='__main__':
    print('Camera',ct.load('camera.json')['version'])
    for q in p['placements']:
        if q['asset']!='CAB':continue
        e=events[q['event']];start=e['frame'];windows=range(start,start+50)
        a=[(f,edges(q,f)) for f in windows]
        visible=[f for f,(l,r) in a if l>=0 and r<=ct.RES[0]]
        print(e['id'],start,'complete tube', (min(visible),max(visible)) if visible else 'none',
              'incl title',sum(f>=start+8 for f in visible),'frames. left at full on',round(edges(q,start+8)[0],1))
