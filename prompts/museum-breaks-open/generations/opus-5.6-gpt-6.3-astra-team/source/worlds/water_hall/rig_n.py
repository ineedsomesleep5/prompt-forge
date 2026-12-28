r"""New water in the hall (frames -29..150).  Load handler round shared/run.py: final/hall.blend is only read, everything new lives in memory.  Owner: water_hall
blender -b --factory-startup --threads 8 --python worlds/water_hall/rig.py -- --world hall --blend final/hall.blend --frames 1 --res-pct 50 --spp 32 --outdir ...
env: WTAG = folder in the cache (a), WS = settings k=v,k=v"""
import bpy, sys, os, runpy, time
import numpy as np
from bpy.app.handlers import persistent
R = "D:/Blender Videos/museum"; HERE = R+"/worlds/water_hall"; CACHE = "C:/Users/Guest/museum_water_cache/water_hall"; sys.path.insert(0, R+"/shared"); sys.path.append(HERE)
import out
A = dict(chop=.040, rip=.016, fine=.0060, rough=.045, clear=5., sig=1., foam=1., lo=.05, hi=.80, pr=1., lone=1., key=1., fill=.35, rim=1., glow=.06, low=.45, thr=1., pts=1., mist=1.5, sky=900., bd=1., refl=.8, side=1050., fbase=.10, wbase=.05, fsig=3., calm=.08, frip=5.5, ff0=.012, ff1=.05, sink=.16, horn=.6, bare=.92, slam=6.3, rest=1., rend=2.45, rcap=.80, hit=14, fthin=.25, hard=7., brk=1., rmax=.0065, wchop=.30, fcov=1.2, fspr=.60, fbud=9., mg=.45, mw=.25, fk=8., tr=.43, fsz=.42, fmax=.0075, fe=1.5, tear=.85, wrefl=1., wcap=.45, wrough=.07, l1=9., l2=3.8, l3=1.7, lh=6., thru=.67, mirr=.6, kit=8., e0=1.5, e1=2.7, ch=1.2, ch0=.35, pk=2.1, foff=.05, frefl=1., frough=.02, sclr=.30, sabs=1., srip=.9, smir=2.8, sem=.30, sbody=.55, lgain=8.5, ffoam=0., grip=.35, gchop=0., gmir=1.0, gmax=.45, ggr=1., dbd=2.8, dem=1.7, dth=.9, dsl=1.3, dlo=.55, dtr=.5, fchop=-1., fclr=.085, fabs=.32, fthg=1.7, fref=1.3, fem=2.6, asee=.8, lmir=1.5, sbn=2.6, slow=.85, rfk=2.2, rmist=.22, sfoam=.10, shine=.38, canvas=1., veil=.55, nlo=.10, nhi=.80, nk=.70, nb=.02, npk=.16, nl1=6.5, nl2=2.4, nl3=.62, nh=7., nrip=1.2, nbd=1., nrefl=1.7, ncap=.92, nrough=.010, nthin=.55, nveil=.34, ntr=.55, nch=1., nkeep=1., nsig=2.2, skyg=0., lump=.55, nem=.45, sren=0., brk2=0., scov=1., crest=1., cthin=.7, cae=.12, cro=.45, frag=0., puff=1., nedge=.55, nhal=.55, nthk=1., nl4=.21, schop=.085, srough=.014, rkeep=.46)
A.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("WS", "").split(",") if "=" in k}); TAG = os.environ.get("WTAG", "a"); FTAG = os.environ.get("FTAG", "f")
OLD = ["HL_wave", "HL_claws", "HL_wavefoam", "HL_skirt", "HL_pour", "HL_mist", "HL_rimsplash", "HL_flood", "HL_flooddrops", "HL_crown", "HL_hit", "HL_breach", "HL_curtain"]
def coll(n, *obs):
    c = bpy.data.collections.get(n)
    for o in obs:
        if c and o.name not in c.objects: c.objects.link(o)
