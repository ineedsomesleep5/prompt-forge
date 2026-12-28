"""ADAM: far below the clouds it is night: the museum with its lit glass roof, one golden pane. Built in metres of the hall (ridge = 0, floor = -23), U world units per metre"""
from ad_core import *
U = PANE_W/5.; FLOOR = -23.; W2, LA, LB, RISE = 6.5, -50.6, 39.4, 3.6     # as the hall has it: skylight 2.6 panes wide, 72 of its metres long, the pane at y = -31.5
def M(p): return np.asarray(p, float)*U+PANE
class Geo:
    def __init__(s): s.V, s.F, s.n = [], [], 0
    def box(s, a, b):
        a, b = np.minimum(a, b), np.maximum(a, b); v = [(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]; s.V += v; k = s.n; s.F += [(k, k+3, k+2, k+1), (k+4, k+5, k+6, k+7)]+[(k+i, k+(i+1) % 4, k+4+(i+1) % 4, k+4+i) for i in range(4)]; s.n += 8
    def bar(s, a, b, w, h, up=(0, 0, 1)):
        a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); x = np.cross(d, up); x /= np.linalg.norm(x)+1e-9; y = np.cross(x, d); s.V += [tuple(p+x*i*w+y*j*h) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k = s.n; s.F += [(k, k+1, k+2, k+3), (k+4, k+7, k+6, k+5)]+[(k+i, k+4+i, k+4+(i+1) % 4, k+(i+1) % 4) for i in range(4)]; s.n += 8
    def quad(s, *p): s.V += list(p); k = s.n; s.F.append((k, k+1, k+2, k+3)); s.n += 4
    def make(s, name, m, attrs=None): o = obj(name, mesh_np(name, M(s.V), np.array(s.F), [m], False, attrs), "night"); show(o, 1440, 1560); return o
arc = lambda x: -RISE*(1-math.sqrt(max(0., 1-(x/W2)**2)))
def glass_mat():
    m, nt = mat("glass"); P = geom(nt, 0); q = vm(nt, "SCALE", vm(nt, "SUBTRACT", P, tuple(PANE)), 1/U); x, y, z = xyz(nt, q); r = attr(nt, "r"); u, v = attr(nt, "pu"), attr(nt, "pv")
    ed = ((u*(1-u)*4).max(0.)._m("POWER", .5)*(v*(1-v)*4).max(0.)._m("POWER", .5)); dirt = noise(nt, q, 1.7, 5., .65); fine = noise(nt, q, 9., 4., .6)
    # what shines through the milk glass: the gallery below, its rows of picture lamps, the trusses
    tr = ((y/3.)._m("FRACT")-.5).abs().step(.40, .47); lamps = (((y/2.)._m("FRACT")-.5).abs()*2.); lp = ((x.abs()-4.4).abs()*.8+lamps*.9).step(.1, 1.3, 1., 0.); g = (.46+lp*1.25+(1-(x/W2).abs())*.30)*(r*.45+.72)*(1-tr*.35)*(ed*.55+.45)*(dirt.step(.3, .72, 1.1, .62))
    c = mixc(nt, (g*.75).clamp(), (.95, .30, .055), (1., .66, .27)); e = node(nt, "ShaderNodeEmission", {0: c, 1: g*1.35}); wet = bump(nt, noise(nt, q, 14., 3., .6)+(voro(nt, q, 11.).outputs[0] if False else fine)*.6, .35, .05*U)
    gl = node(nt, "ShaderNodeBsdfGlossy", {0: (.9, .95, 1., 1), "Roughness": .06, "Normal": wet}); fr = node(nt, "ShaderNodeFresnel", {"IOR": 1.5, "Normal": wet}); b = mixs(nt, out(fr)*1.4, e, gl)
    # the first pigments have already come down
    dst = noise(nt, vm(nt, "ADD", q, (7., 3., 0.)), .75, 6., .68).step(.56, .70)*noise(nt, q, 16., 3., .6).step(.40, .56); hu = noise(nt, q, .33, 2., .5); pc = ramp(nt, hu, (.34, PIG[0]), (.42, PIG[5]), (.48, PIG[2]), (.54, PIG[1]), (.60, PIG[6]), (.68, PIG[4])); b = mixs(nt, dst*.85, b, mixs(nt, .5, node(nt, "ShaderNodeBsdfDiffuse", {0: pc}), node(nt, "ShaderNodeEmission", {0: pc, 1: .55*1.}))); finish(nt, b); return m
def solid(name, c, rough=.6, metal=0., sc=2., amt=.35, wet=0.):
    m, nt = mat(name); q = vm(nt, "SCALE", vm(nt, "SUBTRACT", geom(nt, 0), tuple(PANE)), 1/U); n = noise(nt, q, sc, 6., .65); w = noise(nt, q, .35, 3.).step(.45, .6)*wet; cc = vm(nt, "SCALE", c, (1-amt)+n*amt*2); finish(nt, node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": cc, "Roughness": (rough+(n-.5)*.2)*(1-w*.85), "Metallic": metal, "Normal": bump(nt, n, .5*(1-0), .05*U)})); return m
def night():
    g = np.random.default_rng(71); gm = glass_mat(); iron = solid("iron", (.035, .040, .045), .45, .6, 5.); lead = solid("lead", (.10, .115, .135), .42, .5, 1.6, .3, .7); slate = solid("slate", (.055, .062, .075), .5, 0., 3., .5, .8); stone = solid("sandstone", (.42, .35, .26), .85, 0., 1.4, .3); cob = solid("cobble", (.060, .058, .055), .55, 0., 4., .5, 1.); green = solid("hedge", (.012, .028, .010), .9, 0., 6., .7)
    pw, ph = 2.5*1.17, 3.125*1.17                                                   # the hole for the golden pane and its frame
    xs = [W2*math.sin(a) for a in np.linspace(-math.pi/2, math.pi/2, 17)]; ys = np.linspace(LA, LB, 91); V, F, r, pu, pv = [], [], [], [], []; n = 0; fr = Geo()
    for i in range(16):
        for j in range(90):
            if max(abs(xs[i]), abs(xs[i+1])) < pw+.75 and max(abs(ys[j]), abs(ys[j+1])) < ph+.6: continue
            x0, x1, y0, y1 = xs[i], xs[i+1], ys[j], ys[j+1]; t = g.normal(0, .006, 4); V += [(x0, y0, arc(x0)+t[0]), (x1, y0, arc(x1)+t[1]), (x1, y1, arc(x1)+t[2]), (x0, y1, arc(x0)+t[3])]; F.append((n, n+1, n+2, n+3)); n += 4; r += [g.random()]*4; pu += [0, 1, 1, 0]; pv += [0, 0, 1, 1]
    o = obj("roof_glass", mesh_np("roof_glass", M(V), np.array(F), [gm], False, {"r": np.array(r), "pu": np.array(pu, float), "pv": np.array(pv, float)}), "night"); show(o, 1440, 1560)
    for x in xs[1:-1]:                                                              # glazing bars along the vault, ribs across it, a ridge walk with a rail
        for y0, y1 in (((LA, -ph-.5), (ph+.5, LB)) if abs(x) < pw+.5 else ((LA, LB),)): fr.bar((x, y0, arc(x)+.03), (x, y1, arc(x)+.03), .028, .05)
    for j, y in enumerate(ys):
        big = j % 6 == 0; w, h = (.13, .17) if big else (.035, .06)
        for i in range(16):
            if max(abs(xs[i]), abs(xs[i+1])) < pw+.75 and abs(y) < ph+.4: continue
            fr.bar((xs[i], y, arc(xs[i])+h*.5), (xs[i+1], y, arc(xs[i+1])+h*.5), w, h, (0, 1, 0) if False else (0, 0, 1))
    for sx in (-1, 1):
        for y0, y1 in ((LA, -ph-.55), (ph+.55, LB)): fr.box((sx*.42-.05, y0, .06), (sx*.42+.05, y1, .16)); [fr.bar((sx*.42, y, .1), (sx*.42, y, .95), .02, .02, (0, 1, 0)) for y in np.arange(y0, y1, 1.)]; fr.bar((sx*.42, y0, .95), (sx*.42, y1, .95), .025, .025)
    for y0, y1 in ((LA, -ph-.55), (ph+.55, LB)): [fr.box((-.38, y, .10), (.38, y+.16, .13)) for y in np.arange(y0, y1-.2, .24)]
    fr.make("roof_iron", iron); eave = -RISE-.1
    gt = Geo(); [gt.box((sx*W2, LA-.5, eave-.35), (sx*(W2+1.1), LB+.5, eave)) for sx in (-1, 1)]; gt.box((-W2-1.1, LA-1.2, eave-.35), (W2+1.1, LA, eave)); gt.box((-W2-1.1, LB, eave-.35), (W2+1.1, LB+1.2, eave))
    for sx in (-1, 1):                                                              # lead gutters with standing seams, then the slate roofs of the side galleries
        for y in np.arange(LA, LB, .8): gt.box((sx*W2, y-.02, eave), (sx*(W2+1.1), y+.02, eave+.05))
    gt.make("gutter", lead); sl = Geo()
    for sx in (-1, 1):
        X0, X1 = W2+1.1, 15.5; nx, k = 26, 0
        for i in range(nx):
            a, b = X0+(X1-X0)*i/nx, X0+(X1-X0)*(i+1)/nx; za, zb = eave-.2-(a-X0)*.45, eave-.2-(b-X0)*.45
            for y in np.arange(LA-1+(i % 2)*.3, LB+1, .6): h = .035+g.uniform(0, .02); q = [(sx*a, y+.01, za+.004), (sx*(b+.05), y+.01, zb+h), (sx*(b+.05), y+.59, zb+h), (sx*a, y+.59, za+.004)]; sl.quad(*(q if sx > 0 else q[::-1]))
    sl.make("slates", slate); st = Geo(); zc = eave-.2-(15.5-W2-1.1)*.45
    for sx in (-1, 1):                                                              # parapet with balusters and urns, chimneys
        st.box((sx*15.5, LA-3, zc-1.2), (sx*16.3, LB+3, zc+.25)); st.box((sx*15.4, LA-3, zc+1.05), (sx*16.4, LB+3, zc+1.28))
        for y in np.arange(LA-2.8, LB+2.8, .42): st.box((sx*15.75, y, zc+.25), (sx*16.05, y+.2, zc+1.05))
        for y in np.arange(LA-3, LB+3.1, 6.): st.box((sx*15.3, y-.4, zc), (sx*16.5, y+.4, zc+1.5)); st.box((sx*15.55, y-.3, zc+1.5), (sx*16.25, y+.3, zc+2.3))
        for y in (-27, -13, 14, 26): st.box((sx*11.2, y-.6, zc), (sx*12.4, y+.6, zc+5.2)); st.box((sx*11.05, y-.75, zc+4.7), (sx*12.55, y+.75, zc+5.))
        st.box((sx*15.6, LA-3, FLOOR), (sx*16.2, LB+3, zc))
    st.make("parapet", stone); gr = Geo(); gr.quad((-160, -160, FLOOR), (160, -160, FLOOR), (160, 160, FLOOR), (-160, 160, FLOOR)); gr.make("ground", cob); he = Geo()
    for sx in (-1, 1):
        for i in range(5):
            for j in range(-6, 7):
                x, y = 23+i*9, j*9
                for a, b in (((x-3.4, y-3.4), (x+3.4, y-2.7)), ((x-3.4, y+2.7), (x+3.4, y+3.4)), ((x-3.4, y-2.7), (x-2.7, y+2.7)), ((x+2.7, y-2.7), (x+3.4, y+2.7)), ((x-.9, y-.9), (x+.9, y+.9))): he.box((sx*a[0], a[1], FLOOR), (sx*b[0], b[1], FLOOR+1.1))
    he.make("hedges", green)
    # light: warm spill beside the glass, lanterns in the garden, a cold moon. nothing of the day comes down here
    def lamp(name, ty, loc, e, c, size=.2, **k):
        l = bpy.data.lights.new("AD_"+name, ty); l.color = c; o = obj(name, l, "night", tuple(M(loc)) if ty != "SUN" else (0, 0, 0)); on = 1450
        if ty == "AREA": l.shape = "RECTANGLE"; l.size, l.size_y = k["sx"]*U, k["sy"]*U; o.rotation_euler = k["rot"]
        elif ty == "SUN": l.angle = .02
        else: l.shadow_soft_size = size*U
        key(l, "energy", [(on-1, 0.), (on, e)], "CONSTANT"); return o
    for sx in (-1, 1): lamp("spill%d" % sx, "AREA", (sx*(W2+.4), -5.6, eave+1.6), 2.6*U*U*900, (1., .55, .22), sx=1., sy=88., rot=(0, sx*math.radians(-35), 0))
    for sx in (-1, 1):
        for j in range(-3, 4): lamp("lant%d_%d" % (sx, j), "POINT", (sx*18.6, j*12., FLOOR+4.2), 700*U*U, (1., .60, .27), .25)
    lid, nt = mat("lid"); finish(nt, node(nt, "ShaderNodeBsdfDiffuse", {0: (.004, .006, .012, 1)})); e = 60000.; o = obj("lid", mesh_np("lid", [(-e, -e, SEA-90), (e, -e, SEA-90), (e, e, SEA-90), (-e, e, SEA-90)], np.array([[0, 1, 2, 3]]), [lid]), "night"); o.visible_camera = o.visible_glossy = o.visible_transmission = False
    a = bpy.data.lights.new("AD_moon", "AREA"); a.shape = "DISK"; a.size = 30*U; a.color = (.45, .60, 1.); o = obj("moon", a, "night", tuple(M((-38., -30., 12.)))); o.rotation_euler = (Vector((0, 0, 0))-Vector((-38., -30., 12.))).to_track_quat("-Z", "Y").to_euler(); key(a, "energy", [(1449, 0.), (1450, 1500*U*U)], "CONSTANT"); print("NIGHT", len(st.F)+len(fr.F)+len(sl.F), "faces", flush=True)

def rain(n=42000):
    """we fall with the colours: clots of powder, drops of paint and flakes round the lens, slowly overtaken"""
    from ad_life import bits, bit_mat
    g = np.random.default_rng(81); zc = {f: cam(f)[0][2] for f in range(1440, 1502)}; F = np.arange(1440, 1503)
    m, nt = mat("rain"); c = attr(nt, "cr", 1); w = attr(nt, "wet"); d = vm(nt, "DOT_PRODUCT", geom(nt, 1), tuple(SUN), o=1).step(-.6, 1., .35, 1.2); dk = keyed(nt, "night", [(1455, 1.), (1470, .55), (1500, .75)]); n_ = noise(nt, geom(nt, 0), .8, 4., .65); e = node(nt, "ShaderNodeEmission", {0: vm(nt, "SCALE", c, n_*.8+.6), 1: d*dk}); gl = node(nt, "ShaderNodeBsdfGlossy", {0: (1, 1, 1, 1), "Roughness": .12}); finish(nt, mixs(nt, w*.10, e, gl))
    a = g.uniform(0, 6.283, n); r = 9+g.random(n)**.75*230; z = g.uniform(-1500, 1100, n); C = np.stack([PANE[0]+r*np.cos(a), PANE[1]+r*np.sin(a), z], 1); rad = np.where(g.random(n) < .985, .05+.22*g.random(n)**2, g.uniform(.3, .8, n))*np.clip(r/60, .35, 1.5); ci = np.array(PIG)[g.integers(0, 8, n)]*g.uniform(.7, 1.3, (n, 1))
    me = points_np("rain", C, {"cr": ci, "rad": rad, "wet": (g.random(n) < .5).astype(float), "ph": g.random(n)}); gr, gi, go = geo_tree("rain"); fz = keyed(gr, "fall", [(int(f), (zc[min(f, 1501)]-zc[1440])*.72) for f in F], "LINEAR"); t = frame_value(gr); ph = gattr(gr, "ph")*6.283; P0 = E(gr, node(gr, "GeometryNodeInputPosition").outputs[0])
    q = vm(gr, "ADD", P0, vec(gr, (t*.11+ph).sin()*3., (t*.09+ph*1.7).sin()*3., fz)); mp = node(gr, "GeometryNodeMeshToPoints", {"Mesh": gi.outputs[0], "Position": q, "Radius": gattr(gr, "rad")}); sm = node(gr, "GeometryNodeSetMaterial", {"Geometry": mp.outputs[0]}); sm.inputs["Material"].default_value = m; gr.links.new(sm.outputs[0], go.inputs[0]); o = obj("rain", me, "night"); o.modifiers.new("g", "NODES").node_group = gr; o.visible_shadow = False; show(o, 1444, 1560); print("RAIN", n, flush=True)
