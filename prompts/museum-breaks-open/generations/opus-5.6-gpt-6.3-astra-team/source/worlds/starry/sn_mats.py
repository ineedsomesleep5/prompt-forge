"""STARRY: materials"""
from sn_lib import *
from sn_const import *
FLOW = [(391, 0.), (430, .9), (455, 1.5), (470, 1.95), (500, 3.0), (577, 6.2), (625, 8.8), (661, 11.4), (691, 14.6)]
def houses():
    """0 stone, 1 tile, 2 wood, 3 window, 4 earth, 5 slate, 6 trim, 7 church glass"""
    L = []
    m, nt = mat("SN_stone"); uv = vm(nt, "SCALE", E(nt, node(nt, "ShaderNodeUVMap").outputs[0]), 1/2.3); rn = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); uv = vm(nt, "ADD", uv, vec(nt, rn*7.3, rn*3.1))
    d = tex(nt, ph("old_stone_wall", "diff"), uv, False); nm = node(nt, "ShaderNodeNormalMap", {"Strength": 1.3, "Color": tex(nt, ph("old_stone_wall", "nor_gl"), uv).outputs[0]}); n1 = fbm(nt, P, .55, 4.); st = ramp(nt, n1+(rn-.5)*.3, [(.3, (.50, .47, .44)), (.55, (.82, .77, .68)), (.75, (1.05, .98, .86))])
    surf(nt, bsdf(nt, Base_Color=mixc(nt, 1., E(nt, d.outputs[0]), st, "MULTIPLY"), Roughness=E(nt, tex(nt, ph("old_stone_wall", "rough"), uv).outputs[0]), Normal=nm.outputs[0])); L.append(m)
    m, nt = mat("SN_tile"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); r = attr(nt, "rnd"); c = ramp(nt, r, [(0, (.085, .035, .022)), (.25, (.23, .085, .042)), (.5, (.33, .135, .065)), (.72, (.40, .20, .105)), (.88, (.26, .17, .115)), (1, (.12, .085, .065))]); n1, n2 = fbm(nt, P, 1.1, 5.), fbm(nt, P, 26., 4.); li = (fbm(nt, P, 5.5, 6., .7)).step(.56, .70)*n1.step(.40, .62); c = mixc(nt, li*.6, vm(nt, "SCALE", c, n2*.9+.55), (.20, .20, .12)); bp = node(nt, "ShaderNodeBump", {"Height": n2+li*.5, "Strength": .5, "Distance": .012})
    surf(nt, bsdf(nt, Base_Color=c, Roughness=.62-li*0+(n1-.5)*.35, Normal=bp.outputs[0])); L.append(m)
    m, nt = mat("SN_wood"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); rn = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); g = fbm(nt, vm(nt, "MULTIPLY", P, (14., 14., 1.6)), 2., 5.); pa = ramp(nt, rn, [(0, (.05, .10, .13)), (.35, (.07, .13, .10)), (.65, (.16, .12, .08)), (1, (.10, .07, .05))], "CONSTANT"); c = mixc(nt, g.step(.52, .66), pa, (.13, .10, .075)); bp = node(nt, "ShaderNodeBump", {"Height": g, "Strength": .5, "Distance": .008}); surf(nt, bsdf(nt, Base_Color=c, Roughness=.6, Normal=bp.outputs[0])); L.append(m)
    m, nt = mat("SN_window"); s = xyz(nt, E(nt, node(nt, "ShaderNodeUVMap").outputs[0])); r = attr(nt, "rnd"); F = clock(nt); on = attr(nt, "t_on", "INSTANCER"); base = attr(nt, "lit", "INSTANCER"); k = (F-on); fl = k.step(-2, 3); fold = ((s[0]*46+r*30).sin()*.5+.5)*.5+.5; cur = (s[0]-.5).abs().step(.20+r*.0, .33); up = (s[1]*-1+1)*.45+.62
    lum = (base*(1-r.gt(.70)*.8)+fl*(1.25+(k*-.09).exp()*k.gt(0)*2.6))*up*(cur*(fold*.55-1)+1); c = mixc(nt, s[1]*.6+r*.25, (1., .56, .04), (1., .36, .0)); surf(nt, emis(nt, c, lum*(2.1+keyed(nt, "win", [(560, 0.), (596, 2.2), (630, 1.6), (650, .4)]))+.015)); L.append(m)
    m, nt = mat("SN_earth"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); n1, n2 = fbm(nt, P, 1.3, 8., .65), fbm(nt, P, 9., 6., .7); c = ramp(nt, n1, [(.3, (.022, .014, .010)), (.55, (.075, .048, .030)), (.75, (.15, .11, .075))]); bp = node(nt, "ShaderNodeBump", {"Height": n1+n2*.4, "Strength": 1., "Distance": .30}); surf(nt, bsdf(nt, Base_Color=c, Roughness=.9, Normal=bp.outputs[0])); L.append(m)
    m, nt = mat("SN_slate"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); r = attr(nt, "rnd"); n2 = fbm(nt, P, 12., 5.); c = vm(nt, "SCALE", ramp(nt, r, [(0, (.055, .070, .10)), (.5, (.10, .125, .165)), (1, (.17, .20, .235))]), n2*.8+.6); surf(nt, bsdf(nt, Base_Color=c, Roughness=.36+(n2-.5)*.3)); L.append(m)
    m, nt = mat("SN_trim"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); n1, n2 = fbm(nt, P, 2.2, 6.), fbm(nt, P, 22., 5.); c = ramp(nt, n1, [(.3, (.22, .20, .17)), (.6, (.42, .38, .32)), (.8, (.52, .48, .41))]); bp = node(nt, "ShaderNodeBump", {"Height": n2+n1, "Strength": .6, "Distance": .02}); surf(nt, bsdf(nt, Base_Color=c, Roughness=.8, Normal=bp.outputs[0])); L.append(m)
    m, nt = mat("SN_leaded"); s = xyz(nt, E(nt, node(nt, "ShaderNodeUVMap").outputs[0])); u, v = s[0]*3, s[1]*8; a, b = ((u+v)*1., (u-v)*1.); fr = lambda q: ((q-E(nt, node(nt, "ShaderNodeMath", {0: q}, operation="FLOOR").outputs[0]))-.5).abs(); lead = fr(a).max(fr(b)).step(.44, .47); wn = node(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D"); fl = lambda q: E(nt, node(nt, "ShaderNodeMath", {0: q}, operation="FLOOR").outputs[0]); put(nt, vec(nt, fl(a), fl(b)), wn.inputs["Vector"]); w = out(wn); c = ramp(nt, w, [(0, (1., .42, .08)), (.35, (1., .62, .22)), (.62, (1., .25, .05)), (.8, (.30, .55, 1.)), (.92, (1., .78, .42))], "CONSTANT"); surf(nt, emis(nt, c, (1-lead)*(w*.9+.9)+.01)); L.append(m)
    return L
def palette(nt, t, P):
    """absolute light over t (ramps stop at 1, so both axes are normalised)"""
    x1 = P[-1][0]; return sc(nt, ramp(nt, t*(1/x1), [(x/x1, tuple(q/6. for q in c)) for x, c in P]), 6.)
def flow_t(nt, uv, lic_, shift_, b, keys, span=1.7, fine=None):
    """the living filaments: three maps slide along their own streamlines in two crossfading phases -> brightness t (= sn_tone.tone)"""
    sh = tex(nt, shift_, uv, ext="EXTEND"); q = xyz(nt, E(nt, sh.outputs[0])); hm, hp = vec(nt, q[0], q[1]), vec(nt, q[2], E(nt, sh.outputs[1])); od = sc(nt, vm(nt, "SUBTRACT", hp, hm), .5); ev = sc(nt, add(nt, hp, hm), .5); t = keyed(nt, "flow", keys, "LINEAR"); lic = []; ws = []
    if fine: fp, u0, v0, su, sv, fk = fine; ux, vy, _ = xyz(nt, uv); xx, yy = (ux-u0)*su, (vy-v0)*sv; kf = xx.min(xx*-1+1).min(yy).min(yy*-1+1).step(0., .16)*keyed(nt, "fine", fk)          # a finer map of the great swirl for the flight into it
    for k in (0., .5):
        x = t+k; ph_ = x-E(nt, node(nt, "ShaderNodeMath", {0: x}, operation="FLOOR").outputs[0]); s = (0.5-ph_)*span
        p = add(nt, uv, add(nt, sc(nt, od, s), sc(nt, ev, s*s))); q_ = E(nt, tex(nt, lic_, p, ext="EXTEND").outputs[0]); q_ = mixc(nt, kf, q_, E(nt, tex(nt, fp, vec(nt, (xyz(nt, p)[0]-u0)*su, (xyz(nt, p)[1]-v0)*sv, 0.), ext="EXTEND").outputs[0])) if fine else q_; lic.append(sc(nt, vm(nt, "SUBTRACT", q_, (.5, .5, .5)), 7.)); ws.append(1-(ph_*2-1).abs())
    n = (ws[0]*ws[0]+ws[1]*ws[1]).sqrt(); s2, s1, s0 = xyz(nt, sc(nt, add(nt, sc(nt, lic[0], ws[0]), sc(nt, lic[1], ws[1])), n**-1.))              # png: R threads, G strands, B silk
    return (((b**2.7)*1.30+.007)*(s0*.62+s1*.62*(b+.4)+s2*.58*(b+.3)-.55).exp()).sqrt().min(1.7), b.step(.42, .85)*((s0+s1)*.75).step(.1, 1.5)*.92          # brightness, gold in the light bands
def redness(nt, a=658, z=688):
    """0 blue .. 1 red, a front that runs out from the eye"""
    r = keyed(nt, "red", [(a, 0.), (z, 1.)]); g = E(nt, node(nt, "ShaderNodeNewGeometry").outputs["Position"]); D = vm(nt, "LENGTH", vm(nt, "SUBTRACT", g, tuple(np.load(W+r"\plan.npz")["S1"])), o=1); return (D*-1+r*430.+(fbm(nt, g, .035, 3.)-.5)*50.).step(0, 24)
def burnt(nt, k, blue, red, gold): return mixc(nt, (k*(k*-1+1)*4.).min(1.), mixc(nt, k, blue, red), gold)
def sheet(name="SN_sheet"):
    """the traced sky. Additive, fades near the lens and at its border"""
    m, nt = mat(name); uv = E(nt, node(nt, "ShaderNodeUVMap").outputs[0]); ba = tex(nt, T+r"\base.exr", uv, ext="EXTEND", cs="Linear Rec.709"); c = xyz(nt, E(nt, ba.outputs[0])); t, gd = flow_t(nt, uv, T+r"\lic.png", T+r"\shift.exr", E(nt, ba.outputs[1]), FLOW, fine=(T+r"\lic_fine.png", .39567, .19810, 4.16667, 2.91667, [(632, 0.), (650, 1.)])); ye = ((c[0]+c[1]-c[2]*1.45)*2.6).clamp()+gd; ye = ye.min(1.)
    gp = palette(nt, t, SKY_GOLD); r = burnt(nt, redness(nt), mixc(nt, ye, palette(nt, t, SKY_BLUE), gp), palette(nt, t, SKY_RED), gp); vd = E(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"]); ed = xyz(nt, uv);
    geo = node(nt, "ShaderNodeNewGeometry"); fc = vm(nt, "DOT_PRODUCT", E(nt, geo.outputs["True Normal"]), E(nt, geo.outputs["Incoming"]), o=1).abs().step(.10, .52); graze = keyed(nt, "graze", [(391, 1.), (426, 1.), (440, 0.), (470, 0.), (510, 1.)]); late = keyed(nt, "soft", [(391, 1.), (426, 1.), (440, 0.), (470, 0.), (510, 1.), (640, 1.), (652, 0.)]); cut = keyed(nt, "cut", [(508, 0.), (532, 1.), (550, 1.), (562, 0.)]); un = keyed(nt, "unroll", [(549, 0.), (566, 1.)]); ew = late*.36+.10; edge = ed[0].step(0, ew)*(1-ed[0]).step(0, ew)*(1-ed[1]).step(0, .14)*(cut*(ed[1].step(.243, .296)-1)+1)*(un*(ed[1].step(.07, .16)-1)+1); on = keyed(nt, "on", [(391, .0), (424, .15), (441, 1.)]); surf(nt, additive(nt, emis(nt, r, vd.step(18, 90)*edge*(graze*(fc-1)+1)*on))); return m
def pulse(name="SN_pulse", red=True, gain=1., br=False):
    """strands: attribute heat 0..1, glow from the radius pulse stored as 'pw'"""
    m, nt = mat(name); h = attr(nt, "ht"); p = attr(nt, "pw"); c = palette(nt, h, SPARK)
    if red: c = burnt(nt, redness(nt), c, palette(nt, h, SPARK_RED), (1.6, .85, 0.))
    core = ((1-E(nt, node(nt, "ShaderNodeLayerWeight", {0: .5}).outputs[1]))**1.6)*1.75+.10 if br else 1.; surf(nt, emis(nt, c, (p*.85+.18)*gain*(attr(nt, "br") if br else 1.)*core)); return m
def star():
    """spinning fire like steel wool in a long exposure: gold, no lavender"""
    L = []
    for nm in ("SN_star_fire", "SN_moon_fire"):                                # the stars BURN while they roll (object alpha .62 -> 1): fewer strands, dark gaps, white-hot to dark red
        m, nt = mat(nm); h = attr(nt, "ht"); oi = node(nt, "ShaderNodeObjectInfo"); tint = E(nt, oi.outputs["Color"]); c = palette(nt, h, FIRE); q = xyz(nt, c); lum = q[0].max(q[1]); c = mixc(nt, ((1-E(nt, oi.outputs["Alpha"]))*h.step(.34, .92)*2.2).min(1.), vm(nt, "MULTIPLY", c, tint), vec(nt, lum*1.02, lum, lum*.66))
        if nm == "SN_moon_fire": surf(nt, emis(nt, c, 1.)); continue
        b = (E(nt, oi.outputs["Alpha"])-.62).step(.04, .36); x, y, z = xyz(nt, E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"])); r = (x*x+z*z+1e-5).sqrt(); gap = fbm(nt, vec(nt, x/r*1.5+y*2., z/r*1.5, r*10.), 1., 6., .62).step(.40, .68); rnd = E(nt, node(nt, "ShaderNodeHairInfo").outputs["Random"]); core = (1-E(nt, node(nt, "ShaderNodeLayerWeight", {0: .5}).outputs[1]))**1.4
        e = emis(nt, mixc(nt, b, c, palette(nt, (h*.55+gap*.55-.08+(rnd-.2)*.25).clamp(), WHEEL)), 1-b+b*(gap*gap*2.1+.16)*(core*1.3+.25)); mx = node(nt, "ShaderNodeMixShader", {0: b*rnd.step(.40, .44)}); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[2]); surf(nt, mx); L.append(m)
    m, nt = mat("SN_star_core"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); F = clock(nt); b = (E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Alpha"])-.62).step(.04, .36); n1 = fbm(nt, P, 14., 8., .62, F*.05, .6); n2 = fbm(nt, P, 48., 5., .6, F*.09); f = E(nt, node(nt, "ShaderNodeLayerWeight", {0: .5}).outputs[1]); x = (n1*.75+n2*.35).step(.36, .74); x2 = (n1*.75+n2*.35).step(.46, .66); surf(nt, emis(nt, mixc(nt, b, palette(nt, (x*.85+.12)*(1-f*.45), CORE), palette(nt, x2*(1-f*.35)+f*.12, WHEEL)), 1+b*.35)); L.append(m)
    m, nt = mat("SN_star_glow"); f = E(nt, node(nt, "ShaderNodeLayerWeight", {0: .5}).outputs[1]); z = 1-f; bf = E(nt, node(nt, "ShaderNodeNewGeometry").outputs["Backfacing"]); surf(nt, additive(nt, emis(nt, vm(nt, "MULTIPLY", E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Color"]), sc(nt, (.95, .40, 0.), (z**9.)*.42+(z**3.)*.05)), 1-bf))); L.append(m); return L
def spark(name="SN_spark"):
    """single flying sparks: 'heat' sinks with age ('age' 0..1 from the nodes)"""
    m, nt = mat(name); h = attr(nt, "ht"); a = attr(nt, "age"); surf(nt, emis(nt, palette(nt, (h*.36+.66)*(1-a*a*.64), EMBER), ((1-a)**.5)*(1+((1-a)**3.)*2.2))); return m
def tube():
    """wall of the river of light: endless fine currents, procedural so it stays sharp at any distance. uv = metres along, metres round; attr 'edge' 0..1"""
    m, nt = mat("SN_tube"); s = xyz(nt, E(nt, node(nt, "ShaderNodeUVMap").outputs[0])); ed = attr(nt, "edge"); go = attr(nt, "gold"); t = keyed(nt, "flow", FLOW, "LINEAR"); x, y = s[0]-t*34., s[1]; w = (fbm(nt, vec(nt, x*.010, y*.035, 0.), 1., 2.)-.5)*30+(fbm(nt, vec(nt, x*.030, y*.10, 3.), 1., 1.)-.5)*2.5; q = y+w
    n0, n1, n2, n3 = fbm(nt, vec(nt, x*.018, q*.11, 1.), 1., 3.), fbm(nt, vec(nt, (x-t*9)*.035, q*.62, 2.), 1., 4.), fbm(nt, vec(nt, (x-t*21)*.06, q*3.1, 5.), 1., 5., .62), fbm(nt, vec(nt, (x-t*30)*.10, q*15., 7.), 1., 3., .6)
    b = n0.step(.36, .68); v = ((n1-.5)*7.5+(n2-.5)*6.5+(n3-.5)*4.2-.9+b*1.5).exp()*(b*.34+.035); tt = (v+1e-6).sqrt().min(1.7); ye = ((n0+go*.32-.54)*6.).clamp()*tt.step(.42, .85); c = mixc(nt, ye, palette(nt, tt, SKY_BLUE), palette(nt, tt, SKY_GOLD)); al = (ed*2.4-1.+(n2-.5)*2.6+(n1-.5)*1.4).step(0., .45); vd = E(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"])
    e = emis(nt, c, 1.); mx = node(nt, "ShaderNodeMixShader", {0: al*vd.step(1.5, 7.)*.94*keyed(nt, "in", [(566, 0.), (572, 1.), (627, 1.), (634, 0.)])*(1-E(nt, node(nt, "ShaderNodeNewGeometry").outputs["Backfacing"]))}); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); surf(nt, mx); return m

def halo():
    """soft shells of light round the moon: a disc of fine currents running round, additive. object colour b = seed"""
    m, nt = mat("SN_halo"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); x, _, z = xyz(nt, P); r = (x*x+z*z+1e-6).sqrt(); sd = xyz(nt, E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Color"]))[2]; F = clock(nt); an = E(nt, node(nt, "ShaderNodeMath", {0: z, 1: x}, operation="ARCTAN2").outputs[0]); a = an+F*.018/(r+.25)+r*.5; cx, cz = a.cos(), a.sin()
    n = lambda k, q, s, d=3.: fbm(nt, vec(nt, cx*k, cz*k, r*q+sd+s), 1., d); w = (n(1.2, 1.5, 9.)-.5)*.10; r2 = r+w; n0, n1, n2 = n(1.4, 13., 0.), n(2.2, 34., 3., 4.), n(3.5, 120., 5., 3.); ring = (r2*46).sin()*.5+.5; v = ((n0-.5)*4.+(n1-.5)*4.5+(n2-.5)*3.+(ring-.5)*1.1-.7).exp()*r.step(.34, .47)*(r*-1+1.).step(0., .55)**1.4*.26+((r-.41)*-13.).exp()*r.step(.395, .42)*(n1*1.2+.4)*1.5
    c = MT_ramp(nt, r); vd = E(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"]); surf(nt, additive(nt, emis(nt, c, v*vd.step(8, 60)))); return m
def MT_ramp(nt, r): return ramp(nt, r, [(.40, (1., .55, .0)), (.58, (.95, .78, .02)), (.74, (.45, .70, .12)), (.88, (.03, .30, .75)), (1., (.01, .08, .6))])
