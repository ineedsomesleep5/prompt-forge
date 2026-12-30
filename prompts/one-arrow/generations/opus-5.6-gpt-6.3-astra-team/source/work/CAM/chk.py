import sys, os; sys.path.insert(0,'core'); sys.path.insert(0, os.environ.get('PATHDIR','core')); import cam, path, math
import os,json
if os.environ.get('CAM_OUT'): cam._c['FILM']=json.load(open(os.environ['CAM_OUT']))
A=lambda f,s:[path.tip(f)[i]+path.axis(f)[i]*s for i in range(3)]
def fr(t): a,b,c=(list(map(int,t.split('-')))+[1])[:3]; return range(a,b+1,c)
for f in fr(sys.argv[1]):
    e=cam.at(f); g=cam.at(f-1); L=e['loc']; r=[]
    for n,p in [('tip',A(f,0)),('mid',A(f,-.45)),('nock',A(f,-.92))]+([('faceB',(0,.10,1.62)),('fistL',(.8,.02,1.44)),('stave',(.8,.022,1.6))] if f<150 else [])+([('eyeA',(79.888,0,1.6))] if f>600 else [])+([('cross',(38,0,1.43))] if 330<f<400 else []):
        x,y,z=cam.project(p,f); r.append(f"{n} {x:.2f},{y:.2f}" if z>.01 else f"{n} --")
    d=e['dir']; q=sum(a*b for a,b in zip(e['quat'],g['quat'])); print(f"f{f} loc {L[0]:.2f},{L[1]:.2f},{L[2]:.2f} yaw {math.degrees(math.atan2(d[1],d[0])):.0f} L{e['lens']:.0f} turn {2*math.degrees(math.acos(min(1,abs(q)))):.1f} v {math.dist(L,g['loc'])*24:.1f} |",'  '.join(r))
