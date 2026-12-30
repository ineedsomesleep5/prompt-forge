def ed(f,L):
    s=open(f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w',encoding='utf8',newline='\n').write(s)
ed('work/POSE/compact.py',[('g = n.vertex_groups.new(name=b); g.add(','g = n.vertex_groups.new(name=o.get("swing", b)); g.add(')])
ed('work/POSE/dress.py',[
 ("v = p.get(\"vel\", {}).get(\"pelvis\", (.5, 0, 0)); h =","v = p.get(\"vel\", {}).get(\"pelvis\", (.5, 0, 0)); TR = LF.track(p, .01); trk = dict(tau=[t for t, _ in TR], bones={b: [[list(r) for r in P0 @ d_[b] @ Matrix(d[\"M\"][i].tolist())] for _, d_ in TR] for i, b in enumerate(bn) if b in D}); h ="),
 ("mode=\"CLASH\", tail=","mode=\"CLASH\", track=trk, tail="),
 ("look_soldier as LS\n","look_soldier as LS, life as LF\n"),
 ("def keyed(c, rig, D0, p, seed):","def keyed(c, rig, D0, p, name, SW):"),
 ("\n    for f in FT.FKEYS:\n        t = FT.swing(f, seed); D = SM.solve(BT.moved(p, t)); SM.apply(rig, D, f)\n","\n    if ro: bpy.context.view_layer.update(); [LF.residual(o, p, D0, P0) for o in sk]\n    if 'clash' in p: [LF.flex(o, lambda f: FT.clock(f, name), p['clash']) for o in c.objects if o.get('part') == 'ARM']\n    for f in sorted(set(FT.FKEYS) | set(range(328, 400) if 'clash' in p else ())):\n        t = FT.clock(f, name); D = SM.solve(BT.moved(p, t)); SM.apply(rig, D, f); LF.key_swing(rig, SW, t, f)\n"),
 ("        import compact as CP; CP.compact(","        SW = LF.swing_bones(c, rig, D, p)\n        import compact as CP; CP.compact("),
 ("keyed(c, rig, D, p, SM.hash_(name));","keyed(c, rig, D, p, name, SW);")])
ed('work/POSE/cloth/sim.py',[
 ("S1=POSE@np.linalg.inv(REST); order=[]; ","IR=np.linalg.inv(REST); S10=POSE@IR; TRK=INFO.get('track'); S1=S10\nif TRK: TT=np.array(TRK['tau']); SK=np.stack([np.array(TRK['bones'][b],float)@IR[i] for i,b in enumerate(bones)],1); S1=SK[0]\norder=[]; "),
 ("Vp=np.einsum('vb,bij,vj->vi',W,S1[:,:3,:3],V)+W@S1[:,:3,3]","Vp=np.einsum('vb,bij,vj->vi',W,S10[:,:3,:3],V)+W@S10[:,:3,3]"),
 ("SUB=1200; dt=1/SUB;","""if TRK:
    ib=bones.index('pelvis'); offx=lambda t:0.; blend=lambda t:sm(t/.75)
    def body_at(t):
        tau=t-t_key
        if tau<=TT[0]: return skin(float(blend(t)))
        k=min(len(TT)-2,int((tau-TT[0])/(TT[1]-TT[0]))); u=(tau-TT[k])/(TT[k+1]-TT[k]); return SK[k]*(1-u)+SK[k+1]*u
    pel=lambda t:(lambda S:(S[ib]@np.append(head[ib],1))[:3])(body_at(t)); saya=lambda t:(lambda A:((A@np.append(SA,1))[:3],(A@np.append(SB,1))[:3]))(body_at(t)[ib]@np.linalg.inv(S10[ib]))
SUB=1200; dt=1/SUB;"""),
 ("S=skin(float(blend(t)),tuple(UU*o)); M=","S=body_at(t) if TRK else skin(float(blend(t)),tuple(UU*o)); M="),
 ("ref=wp.vec3(*[float(q) for q in UU*vref])","rv=(pel(t+dt)-pel(t))/dt if TRK and t>t_key+TT[0] else UU*vref; ref=wp.vec3(*[float(q) for q in rv]); sa,sb=saya(t) if TRK else (SA+UU*o,SB+UU*o)"),
 ("wp.vec3(*[float(q) for q in SA+UU*o]),wp.vec3(*[float(q) for q in SB+UU*o]),.024,wp.vec3(*[float(q) for q in UU*vref*dt])","wp.vec3(*[float(q) for q in sa]),wp.vec3(*[float(q) for q in sb]),.024,wp.vec3(*[float(q) for q in rv*dt])"),
 ("wp.launch(floor,n,[x,xp,im,layer,.012,wp.vec3(*[float(q) for q in UU*vref*dt])]","wp.launch(floor,n,[x,xp,im,layer,.012,wp.vec3(*[float(q) for q in (UU*vref*dt if not TRK else np.zeros(3))])]"),
])
ed('work/POSE/far.py',[("key=lambda i: abs(list(o.data[\"keys_ms\"])[i]))","key=lambda i: abs(list(o.data[\"keys_ms\"])[i] - 1000 * FT.clock(near_frame(n) - 12, n)))")])
