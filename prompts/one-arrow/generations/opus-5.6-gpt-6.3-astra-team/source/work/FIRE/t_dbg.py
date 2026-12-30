import sys, numpy as np; sys.path[:0]=["work/FIRE","core"]; import sim, march, sets
for nm in sys.argv[1:]:
    D=sets.SETS[nm]; q=D["dx"]; S=sim.Sim(**{**dict(n=tuple(int(round(a/q/16))*16 for a in D["size"]),dx=q,org=D["org"],caps=D["caps"]),**D["sim"]}); V=march.State(S,**D["st"])
    for k in range(int(.6*S.hz)):
        S.step()
        if k%40==0: Z=S.Z.numpy(); print(nm,S.n,round(S.t,3),"Zmax",Z.max(),"sum",Z.sum(),"nan",int(np.isnan(Z).sum()),"w",np.nanmax(np.abs(S.w.numpy())),flush=True)
    V.grab(); S.step(); V.grab()
    for s0,s1 in ((-1e6,1e6),(-1e6,0.),(0.,1e6),(-50.,0.),(0.,50.)):
        a=V.image(S.t,[(-9,.5,1.7)],[(0,1.6,3.2)],[(0,-2.4,0)],[(0,0,-3.2)],240,320,ref=(0,0,0),nrm=(-1,0,0),s0=s0,s1=s1); print("  slice",s0,s1,"max",a.reshape(-1,4).max(0))
    d=sim.wp.zeros(S.n,dtype=sim.wp.float32); S.step(); sim.wp.launch(sim.divergence,S.n,[S.u,S.v,S.w,S.Z,S.zst,0.,d]); print(nm,"left divergence rms",float(np.sqrt((d.numpy()**2).mean())),"before",float(np.sqrt((S.lv[0][1].numpy()**2).mean())))
