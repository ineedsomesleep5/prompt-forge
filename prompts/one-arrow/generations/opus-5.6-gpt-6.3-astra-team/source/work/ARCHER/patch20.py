p = 'work/ARCHER/hair/sim.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
# comb: a solid wedge that keeps the drawing hand, the nock and the cheek free. The mane is thrown back over the drawing arm
rep("def samp(p):", """if pose=='DRAW':
    ax_=[lo[i]+(np.arange(S.shape[i])+.5)*H for i in range(3)]; XX,YY,ZZ=np.meshgrid(*ax_,indexing='ij'); xb=np.interp(ZZ,[1.30,1.47,1.50,1.665],[-.325,-.325,-.300,-.085]); ed=.055-YY      # free side: x < xb(z)
    g=(XX>xb)&(YY<.055)&(ZZ<1.665); D_=(ndi.distance_transform_edt(~g)-ndi.distance_transform_edt(g)).astype('f4')*H; S=np.minimum(S,ndi.gaussian_filter(D_,1.2)); Gx=np.stack(np.gradient(S,H),0).astype('f4'); Gv=np.moveaxis(Gx,0,-1).copy(); Gv/=np.linalg.norm(Gv,axis=3,keepdims=True)+1e-6
def samp(p):""")
rep("(wind(t)[None,None]-Vv)*drag*drv", "((lambda q:q[None,None] if q.ndim==1 else q[:,None])(wind(t))-Vv)*drag*drv")
a = s.index("    FW=np.array([-.35,1.5,0.])"); b = s.index("elif pose in('STANCE','REST'):")
s = s[:a] + """    FW=np.array([-1.55,.75,.10]); ph=gr@np.array([9.,14.,6.]); ph2=gr@np.array([-21.,17.,11.])      # locks answer one after the other; the air runs back along his arm
    def w(t):
        g1=.85+.55*np.sin(2.9*t+ph)+.40*np.sin(7.3*t+1+ph2)+.9*np.exp(-((t-2.10)/.16)**2); return FW[None]*g1[:,None]+np.stack([0*ph,.35*np.sin(5.1*t+ph2),.45*np.sin(4.3*t+1.7*ph)],1)
    X,_=simulate(X,lambda t:G,w,1.2,drag=2.1,tf=1.3); TS=np.linspace(.01,1.05,11); X,K=simulate(X,lambda t:G,lambda t:w(t+1.2),1.06,drag=2.1,snap=TS,tf=1.3)
""" + s[b:]
rep("NL=80 if pose=='CLASH' else 330 if pose=='DRAW' else 88", "NL=80 if pose=='CLASH' else 210 if pose=='DRAW' else 88")
rep("(.62 if pose=='DRAW' else 1.)", "(.74 if pose=='DRAW' else 1.)")
rep("stray=rng.random(N)<.075", "stray=rng.random(N)<(.115 if pose=='DRAW' else .075); fly=stray&(rng.random(N)<.30)")
rep("off[stray]+=noise1(nst,.011,1.3)*sm(.1,1,s)[None,:,None]+noise1(nst,.002,5)*sm(.1,.6,s)[None,:,None]", """off[stray]+=noise1(nst,.011,1.3)*sm(.1,1,s)[None,:,None]+noise1(nst,.002,5)*sm(.1,.6,s)[None,:,None]
if pose=='DRAW': off[fly]+=noise1(fly.sum(),.030,.9)*sm(.15,1,s)[None,:,None]+noise1(fly.sum(),.006,3.2)*sm(.1,.7,s)[None,:,None]      # single dry hairs that stand off""")
rep("deg=3; A=np.vander", "deg=5 if pose=='DRAW' else 3; A=np.vander"); rep("for i in range(4)])  # (4,N,M,3)", "for i in range(deg+1)])  # (deg+1,N,M,3)"); rep("for i in range(4))-keys[2])", "for i in range(deg+1))-keys[2])")
open(p, 'w', encoding='utf8').write(s)
# motion group: any degree
p = 'work/ARCHER/hair/hairlib.py'; s = open(p, encoding='utf8').read()
rep("cur=at('c3')\n    for k in ('c2','c1',None):", "cur=at('c5')\n    for k in ('c4','c3','c2','c1',None):")
open(p, 'w', encoding='utf8').write(s)