def water_mat(sea=False):
    from gate import E, node, out as O, put, vm, vec, xyz
    m = bpy.data.materials.new("WH_sea" if sea else "WH_water"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); at = lambda n, k=2: O(node(nt, "ShaderNodeAttribute", attribute_name=n), k)
    def noise(v, s, d=2., r=.5, k=0, w=0.): return O(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": s, "Detail": d, "Roughness": r, "Distortion": w}), k)
    def val(n, x): q = nt.nodes.new("ShaderNodeValue"); q.name = q.label = n; q.outputs[0].default_value = x; return E(nt, q.outputs[0])
    def mix(k, a, b): n = node(nt, "ShaderNodeMix", {0: k}, data_type="RGBA"); put(nt, a if not isinstance(a, tuple) else (*a, 1), n.inputs[6]); put(nt, b if not isinstance(b, tuple) else (*b, 1), n.inputs[7]); return O(n, 2)
    def ms(k, a, b): n = nt.nodes.new("ShaderNodeMixShader"); put(nt, k, n.inputs[0]); nt.links.new(a, n.inputs[1]); nt.links.new(b, n.inputs[2]); return n.outputs[0]
    def add(a, b): n = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(a, n.inputs[0]); nt.links.new(b, n.inputs[1]); return n.outputs[0]
    ae, th = at("ae"), at("th"); w0 = val("w0", 1.); w1 = 1-w0; q0, q1 = at("r0", 1), at("r1", 1); dist = O(node(nt, "ShaderNodeCameraData"), 2); near = dist.step(26., 9.); mid = dist.step(60., 22.)
    ridge = lambda n: 1-(((n-.5)*3.4)**2+.05).sqrt()
    soft = lambda n: (n-.5)*2.4
    def H(q):
        """what is too small for the mesh: ripples of 15 cm down to 1.5 cm with sharp crests"""
        g = noise(q, .5, 1.).step(.30, .70)*.7+.3; wq = vm(nt, "ADD", q, vm(nt, "SCALE", noise(q, 1.3, 1., .5, 1), .35)); return ((ridge(noise(wq, 6.5, 2., .5))*.6+soft(noise(q, 7.5, 1., .5))*.5)*A["rip"]*mid+(ridge(noise(wq, 19., 2., .6))*.7+soft(noise(q, 34., 1.5, .6))*.4)*A["fine"]*near)*g
    def F(q):
        """lace: torn foam, 0..1 with about equal shares"""
        wq = vm(nt, "ADD", q, vm(nt, "SCALE", noise(q, 2.2, 3., .6, 1), .55)); v = O(node(nt, "ShaderNodeTexVoronoi", {"Vector": wq, "Scale": 3.1, "Detail": 1.6, "Roughness": .62, "Lacunarity": 2.3}, feature="F1", normalize=True), 0); return (v*1.25+(noise(wq, 5.5, 4., .68)-.5)*1.05).clamp()
    h = H(q0)*w0+H(q1)*w1; lace = F(q0)*w0+F(q1)*w1
    web = bpy.data.images.load(HERE+"/tex/lace.png", check_existing=True); web.colorspace_settings.name = "Non-Color"
    def W(q, s, off): t = node(nt, "ShaderNodeTexImage", {0: vm(nt, "ADD", vm(nt, "SCALE", q, 1./s), off)}, projection="BOX", projection_blend=.25); t.image = web; c = node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}); return O(c, 0), O(c, 1), O(c, 2)
    fl = val("flood", 0.); chn = val("churn", 0.); fo = val("foamy", 1.); sh = val("shine", 1.); base = noise(q0, .33, 3., .6)*w0+noise(q1, .33, 3., .6)*w1; cov = (ae.step(A["lo"], A["hi"], kind="LINEAR")*A["foam"]*1.05*(fo*.4+.6)+base.step(.40, .75)*(fl*A["fbase"]+A["wbase"])*fo).min(.97)
    if not sea: cf_ = ae.step(A["lo"], A["hi"], kind="LINEAR").max(A["fbase"]); cf_ = (cf_+(1-cf_.step(.75, 1.05))*(at("pat")*(cf_*.55+.30)*A["pk"]-A["foff"])).clamp().min(.97); cov = cov*(1-fl)+cf_*fl; pz_ = xyz(nt, O(node(nt, "ShaderNodeNewGeometry"), 0))[2]; cov = cov*(1-val("floor", 0.)*pz_.step(5.5, 2.8)*(1-at("pat").step(-.25, .40))*A["bare"])      # the sheet that runs over the floor is torn: dark water between the foam
    else: cov = ae.min(.97)
    def FO(q):
        """foam as real lace: big nets, small nets in them, bubbles; it opens in holes before it goes"""
        T1, _, _ = W(q, A["l1"], (.13, .57, .31)); T2, _, _ = W(q, A["l2"], (.71, .23, .44)); T3, _, _ = W(q, A["l3"], (.37, .81, .19)); br = (T3-.5)*A["brk"]
        a = ((T1+br*.16-(1-cov))*A["lh"]+.5).clamp(); b = ((T2+br*.22-(1-cov*.80))*A["lh"]*.8+.5).clamp(); v = ((T1*.45+T2*.55+br*.25-(1-cov*1.35-.02))*2.6).clamp()*.34; hole = (((T3-.36)*3.4+.5).clamp()+(cov-.70).max(0)*2.2).min(1.); hole = hole*A["tear"]+(1-A["tear"]); return (a.max(b*.90)*hole).max(v*(hole*.6+.4)), T2*.55+T3*.45, T3
    f0_, g0_, b0_ = FO(q0); f1_, g1_, b1_ = FO(q1)
    if not sea: plain = ((cov-.22)*1.5).clamp()*.80+.02; k0_, k1_ = at("k0"), at("k1"); f0_, f1_ = f0_*k0_+plain*(1-k0_), f1_*k1_+plain*(1-k1_); g0_, g1_, b0_, b1_ = [(q-.5)*k+.5 for q, k in ((g0_, k0_), (g1_, k1_), (b0_, k0_), (b1_, k1_))]      # drawn out more than 2 to 1: no hair, milky water instead
    ga = cov.step(.0, .05); fa = ((f0_*w0+f1_*w1-.10)*1.22).clamp()*ga; fa = fa*(1-chn)+((cov*1.25-.10).clamp()*(b0_*w0+b1_*w1).step(.15, .75, .45, 1.))*chn; lace = g0_*w0+g1_*w1; fn_ = b0_*w0+b1_*w1; veil = (cov*.9).clamp()
    hb = node(nt, "ShaderNodeBump", {"Height": h*(1-fa*.7)*(fl*(A["frip"]-A["wchop"])+A["wchop"])+fa*(lace*.022+fn_*.012)*(1-fl*.45), "Strength": 1., "Distance": 1.}).outputs[0]
    sg = fl*(A["fsig"]-A["sig"])+A["sig"]; ab = vec(nt, (th*-2.6*sg).exp(), (th*-.62*sg).exp(), (th*-.50*sg).exp()); thin = (th*-1.1*sg).exp()
    veil = veil*A['veil']; body = mix((thin*.75*(fl*(A["fthin"]-.67)+.67)+veil*.30).clamp(), (.0020*A['bd'], .0165*A['bd'], .0205*A['bd']), (.020, .135, .135)); body = mix(veil*.40, body, (.055, .21, .21))
    df = node(nt, "ShaderNodeBsdfDiffuse", {0: body, "Normal": hb}).outputs[0]; tr = node(nt, "ShaderNodeBsdfTranslucent", {0: vm(nt, "MULTIPLY", ab, (.18*A['tr'], .54*A['tr'], .49*A['tr'])), "Normal": hb}).outputs[0]
    rf = node(nt, "ShaderNodeBsdfRefraction", {0: vm(nt, "MULTIPLY", ab, (.92, .98, .98)), "Roughness": .0, "IOR": 1.333, "Normal": hb}).outputs[0]
    inn = ms((th*-A["clear"]).exp()*(1-veil*.8), add(df, tr), rf); fr = O(node(nt, "ShaderNodeFresnel", {0: 1.333, "Normal": hb})); gl = node(nt, "ShaderNodeBsdfGlossy", {0: (.80, .91, .95, 1), "Roughness": veil*.20+fl*(A["frough"]-A["wrough"])+A["wrough"], "Normal": hb}).outputs[0]; wat = ms((fr*(fl*(A['frefl']-A['wrefl'])+A['wrefl'])*sh).min(fl*(.6-A['wcap'])+A['wcap']), inn, gl)
    fc = mix((lace*.62+fn_*.55).clamp(), (.70, .84, .86), (.94, .965, .95)); fd = ms(.42, node(nt, "ShaderNodeBsdfDiffuse", {0: fc, "Normal": hb}).outputs[0], node(nt, "ShaderNodeBsdfTranslucent", {0: fc, "Normal": hb}).outputs[0])
    if sea:      # foam of round cells, as in the flood
        fall = val("fall", 0.); gls = val("glass", 0.); abv = val("above", 0.); abl = val("abl", 1.); abm = val("abm", 1.); see = fall.max(abv*A["asee"]); srip = gls*(A["grip"]-A["srip"])+A["srip"]; wf_ = vm(nt, "ADD", q0, vm(nt, "SCALE", noise(q0, .9, 2., .5, 1), .9)); cov = (cov+fall*((noise(wf_, .55, 3., .6)-.36)*2.3).clamp()*A["ffoam"]).clamp()      # where the sea tears and comes down it is white and rough, no melted glass
        cell = bpy.data.images.load(HERE+"/tex/cells.png", check_existing=True); cell.colorspace_settings.name = "Non-Color"
        def CS(s_, off): t = node(nt, "ShaderNodeTexImage", {0: vm(nt, "ADD", vm(nt, "SCALE", q0, 1./s_), off)}, projection="BOX", projection_blend=.30); t.image = cell; return O(node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}), 0)
        c1, c2, c3 = CS(6.0, (.13, .57, .31)), CS(2.1, (.71, .23, .44)), CS(.62, (.37, .81, .19)); f_ = ((c1+(c2-.5)*.24-(1-cov*A["scov"]))*7.+.5).clamp(); g_ = ((c2-.5+cov*.55-.10)*4.+.5).clamp(); fa = f_*(g_*.55+.45)*cov.step(.0, .06); fa = (fa*(1-near*(1-(c3*2.4+.25).clamp()))).clamp(); lace = c1*.45+c2*.55; fc = mix((lace*.55+c3*.6-.1).clamp(), (.42, .60, .63), (.86, .90, .90)); fd = ms(.38, node(nt, "ShaderNodeBsdfDiffuse", {0: fc, "Normal": hb}).outputs[0], node(nt, "ShaderNodeBsdfTranslucent", {0: fc, "Normal": hb}).outputs[0])
    if sea:      # calm and glassy: one sees through it as far as the light gets, the mirror is weak and green
        wq = vm(nt, "ADD", q0, vm(nt, "SCALE", noise(q0, 1.1, 1.5, .5, 1), .55)); hc = (ridge(noise(wq, 1.9, 1.5, .5))*.62+soft(noise(wq, 1.3, 1., .5))*.35+ridge(noise(wq, 4.3, 1.5, .55))*.30)*A["schop"]*(fall*A["fchop"]+1)*(gls*(A["gchop"]-1)+1)*mid*(noise(q0, .42, 1.).step(.28, .68)*.55+.55)      # wind chop, 60 to 20 cm
        hs = node(nt, "ShaderNodeBump", {"Height": (h*srip+hc)*(1-fa*.7)+fa*lace*.015, "Strength": 1., "Distance": 1.}).outputs[0]; tb = th*(see*(A["fabs"]-1)+1)*-1.; ar = vm(nt, "MULTIPLY", vec(nt, (tb*1.15*A["sabs"]).exp(), (tb*.30*A["sabs"]).exp(), (tb*.26*A["sabs"]).exp()), (.90, .98, .97)); r1 = node(nt, "ShaderNodeBsdfRefraction", {0: ar, "Roughness": .0, "IOR": 1.333, "Normal": hs}).outputs[0]
        hv = node(nt, "ShaderNodeBump", {"Height": (h*srip+hc)*(1-fa*.7), "Strength": 1., "Distance": A["sbn"]}).outputs[0]      # the body: light and dark follow the small waves, no flat paint
        mv = node(nt, "ShaderNodeMix", {0: gls}, data_type="VECTOR"); put(nt, hv, mv.inputs[4]); put(nt, hs, mv.inputs[5]); hw = O(mv, 1); tS = (th*-.8).exp()*.8
        d1 = node(nt, "ShaderNodeBsdfDiffuse", {0: mix(gls, mix(tS, tuple(q*A["sbody"]*1.2 for q in (.0012, .0088, .0104)), tuple(q*A["sbody"]*1.2 for q in (.007, .048, .049))), mix(tS, (.0016, .0120, .0140), (.010, .070, .070))), "Normal": hw}).outputs[0]; t1 = node(nt, "ShaderNodeBsdfTranslucent", {0: vm(nt, "MULTIPLY", ar, tuple(q*A["sbody"] for q in (.033, .132, .122))), "Normal": hw}).outputs[0]
        g1 = node(nt, "ShaderNodeBsdfGlossy", {0: mix(gls*A["ggr"], (.80, .94, .96), (.40, .86, .80)), "Roughness": gls*(.035-A["srough"])+A["srough"], "Normal": hs}).outputs[0]; f1 = O(node(nt, "ShaderNodeFresnel", {0: 1.333, "Normal": hs})); gx = node(nt, "ShaderNodeNewGeometry"); px, py, pz = xyz(nt, O(gx, 0)); to = vec(nt, px*-1, 0., pz*-1+19.); d2 = px*px+(pz*-1+19.)*(pz*-1+19.); wr = O(node(nt, "ShaderNodeVectorMath", {0: hw, 1: vm(nt, "NORMALIZE", to)}, operation="DOT_PRODUCT"), 1)*.5+.5
        late = val("late", 0.); wk = wr*wr; wk = gls*(wk-wk*wk*wk*1.75)+wk*wk*wk*1.75; lt = (wk*(d2+40.)**-1.*40.*2.4+A["slow"])*(gls*(1.-(late*A["lgain"]+1)*A["sem"])+(late*A["lgain"]+1)*A["sem"])*(fall*(A["fem"]-1)+1)*(abv*(noise(vm(nt, "ADD", q0, vm(nt, "SCALE", noise(q0, .22, 1., .5, 1), 2.4)), .17, 2.5, .55).step(.32, .68)*3.7*abl+abl-1)+1)*abm*((th*-.55).exp()*-1+1); em = node(nt, "ShaderNodeEmission", {0: (.0030, .0245, .0285, 1), 1: lt}).outputs[0]      # the light that the deep water sends back: from the glass roof, stronger on slopes that face it
        eF = node(nt, "ShaderNodeEmission", {0: (.0045, .0520, .0480, 1), 1: (th*-1.6).exp()*fall*A["fthg"]}).outputs[0]
        w_ = ms((f1*(fall*(A["fref"]-1)+1)*(gls*(A["gmir"]-(late*(A["lmir"]-A["smir"])+A["smir"]))+(late*(A["lmir"]-A["smir"])+A["smir"]))).min(gls*(A["gmax"]-.62)+.62), ms((th*(see*(A["fclr"]-A["sclr"])+A["sclr"])*-1.).exp(), add(add(d1, t1), em), add(r1, eF)), g1); w_ = ms(fa, w_, fd); bk = O(node(nt, "ShaderNodeNewGeometry"), 6); r2 = node(nt, "ShaderNodeBsdfRefraction", {0: (1., 1., 1., 1.), "Roughness": .0, "IOR": 1.333}).outputs[0]
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(ms(bk, w_, r2), o.inputs[0]); return m
    # ---- the flood: smooth glassy water, small ripples, foam of round cells that lies on it
    cell = bpy.data.images.load(HERE+"/tex/cells.png", check_existing=True); cell.colorspace_settings.name = "Non-Color"
    def C1(q, s, off): t = node(nt, "ShaderNodeTexImage", {0: vm(nt, "ADD", vm(nt, "SCALE", q, 1./s), off)}, projection="BOX", projection_blend=.30); t.image = cell; c = node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}); return O(c, 0)
    cv = (ae.step(A["nlo"], A["nhi"])*A["nk"]+A["nb"]+at("pat")*A["npk"]).clamp().min(.93)
    def FN(q):
        a = C1(q, A["nl1"], (.13, .57, .31)); b = C1(q, A["nl2"], (.71, .23, .44)); c = C1(q, A["nl3"], (.37, .81, .19)); m = a+(b-.5)*.22-(1-cv); f = ((m+(c-.5)*.16*A["nedge"])*A["nh"]+.5).clamp(); g = ((b-.5+cv*.55-.10)*4.+.5).clamp(); return f*(g*.55+.45), a*.45+b*.55, b, (m*2.6+.62).clamp(), c
    def HN(q): g = noise(q, .55, 1.).step(.32, .72)*.75+.25; wq = vm(nt, "ADD", q, vm(nt, "SCALE", noise(q, 1.6, 1., .5, 1), .30)); return (soft(noise(wq, 5.5, 1.5, .5))*.0060*mid+ridge(noise(wq, 8., 1., .5))*.0014*mid+soft(noise(wq, 21., 1.5, .55))*.0013*near)*g*A["nrip"]
    a0, l0, b0, h0, c0 = FN(q0); a1, l1, b1, h1, c1 = FN(q1); pl_ = ((cv-.25)*1.1).clamp()*.60; kk0, kk1 = at("k0"), at("k1"); hal = ((h0*kk0+(1-kk0)*.35)*w0+(h1*kk1+(1-kk1)*.35)*w1).clamp()*cv.step(.02, .30); a0 = a0*kk0+pl_*(1-kk0); a1 = a1*kk1+pl_*(1-kk1); fN = (a0*w0+a1*w1).clamp(); lN = l0*w0+l1*w1; bN = b0*w0+b1*w1
    bub = c0*w0+c1*w1; near2 = dist.step(10., 4.); bu2 = C1(q0, A["nl4"], (.11, .37, .83))*w0+C1(q1, A["nl4"], (.11, .37, .83))*w1; fN = (fN*(1-near*(1-(bub*2.4+.25).clamp())*(1-(fN-.72).max(0)*2.2))).clamp(); fN = (fN*(1-near2*.55*(1-(bu2*2.6+.15).clamp())*(1-(fN-.80).max(0)*3.))).clamp()      # close to the eye the foam is full of small bubbles
    nb_ = node(nt, "ShaderNodeBump", {"Height": (HN(q0)*w0+HN(q1)*w1)*(1-fN*.6)+fN*(lN*.0045+(bN*.0016+bub*.0030)*(near*.6+.4)+bu2*.0010*near2)+hal*hal*(.0110*A["nthk"]), "Strength": 1., "Distance": 1.}).outputs[0]; sN = A["nsig"]; aN = vec(nt, (th*-2.6*sN).exp(), (th*-.62*sN).exp(), (th*-.50*sN).exp()); tN = (th*-1.1*sN).exp(); vN = ((cv*1.1-.05).clamp()*A["nveil"]).max(hal*A["nhal"])
    dp = val("deep", 0.); nz = xyz(nt, O(node(nt, "ShaderNodeNewGeometry"), 1))[2]; slo = (nz*-1+1).clamp(); tw = (th*-.75).exp()      # deep = 1: light is scattered back out of the body, more where the surface tilts and where a crest is thin
    bo = mix((tN*A["nthin"]).clamp(), mix(dp, tuple(q*A["nbd"] for q in (.0013, .0098, .0112)), tuple(q*A["dbd"] for q in (.0011, .0100, .0108))), (.012, .105, .105)); bo = mix(vN*vN*1.2, bo, (.036, .165, .165)); dN = node(nt, "ShaderNodeBsdfDiffuse", {0: bo, "Normal": nb_}).outputs[0]; uN = node(nt, "ShaderNodeBsdfTranslucent", {0: vm(nt, "MULTIPLY", aN, (.18*A["ntr"], .54*A["ntr"], .49*A["ntr"])), "Normal": nb_}).outputs[0]; eT = node(nt, "ShaderNodeEmission", {0: (.0050, .0560, .0530, 1), 1: tw*dp*A["dth"]*(slo*.8+.35)}).outputs[0]
    rN = node(nt, "ShaderNodeBsdfRefraction", {0: vm(nt, "MULTIPLY", aN, (.92, .98, .98)), "Roughness": .0, "IOR": 1.333, "Normal": nb_}).outputs[0]; eN = node(nt, "ShaderNodeEmission", {0: (.0024, .0190, .0205, 1), 1: ((th*-.55).exp()*-1+1)*(dp*((slo*A["dsl"]+A["dlo"])*A["dem"]-A["nem"])+A["nem"])}).outputs[0]; iN = ms((th*-A["clear"]).exp()*(1-vN*.8), add(add(add(dN, uN), eN), eT), rN); f2 = O(node(nt, "ShaderNodeFresnel", {0: 1.333, "Normal": nb_})); gN = node(nt, "ShaderNodeBsdfGlossy", {0: (.92, .97, 1., 1), "Roughness": A["nrough"], "Normal": nb_}).outputs[0]; wN = ms((f2*A["nrefl"]*sh).min(A["ncap"]), iN, gN)
    fk_ = mix((lN*.55+bN*.25+bub*.45-.12).clamp(), (.42, .60, .63), (.86, .90, .90)); fN2 = ms(.38, node(nt, "ShaderNodeBsdfDiffuse", {0: fk_, "Normal": nb_}).outputs[0], node(nt, "ShaderNodeBsdfTranslucent", {0: fk_, "Normal": nb_}).outputs[0]); newf = ms(fN, wN, fN2)
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(ms(fl, ms(fa, wat, fd), newf), o.inputs[0]); return m
def dot_mat(name, col, glossy=.0, tl=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); t = nt.nodes.new("ShaderNodeBsdfTranslucent"); x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = tl; o = nt.nodes.new("ShaderNodeOutputMaterial")
    for n in (d, t): n.inputs[0].default_value = (*col, 1)
    nt.links.new(d.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); e = x.outputs[0]
    if glossy: g = nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .08; f = nt.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.45; y = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(f.outputs[0], y.inputs[0]); nt.links.new(e, y.inputs[1]); nt.links.new(g.outputs[0], y.inputs[2]); e = y.outputs[0]
    nt.links.new(e, o.inputs[0]); return m
