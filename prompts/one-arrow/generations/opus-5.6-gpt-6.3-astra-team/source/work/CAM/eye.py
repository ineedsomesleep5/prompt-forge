"""eye.py [file]  B8 framing: width of the picture at the eye (cm), where eye and point sit, blur in 1920-px of both"""
import json,sys,math
sys.path.insert(0,'core'); import path
F=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'core/cams/FILM.json'))['f']; E=(79.888,0,1.60); prev=None
for n in range(770,848,int(sys.argv[2]) if len(sys.argv)>2 else 6):
    e=F[n-F[0]["n"]]; assert e['n']==n; w,x,y,z=e['quat']; R=(1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)); U=(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)); D=(-2*(x*z+w*y),-2*(y*z-w*x),-(1-2*(x*x+y*y)))
    def P(p):
        d=[a-b for a,b in zip(p,e['loc'])]; g=lambda v:sum(a*b for a,b in zip(d,v)); q=g(D); k=e['lens']/36; return .5+k*g(R)/q,.5-k*16/9*g(U)/q,q
    a=P(E); b=P(path.tip(n)); W=36/e['lens']*a[2]*100; A=e['lens']/e['fstop']; bl=lambda q:A*abs(q-e['focus'])/q*e['lens']/36/ (e['focus']*1000)*1920
    print(f"f{n} width {W:5.2f} cm  rate {0 if prev is None else math.log(prev/W)*100:5.2f}%  eye {a[0]:.3f},{a[1]:.3f} d {a[2]:.3f}  point {b[0]:.3f},{b[1]:.3f} d {b[2]:.3f}  lens {e['lens']:.1f} f/{e['fstop']:.0f} focus {e['focus']:.3f} blur px eye {bl(a[2]):.1f} point {bl(b[2]):.1f} loc {[round(v,3) for v in e['loc']]}"); prev=W
