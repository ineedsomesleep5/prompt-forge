"""who stands where in the picture: view.py stage|core frames.."""
import numpy as np, json, sys
D='work/ARMY/stage/' if sys.argv[1]=='stage' else 'core/'
F={e['n']:e for e in json.load(open('core/cams/FILM.json'))['f']}; d=np.load(D+'army_layout.npz'); men=d['men']; S=json.load(open(D+'army_meta.json'))['soldiers']; A=json.load(open(D+'army_actors.json'))
rows=[(m[0],m[1],1.72*m[3],f"{S[int(m[4])]['pose']}{int(m[4])}/{S[int(m[4])]['outfit']['hat']}/{S[int(m[4])]['outfit']['back']}") for m in men if m[0]<30 and abs(m[1])<6]+[(a['at'][0],a['at'][1],1.72,'**'+a['name']) for a in A]
for f in map(int,sys.argv[2:]):
    e=F[f]; w,x,y,z=e['quat']; R=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]); out=[]
    for r in rows:
        q=(np.array(r[:3])-e['loc'])@R; D_=-q[2]
        if .15<D_<3.2: u=q[0]/D_*e['lens']/18; v=q[1]/D_*e['lens']/18/.5625
        else: continue
        if abs(u)<1.25: out.append((round(float(D_),2),round(float(u),2),round(float(v),2),r[3]))
    print(f,[round(v,2) for v in e['loc']]); [print('    dist %.2f  x %+.2f  y %+.2f  %s'%o) for o in sorted(out)[:12]]