def glass_mat():
    m = bpy.data.materials.new("WH_drop"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = 1.333; g.inputs["Roughness"].default_value = 0.; g.inputs[0].default_value = (.93, .98, .985, 1); t = nt.nodes.new("ShaderNodeBsdfTransparent"); l = nt.nodes.new("ShaderNodeLightPath"); x = nt.nodes.new("ShaderNodeMixShader"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(l.outputs["Is Shadow Ray"], x.inputs[0]); nt.links.new(g.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
def mesh(name, V, Q, attrs, mat):
    me = bpy.data.meshes.new(name); n, k = len(V), len(Q); me.vertices.add(n); me.attributes["position"].data.foreach_set("vector", V.ravel()); me.loops.add(4*k); me.attributes[".corner_vert"].data.foreach_set("value", Q.ravel()) if ".corner_vert" in me.attributes else me.loops.foreach_set("vertex_index", Q.ravel()); me.polygons.add(k); me.polygons.foreach_set("loop_start", np.arange(0, 4*k, 4, dtype=np.int32))
    for a, v in attrs.items():
        q = me.attributes.new(a, "FLOAT" if v.ndim == 1 else "FLOAT_VECTOR", "POINT"); q.data.foreach_set("value" if v.ndim == 1 else "vector", v.astype(np.float32).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return me
def points(name, P, r, mat):
    pc = bpy.data.pointclouds.new(name); pc.resize(len(P))
    pc.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()) if "position" in pc.attributes else pc.points.foreach_set("co", P.astype(np.float32).ravel())
    a = pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", r.astype(np.float32)); pc.materials.append(mat); return pc
def ripple(V, Q, q0, q1, w0, ae, th, fl, sk, calm=0., slam=0.):
    """waves of 12 to 60 cm on the skin, sharp on top, long across the flow; they ride on the texture place, so they run with the water"""
    import splat; wp = splat.wp; g = globals()
    if "k_rip" not in g:
        V1 = wp.array(dtype=wp.vec3); F1 = wp.array(dtype=float)
        @wp.kernel(module="unique")
        def k_nrm(Q: wp.array(dtype=wp.vec4i), V: V1, N: V1):
            q = Q[wp.tid()]; n = wp.cross(V[q[2]]-V[q[0]], V[q[3]]-V[q[1]])
            for i in range(4): wp.atomic_add(N, q[i], n)
        @wp.func
        def cr(n: float, e: float) -> float: a = wp.sqrt(n*n*4.0+.012+e); return wp.max(0.0, 1.0-a)*wp.max(0.0, 1.0-a)
        @wp.func
        def hh(q: wp.vec3, fl: float) -> float:
            s = wp.uint32(3); s2 = wp.uint32(8); s3 = wp.uint32(21); s4 = wp.uint32(33); p = wp.vec3(q[0]*.55, q[1], q[2]); p = p+wp.vec3(wp.noise(s4, q*.9), wp.noise(s4, q*.9+wp.vec3(11.0, 0.0, 0.0)), wp.noise(s4, q*.9+wp.vec3(0.0, 17.0, 0.0)))*.55
            g = wp.clamp(.55+1.1*wp.noise(s4, q*.45+wp.vec3(5.0, 5.0, 5.0)), .15, 1.3); return g*(.075*cr(wp.noise(s, p*1.55), .035*fl)+.034*cr(wp.noise(s2, p*3.5), .035*fl)+.012*(1.0-fl)*cr(wp.noise(s3, p*7.5), 0.0)+.020*wp.noise(s2, p*1.1))
        @wp.func
        def hn(q: wp.vec3) -> float:
            """chop of the flood: rounded troughs, small pointed crests, 90 cm down to 14 cm; no long ridges"""
            s = wp.uint32(63); s2 = wp.uint32(64); s3 = wp.uint32(65); s4 = wp.uint32(66); d = wp.vec3(wp.noise(s4, q*1.1), wp.noise(s4, q*1.1+wp.vec3(11.0, 0.0, 0.0)), wp.noise(s4, q*1.1+wp.vec3(0.0, 17.0, 0.0))); p = q+d*.30
            g = wp.clamp(.55+1.2*wp.noise(s4, q*.5+wp.vec3(5.0, 5.0, 5.0)), .15, 1.3); return .055*(wp.exp(1.3*wp.noise(s, p*1.1))-1.0)+g*(.022*(wp.exp(2.0*wp.noise(s2, p*2.9))-1.0)+.0075*(wp.exp(2.4*wp.noise(s3, p*6.7))-1.0))
        @wp.func
        def puff(q: wp.vec3) -> float:
            """foam lies in small heaps: bulges of 30, 13 and 6 cm with creases between them"""
            s = wp.uint32(71); s2 = wp.uint32(72); s3 = wp.uint32(73); return .060*wp.abs(wp.noise(s, q*3.1))+.030*wp.abs(wp.noise(s2, q*7.3))+.014*wp.abs(wp.noise(s3, q*15.5))
        @wp.func
        def pat(q: wp.vec3) -> float: s = wp.uint32(91); return 1.25*wp.noise(s, q*.24+wp.vec3(0.0, 0.0, .5))+.95*wp.noise(s, q*.72+wp.vec3(0.0, 0.0, 3.5))+.60*wp.noise(s, q*2.2+wp.vec3(0.0, 0.0, 7.5))
        @wp.kernel(module="unique")
        def k_rip(V: V1, N: V1, a: V1, b: V1, ae: F1, th: F1, w0: float, k: float, fl: float, o: V1, pt: F1, sk: F1, ks: float, kn: float, kp: float):
            i = wp.tid(); h = 0.0; pt[i] = (w0*pat(a[i])+(1.0-w0)*pat(b[i]))/wp.sqrt(w0*w0+(1.0-w0)*(1.0-w0))
            if w0 > .001: h += w0*hh(a[i], fl)
            if w0 < .999: h += (1.0-w0)*hh(b[i], fl)
            h = h/wp.sqrt(w0*w0+(1.0-w0)*(1.0-w0))*k*(1.0-.55*wp.clamp(ae[i]*1.6, 0.0, 1.0))*wp.smoothstep(.04, .5, th[i])-ks*sk[i]*wp.smoothstep(.10, .60, th[i])
            if fl > .001: h = h*(1.0-fl)+fl*kn*(w0*hn(a[i])+(1.0-w0)*hn(b[i]))/wp.sqrt(w0*w0+(1.0-w0)*(1.0-w0))*wp.smoothstep(.04, .4, th[i])*(1.0-.45*wp.clamp(ae[i]*1.4, 0.0, 1.0))
            if fl > .001 and kp > 0.0: h += fl*kp*wp.smoothstep(.12, .60, ae[i])*wp.smoothstep(.04, .4, th[i])*(w0*puff(a[i])+(1.0-w0)*puff(b[i]))
            o[i] = V[i]+wp.normalize(N[i])*h
        @wp.kernel(module="unique")
        def k_sum(Q: wp.array(dtype=wp.vec4i), V: V1, S: V1, c: F1):
            q = Q[wp.tid()]
            for i in range(4): wp.atomic_add(S, q[i], V[q[(i+1) % 4]]+V[q[(i+3) % 4]]); wp.atomic_add(c, q[i], 2.0)
        @wp.kernel(module="unique")
        def k_calm(V: V1, S: V1, c: F1, w: F1):
            i = wp.tid()
            if c[i] > 0.0: V[i] = V[i]+(S[i]/c[i]-V[i])*w[i]
        M3 = wp.array(dtype=wp.mat33)
        @wp.kernel(module="unique")
        def k_def(Q: wp.array(dtype=wp.vec4i), V: V1, R: V1, M: M3, K: M3, c: F1):
            """how the texture place changes along the skin (sums over the edges)"""
            q = Q[wp.tid()]; a = wp.mat33(); b = wp.mat33()
            for i in range(4): j = (i+1) % 4; d = V[q[j]]-V[q[i]]; e = R[q[j]]-R[q[i]]; a += wp.outer(e, d); b += wp.outer(d, d)
            for i in range(4): wp.atomic_add(M, q[i], a); wp.atomic_add(K, q[i], b); wp.atomic_add(c, q[i], 1.0)
        @wp.kernel(module="unique")
        def k_spread(Q: wp.array(dtype=wp.vec4i), a: M3, c: F1, b: M3):
            q = Q[wp.tid()]; m = (a[q[0]]+a[q[1]]+a[q[2]]+a[q[3]])*.25
            for i in range(4): wp.atomic_add(b, q[i], m/wp.max(c[q[i]], 1.0))
        @wp.kernel(module="unique")
        def k_keep(M: M3, K: M3, e0: float, e1: float, o: F1):
            """1 = the pattern may be seen, 0 = it is drawn out too far"""
            i = wp.tid(); k = K[i]; t = wp.trace(k); J = M[i]*wp.inverse(k+wp.identity(n=3, dtype=float)*(t*.004+1.0e-9)); S = wp.transpose(J)*J; a = wp.trace(S); b = .5*(a*a-wp.trace(S*S)); u = wp.sqrt(wp.max(a*a-4.0*b, 0.0)); l1 = (a+u)*.5; l2 = wp.max((a-u)*.5, 1.0e-4); o[i] = 1.0-wp.smoothstep(e0, e1, wp.max(wp.sqrt(l1/l2), 1.0/wp.sqrt(l2)))      # the third direction (through the skin) is nearly 0, so the first two follow from trace and sum of minors
        g["k_nrm"], g["k_rip"], g["k_def"], g["k_spread"], g["k_keep"], g["k_sum"], g["k_calm"] = k_nrm, k_rip, k_def, k_spread, k_keep, k_sum, k_calm
    v = lambda a: wp.array(np.ascontiguousarray(a, np.float32), dtype=wp.vec3); f = lambda a: wp.array(np.ascontiguousarray(a, np.float32), dtype=float); V_ = v(V); N = wp.zeros(len(V), dtype=wp.vec3)
    if fl > .5 and A["horn"] > 0 and not calm:      # foam lies in soft heaps: no white horns and hooks
        u = np.clip((ae-.30)/.35, 0, 1); w = f(A["horn"]*u*u*(3-2*u)); Q1 = wp.array(Q, dtype=wp.vec4i); S_ = wp.zeros(len(V), dtype=wp.vec3); c_ = wp.zeros(len(V), dtype=float)
        for _ in range(int(A["hit"])): S_.zero_(); c_.zero_(); wp.launch(g["k_sum"], len(Q), [Q1, V_, S_, c_]); wp.launch(g["k_calm"], len(V), [V_, S_, c_, w])
        del Q1, S_, c_
    if slam > 0 and A["brk2"] > 0:      # the white rims of the sheets are torn into pieces, no drawn lines
        def nz_(q): x, y, z = q.T; S = np.sin; return (S(5.1*x+2.1*S(3.7*y+1.6*z))+S(6.3*y+1.9*S(4.9*z+3.1*x))+.9*S(11.3*x+7.1*y+2.4*S(9.1*y-6.7*z)))/2.9
        n_ = nz_(np.asarray(V, np.float32)); u_ = np.clip((n_+.25)/.55, 0, 1); ae[:] = ae*(1-slam*A["brk2"]*(1-u_*u_*(3-2*u_)))
    if slam > 0 and A["sren"] > 0:
        w = f(np.full(len(V), .6*slam)); Q1 = wp.array(Q, dtype=wp.vec4i); S_ = wp.zeros(len(V), dtype=wp.vec3); c_ = wp.zeros(len(V), dtype=float); a3 = v(np.stack([ae]*3, 1))
        for X_ in (V_, a3):
            for _ in range(int(A["sren"])): S_.zero_(); c_.zero_(); wp.launch(g["k_sum"], len(Q), [Q1, X_, S_, c_]); wp.launch(g["k_calm"], len(V), [X_, S_, c_, w])
        ae[:] = a3.numpy()[:, 0]; del Q1, S_, c_, a3
    o = wp.zeros(len(V), dtype=wp.vec3); pt = wp.zeros(len(V), dtype=float); wp.launch(g["k_nrm"], len(Q), [wp.array(Q, dtype=wp.vec4i), V_, N]); wp.launch(g["k_rip"], len(V), [V_, N, v(q0), v(q1), f(ae), f(th), float(w0), float(A["ch"]*fl+A["ch0"]*(1-fl)), float(fl), o, pt, f(sk), float(A["sink"]), float(A["nch"]), float(A["puff"] if calm > .02 else 0.)]); KP = []; Q_ = wp.array(Q, dtype=wp.vec4i); nv = len(V)
    for a in (q0, q1):
        if fl < .02: KP.append(np.ones(nv, np.float32)); continue
        M, K, M2, K2 = [wp.zeros(nv, dtype=wp.mat33) for _ in range(4)]; c = wp.zeros(nv, dtype=float); wp.launch(g["k_def"], len(Q), [Q_, V_, v(a), M, K, c]); k = wp.zeros(nv, dtype=float)
        for _ in range(int(A["kit"])): M2.zero_(); K2.zero_(); wp.launch(g["k_spread"], len(Q), [Q_, M, c, M2]); wp.launch(g["k_spread"], len(Q), [Q_, K, c, K2]); M, M2, K, K2 = M2, M, K2, K
        wp.launch(g["k_keep"], nv, [M, K, float(A["e0"]), float(A["e1"]), k]); KP.append(1-fl*(1-k.numpy())); del M, K, M2, K2
    print("FOAM pattern kept: %.2f %.2f of the skin" % (KP[0].mean(), KP[1].mean()), flush=True); return o.numpy(), pt.numpy(), KP[0], KP[1]
ST = dict(f=None, n=0); TB = np.clip(np.random.default_rng(11).normal(0, 1, (4096, 110, 3)), -2.2, 2.2).astype(np.float32); sc_f = float
def swap(o, d):
    old = o.data; o.data = d
    if old and old.users == 0: (bpy.data.meshes if isinstance(old, bpy.types.Mesh) else bpy.data.pointclouds).remove(old)
def foam_fill(V, ae, W, a, M, r0=None, r1=None):
    """skin that lies inside dense white water is white itself and steps back a little: no holes and no bare plates in the foam at the foot of the wave"""
    h = .16; lo = W.min(0)-1; n = np.ceil((W.max(0)+1-lo)/h).astype(int)+1; g = ((W-lo)/h).astype(np.int32); d = np.bincount((g[:, 0]*n[1]+g[:, 1])*n[2]+g[:, 2], weights=np.clip((a-.10)/.40, 0, 1), minlength=int(n.prod())).reshape(n).astype(np.float32)/(h**3*8/M["dx"]**3*M.get("wshare", 1.))
    for _ in range(3):
        for ax in range(3): d = .25*np.roll(d, 1, ax)+.5*d+.25*np.roll(d, -1, ax)
    def at(P):
        g = (P-lo)/h-.5; i = np.clip(np.floor(g).astype(np.int32), 0, n-2); t = np.clip(g-i, 0, 1); i = (i[:, 0]*n[1]+i[:, 1])*n[2]+i[:, 2]; f = d.ravel(); a, b, c = t.T; k1, k2 = n[1]*n[2], n[2]
        return ((f[i]*(1-c)+f[i+1]*c)*(1-b)+(f[i+k2]*(1-c)+f[i+k2+1]*c)*b)*(1-a)+((f[i+k1]*(1-c)+f[i+k1+1]*c)*(1-b)+(f[i+k1+k2]*(1-c)+f[i+k1+k2+1]*c)*b)*a
    e = at(V); u = np.clip((e-A["ff0"])/A["ff1"], 0, 1); kx = smo(23, 28, M["f"])*(1-smo(36, 39, M["f"]))*A["frag"] if M["f"] < 100 and r0 is not None else 0.
    if kx > 0:      # the tongue on the floor: its white ends in fingers and lace, not in a cut edge
        def nz(q): x, y, z = q.T; S = np.sin; return (S(6.1*x+1.9*S(4.7*y+2.1*z))+S(7.3*y+1.7*S(5.1*z+3.9*x))+.8*S(14.3*x+9.1*y+2.2*S(11.*y-7.7*z))+.6*S(27.*y-19.*x+2.*S(23.*x+17.*z)))/2.6
        w = float(M.get("w0", 1.)); m = (nz(r0)*w+nz(r1)*(1-w))/max(.4, (w*w+(1-w)**2)**.5); e0_ = e
        for _ in range(9):      # a wider, soft edge of the white water: here the lace runs out
            for ax in range(3): d = .25*np.roll(d, 1, ax)+.5*d+.25*np.roll(d, -1, ax)
        v_ = np.clip((np.log(at(V)+1e-5)-np.log(.006)+1.25*m)/(np.log(.075)-np.log(.006)), 0, 1); v_ = np.maximum(v_, np.clip((e0_-.030)/.030, 0, 1)); u = u*(1-kx)+v_*kx      # full white where the skin is cut away (sk > lump, e = .067)
    z = np.clip((8.-V[:, 2])/3., 0, 1); s = np.clip((e-A["ff0"]*2)/(A["ff1"]*1.6), 0, 1); return np.maximum(ae, .92*u*u*(3-2*u)*z).astype(np.float32), (s*s*(3-2*s)*z).astype(np.float32)
def rest_foam(ae, r0, r1, M):
    """right after the slam the whole pool is still white and churned; it opens into patches and is gone at t = 2.45. Bound to the water, not to the film time"""
    R = A["rest"]*(1-(1-A["rkeep"])*smo(1.60, A["rend"], M["t"])) if M["f"] < 1000 else A["rkeep"]*min(1., M.get("calm", 0.)/.2)
    if R < .01: return ae
    def n(q): x, y, z = q.T; S = np.sin; return (S(2.3*x+1.9*S(1.7*y+.6*z))+S(2.9*y+1.7*S(2.1*z+1.3*x))+.8*S(5.3*x+3.1*y+2.2*S(4.1*y-2.7*z)))/2.8
    w = float(M.get("w0", 1.)); m = n(r0)*w+n(r1)*(1-w); m = m/max(.4, (w*w+(1-w)**2)**.5); return np.maximum(ae, R*np.clip(.58+.62*m, 0, A["rcap"])).astype(np.float32)
def smo(a, b, x): u = min(1., max(0., (x-a)/(b-a))); return u*u*(3-2*u)
def bring(OB, cam, path, xf=1., fo=1.):
    """one moment of the water into the scene"""
    t = time.time(); D, M = out.unpack(path)
    if M.get("ver", 0) < 3: print("ERROR OLD WATER FILE", path, flush=True); os._exit(3)
    if len(D["Q"]) < 100:      # no water in the picture (the dive into the next painting)
        for k in ("skin", "cut"): swap(OB[k], bpy.data.meshes.new("WH_none"))
        for k in ("near", "lone", "fluff"): swap(OB[k], bpy.data.pointclouds.new("WH_none"))
        OB["mist"].hide_render = True; print("NO WATER IN THE PICTURE", path, flush=True); return
    if not bool(M.get("sea")): OB["mist"].hide_render = False
    lo, hi = np.array(M["lo"], np.float32), np.array(M["hi"], np.float32); un = lambda q: q.astype(np.float32)*((hi-lo)/65535)+lo; V = un(D["V"]); Q = D["Q"].copy(); Q[:, 0] = np.cumsum(Q[:, 0]); Q = np.ascontiguousarray(np.cumsum(Q, axis=1)[:, ::-1]).astype(np.int32); th = (D["th"].astype(np.float32)/255)**2*6; cam = np.asarray(cam, np.float32)/xf; fl = float(M.get("fl", sc_f(M["f"]) > 45)); dz_ = np.array([0, 0, M.get("dz", 0.)], np.float32); r0 = V-dz_-D["r0"].astype(np.float32)/512; r1 = V-dz_-D["r1"].astype(np.float32)/512; ae = D["ae"].astype(np.float32)/255; sea = bool(M.get("sea")); ae, sk = foam_fill(V, ae, un(D["W"]), D["Wa"].astype(np.float32)/255, M, r0, r1) if len(D["W"]) and fl < .5 else (ae, np.zeros(len(V), np.float32)); V0 = V; V, pt, k0, k1 = (V, np.zeros(len(V), np.float32), np.ones(len(V), np.float32), np.ones(len(V), np.float32)) if sea else ripple(V, Q, r0, r1, M.get("w0", 1.), ae, th, fl, sk, M.get("calm", 0.), smo(34, 38, M["f"]) if M["f"] <= 45 and M["f"] > 34 else 0.); ae = rest_foam(ae, r0, r1, M) if fl > .5 and not sea and M['f'] >= 46 else ae; mt = OB["sea"] if sea else OB["mat"]; print("RIPPLE rms %.3f max %.3f m" % (float(((V-V0)**2).sum(1).mean()**.5), float(((V-V0)**2).sum(1).max()**.5)), flush=True)
    CF = None
    if not sea and M.get("calm", 0.) > .02 and A["crest"] > 0:      # the smoothed skin gets pointed, leaning, thin wave tops
        import crest; t_ = time.time(); CF = crest.field(V0, D["vel"].astype(np.float32)/4, A["crest"]*min(1., M["calm"]/.2)); V, cv = crest.move(V, CF, r0, r1, M.get("w0", 1.)); th = th*(1-A["cthin"]*cv); ae = np.clip(ae+A["cae"]*cv*cv+A["cro"]*crest.trough(V0, CF), 0, 1); print("CREST %.3f of the hall, most %.2f m, %.1fs" % (CF["share"], CF["most"], time.time()-t_), flush=True)
    if fl < .5 and not sea and sk.max() > .5: k = sk[Q].mean(1) < A["lump"]; print("LUMPS in the spray dropped: %.4f of the skin" % (1-k.mean()), flush=True); Q = Q[k]
    CUT = Q[:0]
    if 36 <= M["f"] <= 45 and not sea: rs = 2.2+A["slam"]*smo(35, 40, M["f"]); k = np.linalg.norm(V[Q[:, 0]]-cam, axis=1) > rs; CUT = Q[~k]; Q = Q[k]; print("SLAM no skin inside %.1f m, %.2f of it left" % (rs, k.mean()), flush=True)      # round the camera there is only white water (splat k_slam)
    swap(OB["cut"], mesh("WH_cut", V, CUT, dict(ae=ae, th=th), mt) if len(CUT) else bpy.data.meshes.new("WH_cut"))
    swap(OB["skin"], mesh("WH_skin", V, Q, dict(ae=ae, th=th, r0=r0, r1=r1, pat=pt, k0=k0, k1=k1), mt)); nd_ = mt.node_tree.nodes; nd_["w0"].outputs[0].default_value = M.get("w0", 1.); ("late" in nd_ and [setattr(nd_[n_].outputs[0], "default_value", float(np.interp(M["f"], *q_))) for n_, q_ in (("late", LATE), ("fall", FALL), ("glass", GLASS), ("above", ABOVE), ("abl", ABL), ("abm", ABM))]); (setattr(nd_["deep"].outputs[0], "default_value", float(np.interp(M["f"], *(DEEP if M["f"] < 1000 else DEEP2)))) if "deep" in nd_ else None); nd_["flood"].outputs[0].default_value = fl; (setattr(nd_["floor"].outputs[0], "default_value", 0. if fl > .98 else float(np.clip((M["t"]-.35)/.35, 0, 1))*(1-fl)) if "floor" in nd_ else None); nd_["churn"].outputs[0].default_value = float(np.clip((M["f"]-34)/4., 0, 1)) if M["f"] <= 45 else 0.; nd_["foamy"].outputs[0].default_value = 1. if sea else fo; nd_["shine"].outputs[0].default_value = 1. if fo == 1. else A["shine"]
    mv = lambda q: crest.move(q, CF)[0] if CF is not None else q
    P = mv(un(D["P"])); kd = D["kind"]/200.; u = D["num"].astype(np.float32)/255; d = np.linalg.norm(P-cam, axis=1); k = (kd < .3) & (d < 2.6*(.6+u)) & (d > .35) & (u > .55) & (not 36 <= M['f'] <= 45); swap(OB["near"], points("WH_near", P[k], np.minimum(.0008+.0050*u[k]**5, .0022*d[k])*np.clip(D["life"][k]/51.*4, .25, 1), MT["glass"]))      # in front of the lens: real glass drops
    L = mv(un(D["L"])); d = np.linalg.norm(L-cam, axis=1); h = (D["Ln"].astype(np.float32)/65535 if "Ln" in D else np.modf(np.abs(np.sin((D["Lv"].astype(np.float32)@np.array([1.3, 2.1, 3.7], np.float32))*9.7))*43.7)[0]); k = (h > .985) & (d > 1.) if fl < .5 else (h > .975) & (d > 1.); k = k & (not 36 <= M['f'] <= 45); swap(OB["lone"], points("WH_lone", L[k], M["dx"]*(.10+.30*((h[k]*991.) % 1.)**2), MT["lone"]))      # a few big blobs
    n_w = 0
    if len(D["W"]):      # white water: every aerated particle becomes a small cloud of drops that flies with it
        W = mv(un(D["W"])); a = D["Wa"].astype(np.float32)/255; d = np.maximum(np.linalg.norm(W-cam, axis=1), .3); a = np.clip((a-.10)/.40, 0, 1); a = a*a*(3-2*a); want = np.clip(A['fk']*(16./d)**A['fe'], 4., 110.)*a; want *= min(1., A["fbud"]*1e6/max(1., want.sum())); sd = D["Wn"].astype(np.int32); want = np.clip(want*0+A['rfk'], 0, 8)*np.sqrt(a); K = np.minimum((want+((sd*40503) % 65536)/65536.).astype(np.int32), 110); ix = np.repeat(np.arange(len(W)), K); st = np.repeat(np.cumsum(K)-K, K); j = np.arange(len(ix))-st; u = sd[ix] % 4096
        o = TB[u, j]*(A["fspr"]*M["dx"]); q = W[ix]+o+(D["Wv"].astype(np.float32)[ix]/4)*(TB[(u+977) % 4096, j, 0]*.0045)[:, None]; r = np.sqrt(A["fcov"]*(M["dx"]*.5)**2*a[ix]/(np.maximum(want[ix], 1.)*np.pi*M.get("wshare", 1.)))*np.exp(A['fsz']*TB[(u+1931) % 4096, j, 1]); r = np.clip(r, .00036*d[ix], .5*M["dx"]); k = (q[:, 2] > .004) & (np.linalg.norm(q-cam, axis=1) > .6); n_w = int(k.sum()); swap(OB["fluff"], points("WH_fluff", q[k], r[k], MT["fluff"]))
    else: swap(OB["fluff"], bpy.data.pointclouds.new("WH_fluff"))
    if sea: OB["mist"].hide_render = True
    if A["mist"] > 0 and not sea:
        import openvdb as vdb
        m = D["mist"].reshape(M["mdim"]).astype(np.float32); mh = M["mh"]; mlo = np.array(M["mlo"], np.float32); m = np.pad(m, 3); mlo = mlo-3*mh
        if n_w: g = ((W-mlo)/mh).astype(np.int32); ok = ((g >= 0) & (g < np.array(m.shape))).all(1); g = g[ok]; m += A["mw"]*np.bincount((g[:, 0]*m.shape[1]+g[:, 1])*m.shape[2]+g[:, 2], weights=a[ok], minlength=m.size).reshape(m.shape).astype(np.float32)*(M["dx"]/.08)**3
        for _ in range(2):
            for ax in range(3): m = .25*np.roll(m, 1, ax)+.5*m+.25*np.roll(m, -1, ax)
        m = np.minimum(m*.0048*A["mist"]*A["rmist"], 3.5); m[m < .012] = 0; g = vdb.FloatGrid(); g.name = "density"; g.copyFromArray(m.astype(np.float64), tolerance=1e-6); g.transform = vdb.createLinearTransform([[mh, 0, 0, 0], [0, mh, 0, 0], [0, 0, mh, 0], [*(mlo+mh*.5).astype(float), 1]]); fn = "%s/tmp_mist_%d_%d.vdb" % (CACHE, os.getpid(), ST["n"] % 4); ST["n"] += 1; vdb.write(fn, grids=[g]); v = bpy.data.volumes.new("WH_mist"); v.filepath = fn; v.materials.append(MT["mist"]); old = OB["mist"].data; OB["mist"].data = v; bpy.data.volumes.remove(old); print("MIST max %.2f per m, %d cells" % (m.max(), (m > 0).sum()), flush=True)
    print("FLUFF %.2fM" % (n_w/1e6)); print("WATER %s: %.2fM verts, %.2fM dots, %.2fM drops, %.1fs" % (os.path.basename(path), len(V)/1e6, len(P)/1e6, len(L)/1e6, time.time()-t), flush=True)
SETS, MT, NOW = {}, {}, dict(waters=[]); STAG = os.environ.get("STAG", "b14"); HTAG = os.environ.get("HTAG", "g1"); BTAG = os.environ.get("BTAG", "r1")
def files(world, f):
    """which water files belong to a frame: [(set, file, size)]"""
    if world == "hall": return [("a", "%s/%s/h_%04d.w" % (CACHE, FTAG if f > 45 else TAG, f+100), 1.)]
    r = []
    if f <= 1617 or 1677 <= f <= 1711: r.append(("a", "%s/%s/s_%04d.w" % (CACHE, STAG, f), 1.))
    if f <= 1543: r.append(("b", "%s/%s/s_%04d.w" % (CACHE, HTAG, f), 1.25))
    if 1684 <= f <= 1733: r.append(("b", "%s/%s/s_%04d.w" % (CACHE, BTAG, f), 1.))
    return r
DEEP, DEEP2 = ((80, 97, 110, 120), (0., 1., 1., .75)), ((1684, 1733), (1., 1.))      # flood: from here the body of the water is lit from inside, no black water
FALL = ((1574, 1592, 1617), (0., 1., 1.))      # and from here on it comes down
LATE = ((1503, 1517, 1543, 1544, 1575, 1592, 1617), (1.05, .32, .32, .45, .60, 1., 1.))      # storm: seen from the side and once the light is back the body of the water must be green, not tar or rock (the step sits behind the white film)
ABOVE = ((1505, 1519), (1., 0.))
ABM = ((1502, 1504, 1506, 1508, 1510, 1513, 1517, 1520, 1524), (1., 1.5, 2.6, 3.2, 3.6, 3.4, 2.7, 1.8, 1.))      # the turn from above to the side: as bright as version 1
ABL = ((1477, 1484, 1494, 1500, 1503), (.82, 1.12, 1.95, 2.1, 2.7))      # the light in the body rises towards 1494 as in version 1 (53 -> 66)
GLASS = ((1503, 1517, 1617), (.80, 1., 1.))      # the sea walls beside the camera are smooth green glass as in the approved 1531; the sea seen from above (..1509) keeps its small steep waves
FILM = dict(edge=((44, 45, 46, 47, 48, 49), (3., 2.9, 2.0, .50, -.75, -3.2)), bend=((44, 45, 46, 47, 48), (1., .85, .60, .42, .30)), foam=((44, 45, 46, 47, 48), (.95, .80, .34, .08, 0.)), low=((44, 45, 46, 47), (-2.2, -2.0, -1.2, 0.)), glow=((44, 45, 46, 47, 48), (2., 1.7, .60, .12, 0.)), fr=((40, 50), (-3., 7.)))      # 44 is all white: the white opens, no dark picture in between
FILM2 = dict(edge=((1542, 1543, 1544, 1545, 1546, 1547), (3., 3., 2.7, 1.0, -.25, -3.)), bend=((1543, 1544, 1545, 1546), (1., .85, .50, .32)), foam=((1543, 1544, 1545, 1546), (.90, .72, .27, .05)), low=((1543, 1544, 1545, 1546), (-1.5, -1.3, -.6, 0.)), glow=((1543, 1544, 1545, 1546), (1.6, .9, .25, 0.)), fr=((1538, 1548), (-3., 8.)))      # storm: the wave breaks over the lens at 1543 and is gone behind the white film from 1544 on (hidden cut), 1545/1546 run off
def film_mat():
    """water that runs off the lens (45..48): a thin film, thinner and thinner towards its upper end, with a few running streaks; nothing is cut out"""
    from gate import E, node, out as O, put, vm, vec, xyz
    m = bpy.data.materials.new("WH_film"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); val = lambda n: (lambda q: (setattr(q, "name", n), E(nt, q.outputs[0]))[1])(nt.nodes.new("ShaderNodeValue")); e, bd, fo, lo, gw, fr = [val(n) for n in ("edge", "bend", "foam", "low", "glow", "fr")]
    noise = lambda v, sc_, d=2., r=.5: O(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": sc_, "Detail": d, "Roughness": r}), 0); x, y, _ = xyz(nt, O(node(nt, "ShaderNodeTexCoord"), 3)); X, Y = x*(1/.18), y*(1/.225)
    wx = X+(noise(vec(nt, X*.6, Y*.9+fr*.12, 2.), 1.4, 1.)-.5)*.22; st = noise(vec(nt, wx*2.3, 7.3, fr*.03), 1., 1., .4).step(.60, .73); d = e+(noise(vec(nt, X*.7, fr*.12, 0.), 1., 1.)-.5)*.7+st*.62-Y; on = d.step(0., .45); tk = d.step(0., 1.1)
    hh = (noise(vec(nt, X*1.05, Y*.75+fr*.30, fr*.08), 1.5, 2., .45)+noise(vec(nt, X*2.6, Y*1.5+fr*.55, 3.), 1.2, 2., .5)*.22)*tk+st*(noise(vec(nt, X*2., Y*2.6+fr*1.3, 5.), 1.4, 2.)*.7+.3)*.16*on; nm = node(nt, "ShaderNodeBump", {"Height": hh*bd, "Strength": 1., "Distance": .010}).outputs[0]
    t = node(nt, "ShaderNodeTexImage", {0: vec(nt, X*.30, Y*.26+fr*.09, 0.)}); t.image = bpy.data.images.load(HERE+"/tex/cells.png", check_existing=True); t.image.colorspace_settings.name = "Non-Color"; c = O(node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}), 0); f = ((c-(1-fo*tk*(1.15-Y*.15)))*6.+.5).clamp()*(fo.step(.01, .10)); top = (Y-lo).step(-1.1, 1.05)
    def mix(k, a, b): n = node(nt, "ShaderNodeMix", {0: k}, data_type="RGBA"); put(nt, (*a, 1), n.inputs[6]); put(nt, (*b, 1), n.inputs[7]); return O(n, 2)
    fm = node(nt, "ShaderNodeEmission", {0: vm(nt, "SCALE", mix(top, (.03, .12, .16), (.95, 1.2, 1.35)), c*.75+.35), 1: 1.}); rf = node(nt, "ShaderNodeBsdfRefraction", {0: mix(((Y.step(-1.1, .2)*-1+1)*tk*bd).clamp(), (.93, .985, 1.), (.22, .48, .54)), 1: 0., 2: 1.333, "Normal": nm}); gl = node(nt, "ShaderNodeEmission", {0: (.60, .86, 1., 1), 1: top*top*top*gw*(noise(vec(nt, X*2.4+Y*.5, fr*.2, 1.), 1., 3.).step(.25, .75)*.8+.2)}); ad = node(nt, "ShaderNodeAddShader", {0: rf.outputs[0], 1: gl.outputs[0]})
    m1 = node(nt, "ShaderNodeMixShader", {0: f*.80, 1: ad.outputs[0], 2: fm.outputs[0]}); m2 = node(nt, "ShaderNodeMixShader", {0: on, 1: node(nt, "ShaderNodeBsdfTransparent").outputs[0], 2: m1.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: m2.outputs[0]}); return m
@persistent
def load(sc, *_):
    f = sc.frame_current; w = sc.get("wh_world", "hall")
    if ST["f"] == f or not SETS: return
    ST["f"] = f; L = files(w, f); q = bpy.data.lights.get("WH_side")
    if q and w == "hall" and 1 <= f <= 45: u = min(1., max(0., (f-7)/14.)); u = u*u*(3-2*u); q.size = 2.2+4.6*u; q.energy = A["side"]*(1-.30*u)      # the lip comes near this lamp: soft shadow edges in the green water
    elif q: q.size = 2.2; q.energy = A["side"]
    for q in (bpy.data.objects.get("WH_sky"), bpy.data.objects.get("WH_side")):
        if q: q.visible_glossy = not (w == "hall" and f > 45 and A["skyg"] < .5)      # in the flood one sees the real roof and the gold frames in the water, not my lamp
    for nm, dim, wide in (("HL_rim", 1., 1.5), ("HL_through", .65, 2.5)):      # in the slam they shine through the picture opening and drew a pale square on the water
        q = bpy.data.objects.get(nm)
        if not q or w != "hall": continue
        l = q.data; an = bool(l.animation_data and l.animation_data.action); at_ = "size" if l.type == "AREA" else "shadow_soft_size"
        if nm not in ST: ST[nm] = (l.energy, getattr(l, at_)); print("SLAM LAMP", nm, l.type, "animated" if an else "still", ST[nm], flush=True)
        k = smo(32, 36, f)*(1-smo(45, 48, f)); l.energy = (l.energy if an else ST[nm][0])*(1-dim*k); setattr(l, at_, ST[nm][1]*(1+wide*k)+(0. if l.type == "AREA" else .6*k))
    if (w == "hall" and 44 <= f <= 49 or 1541 <= f <= 1547) and "WH_film" in bpy.data.materials:
        for k_, (F_, V_) in (FILM if w == "hall" else FILM2).items(): bpy.data.materials["WH_film"].node_tree.nodes[k_].outputs[0].default_value = float(np.interp(f, F_, V_))
    NOW["waters"] = [(p, x) for _, p, x in L]; used = {k for k, _, _ in L}
    for k, O_ in SETS.items():
        for n, o in O_.items():
            if n not in ("mat", "sea"): o.hide_render = k not in used
    for k, p, x in L:
        if not os.path.exists(p): print("ERROR NO WATER FILE", p, flush=True); os._exit(3)      # never render old water under a new number
        for n, o in SETS[k].items():
            if n not in ("mat", "sea"): o.scale = (x, x, x)
        bring(SETS[k], np.array(sc.camera.matrix_world.translation, np.float32), p, x, A["sfoam"] if w == "storm" and k == "a" and f < 1677 else 1.)
def hide(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if not o: print("NOT THERE", n, flush=True); continue
        if o.animation_data:
            for fc in list(o.animation_data.drivers): o.animation_data.drivers.remove(fc)
            o.animation_data_clear()
        o.hide_render = o.hide_viewport = True
        for q in o.modifiers: q.show_render = q.show_viewport = False
SOLD = ["ST_water", "ST_drops", "ST_flood", "ST_flooddrops", "HL_wave", "HL_claws", "HL_wavefoam", "ST_rise", "HL_wave.001", "HL_claws.001", "HL_wavefoam.001"]
def objects(key, cw, cb):
    MT["water_"+key] = mw = water_mat(); O_ = SETS[key] = dict(mat=mw, sea=water_mat(True) if key == "a" and "ST_wsurf" in bpy.data.collections else None)
    for k, d in (("skin", bpy.data.meshes.new("WH_skin")), ("cut", bpy.data.meshes.new("WH_cut")), ("near", bpy.data.pointclouds.new("WH_near")), ("lone", bpy.data.pointclouds.new("WH_lone")), ("fluff", bpy.data.pointclouds.new("WH_fluff")), ("mist", bpy.data.volumes.new("WH_mist"))):
        o = O_[k] = bpy.data.objects.new("WH_%s_%s" % (key, k), d); coll(cb if k in ("skin", "cut") else cw, o)
        if k == "cut": o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False      # the skin that is taken away round the lens still keeps the lamps off the wave behind it
        if k in ("fluff", "mist"): o.visible_camera = o.visible_shadow = o.visible_diffuse = False; o.visible_transmission = k != "fluff"; o.visible_volume_scatter = False      # the splatter paints the spray; this one is only there for mirrors and glass
def canvas_light():
    """the paper sky keeps the light of version 1: no shadow of the new spray and water on it"""
    cv = bpy.data.objects.get("HL_wave_canvas")
    if not cv: return
    only = bpy.data.collections.new("WH_canvas_only"); only.objects.link(cv); rest = bpy.data.collections.new("WH_not_canvas"); rest.objects.link(cv)
    for q in rest.collection_objects: q.light_linking.link_state = "EXCLUDE"
    for n in ("HL_key", "HL_moon", "HL_skylight", "HL_pl_0", "HL_pl_1"):
        o = bpy.data.objects.get(n)
        if not o or o.light_linking.receiver_collection: continue
        c = o.copy(); c.name = "WH_cv_"+n
        for q in o.users_collection: q.objects.link(c)
        o.light_linking.receiver_collection = rest; c.light_linking.receiver_collection = only; c.light_linking.blocker_collection = only
        if A["canvas"] != 1.: c.data = o.data.copy(); c.data.energy *= A["canvas"]
@persistent
def fix(*_):
    if SETS: return
    sc = bpy.context.scene; storm = "ST_water" in bpy.data.objects or "ST_wsurf" in bpy.data.collections; sc["wh_world"] = "storm" if storm else "hall"
    if not storm and "HL_wave" not in bpy.data.objects: return
    hide(SOLD if storm else OLD)
    MT["lone"] = MT["glass"] = glass_mat(); MT["fluff"] = dot_mat("WH_fluff", tuple(q*A["mirr"] for q in (.93, .95, .955)), tl=.5)
    m = MT["mist"] = bpy.data.materials.new("WH_mist"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "density"; v = nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Color"].default_value = (.96, .975, .98, 1); v.inputs["Anisotropy"].default_value = A["mg"]; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(a.outputs["Fac"], v.inputs["Density"]); nt.links.new(v.outputs[0], o.inputs["Volume"])
    if storm: objects("a", "ST_wet", "ST_wsurf"); objects("b", "ST_wet", "ST_wsurf")
    if storm:      # the little lamps over the pictures stand inside the water of the walls: they made hard bright strips on its skin
        nw = bpy.data.collections.new("WH_not_wet"); nw.objects.link(SETS["a"]["skin"]); nw.collection_objects[0].light_linking.link_state = "EXCLUDE"; n_ = 0
        for o in sc.objects:
            if o.type == "LIGHT" and o.name.startswith("HL_pl_"):
                if o.light_linking.receiver_collection: print("LAMP has its own list", o.name, o.light_linking.receiver_collection.name, flush=True)
                else: o.light_linking.receiver_collection = nw; n_ += 1
        print("LAMPS off the sea:", n_, flush=True)
        L_ = [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("film") and o.name != "WH_film"]; print("LENS FILM", [o.name for o in L_], flush=True)
        if L_: q_ = film_mat(); [(o.data.materials.clear(), o.data.materials.append(q_)) for o in L_]
        for o in L_:
            for f_, h_ in ((1542, True), (1543, False), (1546, False), (1547, True)): o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
    else:
        o = bpy.data.objects.get("HL_film"); (o.data.materials.clear(), o.data.materials.append(film_mat())) if o else print("NOT THERE HL_film", flush=True)
        objects("a", "HL_water", "HL_water"); coll("HL_body", SETS["a"]["skin"]); canvas_light()
        for n, k in (("HL_key", "key"), ("HL_fill", "fill"), ("HL_rim", "rim"), ("HL_glow", "glow"), ("HL_low", "low"), ("HL_through", "thru")):
            l = bpy.data.lights.get(n) or bpy.data.objects[n].data
            if A[k] != 1.:
                if l.animation_data and l.animation_data.action:
                    from gate import fcurves
                    for fc in fcurves(l):
                        if fc.data_path == "energy":
                            for kp in fc.keyframe_points: kp.co[1] *= A[k]; kp.handle_left[1] *= A[k]; kp.handle_right[1] *= A[k]
                l.energy *= A[k]
        l = bpy.data.lights.new("WH_sky", "AREA"); l.shape = "RECTANGLE"; l.size = 16.; l.size_y = 34.; l.color = (.70, .86, 1.); l.energy = A["sky"]; q = bpy.data.objects.new("WH_sky", l); sc.collection.objects.link(q); q.location = (0, -20, 17.5); q.light_linking.receiver_collection = bpy.data.collections["HL_water"]; q.visible_camera = False
        from mathutils import Vector
        l = bpy.data.lights.new("WH_side", "AREA"); l.shape = "DISK"; l.size = 2.2; l.color = (.95, .97, 1.); l.energy = A["side"]; q = bpy.data.objects.new("WH_side", l); sc.collection.objects.link(q); q.location = (8.6, -15., 15.5); q.rotation_euler = (Vector((-2.5, -8., 5.))-q.location).to_track_quat("-Z", "Y").to_euler(); q.light_linking.receiver_collection = bpy.data.collections["HL_water"]; q.visible_camera = False
    for q in os.environ.get("LOFF", "").split(","):      # tests: lamps off
        if q and q in bpy.data.objects: bpy.data.objects[q].hide_render = True; print("OFF", q, flush=True)
    bpy.app.handlers.frame_change_post.append(load); print("NEW WATER in place", sc["wh_world"], TAG, A, flush=True)
def lamp_list(sc):
    """lights that reach the spray, as they are in this frame"""
    wet = {"hall": {"HL_water"}, "storm": {"ST_wet"}}[sc["wh_world"]]; R = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in sc.objects:
        if o.type != "LIGHT" or o.hide_render or o.name.startswith("WH_cv_"): continue
        rc = o.light_linking.receiver_collection; e = o.evaluated_get(dg); l = e.data
        if (rc and rc.name not in wet and rc.name not in ("WH_not_canvas", "WH_not_wet")) or l.energy <= 0: continue
        w = l.size if l.type == "AREA" else 0; h = (l.size_y if l.shape in ("RECTANGLE", "ELLIPSE") else l.size) if l.type == "AREA" else 0; sx = o.matrix_world.to_scale(); R.append(dict(name=o.name, type=l.type, energy=l.energy, color=list(l.color), area=w*h*(np.pi/4 if l.type == "AREA" and l.shape in ("DISK", "ELLIPSE") else 1)*abs(sx[0]*sx[1]), spot=l.spot_size if l.type == "SPOT" else 0, m=[list(r) for r in e.matrix_world]))
    return R
if __name__ == "__main__":
    bpy.app.handlers.load_post.append(fix); runpy.run_path(R+"/shared/run.py", run_name="__main__")
