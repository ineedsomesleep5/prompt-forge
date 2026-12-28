"""The museum: one building for the worlds hall and storm. Owner: hall.  x -10..10, y 0 (Great Wave wall) .. -72 (wall with the picture of the hall), z 0 .. 21.  Metres."""
import bpy, math, os, sys, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); TEX = HERE+"/tex/"; DL = ROOT+"/downloads/hall/"
for p in (ROOT+"/shared", ROOT+"/shared/pieces"):
    if p not in sys.path: sys.path.append(p)
import frame, gate
from gate import E, node, out, put, vm, vec, xyz
from mathutils import Vector, Matrix
HW, L, BAY = 10., 72., 9.; WZ = 1.45; CZ, CT = 11.7, 12.7; SX, SZ, RZ = 5.2, 18.4, 20.9            # half width, length, bay; wainscot top; cornice; skylight half width, height, ridge
WO, WH, WB = 14.0, 9.488, 2.4                                                                       # opening of the Great Wave: width, height, lower edge
WAVE_C = (0, 0, WB+WH/2); LOOP_W = 5.2; LOOP_C = (0, -L, 5.35)
P = "HL_"
def col(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def obj(name, data, c=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, data); (c or bpy.context.scene.collection).objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = scale; return o
def mesh(name, v, f, mats, mi=None, smooth=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if uv is not None: u = me.uv_layers.new(name="UVMap"); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); u.data.foreach_set("uv", np.asarray(uv, np.float32)[idx].ravel())
    me.update(); return me
class Geo:
    """collects boxes, sweeps, quads -> one mesh"""
    def __init__(s): s.v, s.f, s.m, s.n = [], [], [], 0
    def add(s, v, f, m=0): s.v += [tuple(q) for q in v]; s.f += [tuple(i+s.n for i in q) for q in f]; s.m += [m]*len(f); s.n += len(v)
    def box(s, a, b, m=0, bev=0.):
        x0, y0, z0 = a; x1, y1, z1 = b
        if not bev: s.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); return
        e = bev; import itertools; V = []; idx = {}
        for cx, cy, cz in itertools.product((0, 1), repeat=3):
            for ax in range(3): q = [x1 if cx else x0, y1 if cy else y0, z1 if cz else z0]; c = (cx, cy, cz);
            for ax in range(3):
                q = [(x0, x1)[cx], (y0, y1)[cy], (z0, z1)[cz]]
                for k in range(3):
                    if k != ax: q[k] += e*(-1 if c[k] else 1)
                idx[(cx, cy, cz, ax)] = len(V); V.append(q)
        F = []
        for ax in range(3):
            a1, a2 = [(1, 2), (2, 0), (0, 1)][ax]
            for sd in (0, 1):
                q = []
                for u, w in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = sd; c[a1] = u; c[a2] = w; q.append(idx[(*c, ax)])
                F.append(q if sd else q[::-1])
        for ax in range(3):
            a1, a2 = [(1, 2), (2, 0), (0, 1)][ax]
            for u in (0, 1):
                for w in (0, 1):
                    c0 = [0, 0, 0]; c0[a1] = u; c0[a2] = w; c1 = list(c0); c1[ax] = 1; q = [idx[(*c0, a1)], idx[(*c1, a1)], idx[(*c1, a2)], idx[(*c0, a2)]]; F.append(q if (u == w) else q[::-1])
        for c in itertools.product((0, 1), repeat=3): q = [idx[(*c, k)] for k in range(3)]; F.append(q if sum(c) % 2 else q[::-1])
        s.add(V, F, m)
    def sweep(s, prof, y0, y1, m=0, flip=False, seg=1, ends=False):
        """profile [(x, z)] along y"""
        n = len(prof); V = []; F = []
        for k in range(seg+1): y = y0+(y1-y0)*k/seg; V += [(x, y, z) for x, z in prof]
        for k in range(seg):
            for i in range(n-1): a = k*n+i; q = (a, a+1, a+1+n, a+n); F.append(q[::-1] if flip else q)
        if ends: F.append(tuple(range(n))); F.append(tuple(range(seg*n, seg*n+n))[::-1])
        s.add(V, F, m)
    def mesh(s, name, mats, smooth=False): return mesh(name, s.v, s.f, mats, s.m, smooth)

# ------------------------------------------------------------------ materials
def mat(name):
    m = bpy.data.materials.new(P+name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, m.node_tree
def img(path, data=False):
    n = os.path.basename(path); i = bpy.data.images.get(n)
    if not i: i = bpy.data.images.load(path); i.name = n
    if data: i.colorspace_settings.name = "Non-Color"
    return i
def tex(nt, path, v, data=False, ext="REPEAT", interp="Linear"): return node(nt, "ShaderNodeTexImage", {0: v}, image=img(path, data), extension=ext, interpolation=interp)
def opos(nt): return out(node(nt, "ShaderNodeTexCoord"), 3)
def noise(nt, v, s, d=4., r=.55, k=0): return out(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": s, "Detail": d, "Roughness": r}), k)
def mix(nt, k, a, b):
    n = node(nt, "ShaderNodeMix", {0: k}, data_type="RGBA"); put(nt, a if not isinstance(a, tuple) else (*a, 1)[:4], n.inputs[6]); put(nt, b if not isinstance(b, tuple) else (*b, 1)[:4], n.inputs[7]); return out(n, 2)
def bump(nt, h, s=.3, d=.01): return node(nt, "ShaderNodeBump", {"Height": h, "Strength": s, "Distance": d}).outputs[0]
def pbsdf(nt, **k):
    s = node(nt, "ShaderNodeBsdfPrincipled", {q.replace("_", " "): ((*v, 1) if isinstance(v, tuple) and len(v) == 3 and q != "Normal" else v) for q, v in k.items()}); node(nt, "ShaderNodeOutputMaterial", {0: s.outputs[0]}); return s
def cached(f):
    def g(*a):
        n = P+f.__name__[2:]+"".join("_"+str(x) for x in a); m = bpy.data.materials.get(n)
        if m: return m
        m = f(*a); m.name = n; return m
    return g
@cached
def m_floor():
    """polished marble like a mirror: big black slabs with gold veins, a pale lozenge field, thin pale bands"""
    m, nt = mat("floor"); p = opos(nt); x, y, z = xyz(nt, p); S = 2.5
    u = (x+100*S+S/2)/S; w = (y+100*S)/S; fu = u._m("FRACT")-.5; fw = w._m("FRACT")-.5; iu = u._m("FLOOR"); iw = w._m("FLOOR"); au, aw = fu.abs(), fw.abs()
    r1 = out(node(nt, "ShaderNodeTexWhiteNoise", {"Vector": vec(nt, iu, iw, 0)}, noise_dimensions="3D"), 1); off = vm(nt, "SCALE", r1, 7.)
    uvb = vm(nt, "ADD", vm(nt, "SCALE", p, 1/2.3), off); blk = tex(nt, DL+"Marble006_2K-JPG/Marble006_2K-JPG_Color.jpg", uvb); wht = tex(nt, DL+"Marble012_4K-JPG/Marble012_4K-JPG_Color.jpg", vm(nt, "ADD", vm(nt, "SCALE", p, 1/3.1), vm(nt, "SCALE", r1, 3.)))
    bc = vm(nt, "MULTIPLY", out(blk), (.62, .60, .64)); wc = vm(nt, "MULTIPLY", out(wht), (.30, .275, .24))
    dia = (au+aw); band = (dia-.5).abs(); isb = band.step(.019, .021, 1., 0., "LINEAR"); corner = dia.step(.66, .663, 0, 1, "LINEAR"); red = mix(nt, noise(nt, p, 2.6, 9., .68).step(.42, .7), (.10, .010, .010), (.30, .055, .035))
    c = mix(nt, corner*(au.max(aw)).step(.30, .302, 0, 1, "LINEAR")*0+corner, bc, red); c = mix(nt, isb, c, wc); jo = (dia-.52).abs().min((dia-.48).abs()).min((dia-.6615).abs()).min((.5-au).min(.5-aw)); g = jo.step(.0006, .0022, 1, 0)
    c = mix(nt, g*.8, c, (.02, .017, .014)); sm = out(tex(nt, TEX+"smudge.png", vm(nt, "SCALE", p, 1/5.3), True)); ro = sm.step(.35, .75, .035, .085)+g*.3+out(tex(nt, TEX+"smudge.png", vm(nt, "SCALE", p, 1/.9), True)).step(.55, .9, 0, .05)
    tilt = vm(nt, "SCALE", vm(nt, "SUBTRACT", r1, (.5, .5, .5)), .0035); nm = vm(nt, "NORMALIZE", vm(nt, "ADD", vm(nt, "ADD", out(node(nt, "ShaderNodeNewGeometry"), 1), tilt), vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, p, 1.7, 2., .5, 1), (.5, .5, .5)), .006)))
    pbsdf(nt, Base_Color=c, Roughness=ro, Normal=nm, IOR=1.62, Coat_Weight=.35, Coat_Roughness=.02); return m
@cached
def m_damask():
    """red silk damask: matt ground, satin figure, fine weave, uneven age"""
    m, nt = mat("damask"); p = opos(nt); x, y, z = xyz(nt, p); n = out(node(nt, "ShaderNodeNewGeometry"), 1); nx = xyz(nt, n)[0].abs(); h = nx.gt(.5)*y+(1-nx.gt(.5))*x; uv = vec(nt, h/.98, z/1.96)
    d = out(tex(nt, TEX+"damask.png", uv, True)); w = out(tex(nt, DL+"Fabric061_2K-JPG/Fabric061_2K-JPG_Displacement.jpg", vec(nt, h/.30, z/.30), True)); a = noise(nt, vec(nt, h, z*.35), .55, 5., .6)
    c = mix(nt, d, (.125, .0060, .0085), (.30, .0165, .019)); c = vm(nt, "SCALE", c, a.step(.25, .8, .62, 1.18)*(.72+w*.5))
    seam = ((h/1.96)._m("FRACT")-.5).abs().step(.4985, .4995); hgt = d*.45+w*.55-seam*1.5
    pbsdf(nt, Base_Color=c, Roughness=d.step(0, 1, .78, .43)+(w-.5)*.2, Specular_IOR_Level=.45, Sheen_Weight=.35, Sheen_Roughness=.35, Sheen_Tint=(.9, .25, .2), Normal=bump(nt, hgt, .55, .0035)); return m
@cached
def m_wood():
    m, nt = mat("wood"); p = opos(nt); x, y, z = xyz(nt, p); t = vec(nt, z/1.3+x*.07, (y+x)/1.7); c = out(tex(nt, DL+"Wood066_2K-JPG/Wood066_2K-JPG_Color.jpg", t)); r = out(tex(nt, DL+"Wood066_2K-JPG/Wood066_2K-JPG_Roughness.jpg", t, True)); n = noise(nt, p, 1.3, 5.)
    pbsdf(nt, Base_Color=vm(nt, "SCALE", vm(nt, "MULTIPLY", c, (.42, .30, .24)), n.step(.3, .75, .55, 1.15)), Roughness=r*.45+.12, Coat_Weight=.5, Coat_Roughness=.12, Normal=bump(nt, out(tex(nt, DL+"Wood066_2K-JPG/Wood066_2K-JPG_Displacement.jpg", t, True)), .35, .004)); return m
@cached
def m_plaster(kind="ivory"):
    m, nt = mat("plaster"); p = opos(nt); n = noise(nt, p, .8, 7., .65); f = noise(nt, p, 14., 5., .6); C = {"ivory": ((.150, .126, .098), (.235, .205, .165)), "night": ((.018, .026, .052), (.040, .055, .095)), "stone": ((.12, .108, .098), (.21, .195, .18))}[kind]
    pbsdf(nt, Base_Color=mix(nt, n.step(.3, .72), C[0], C[1]), Roughness=.55+(f-.5)*.4, Normal=bump(nt, f*.6+n, .25, .01)); return m
@cached
def m_gilt():
    """gilded stucco for the building: the gold of the frames without their attributes"""
    m, nt = mat("gilt"); p = opos(nt); n1 = noise(nt, p, 1.6, 7., .62); n2 = noise(nt, p, 17., 5., .7); g = mix(nt, n1.step(.32, .70), (1., .66, .235), (.80, .42, .12)); b = (n2+(n1-.5)*.4).step(.64, .74); pbsdf(nt, Base_Color=mix(nt, b, g, (.16, .035, .02)), Metallic=1-b*.8, Roughness=(.25+(n2-.5)*.4).max(.12), Normal=bump(nt, n2+n1, .25, .012)); return m
@cached
def m_iron():
    m, nt = mat("iron"); p = opos(nt); n = noise(nt, p, 9., 6., .65); pbsdf(nt, Base_Color=mix(nt, n.step(.5, .7), (.022, .028, .027), (.075, .045, .028)), Metallic=.6, Roughness=.42+(n-.5)*.5, Normal=bump(nt, n, .3, .006)); return m
@cached
def m_glass():
    """roof panes: you see the night through them, they mirror the hall"""
    m, nt = mat("glass"); p = opos(nt); fr = out(node(nt, "ShaderNodeFresnel", {0: 1.5})); d = noise(nt, p, .7, 6., .7).step(.45, .8, .02, .16); g = node(nt, "ShaderNodeBsdfGlossy", {0: (.9, .95, 1, 1), 1: .02}); t = node(nt, "ShaderNodeBsdfTransparent", {0: (.80, .90, .93, 1)}); df = node(nt, "ShaderNodeBsdfDiffuse", {0: (.30, .33, .33, 1)})
    a = node(nt, "ShaderNodeMixShader", {0: (fr*1.4).clamp(), 1: t.outputs[0], 2: g.outputs[0]}); b = node(nt, "ShaderNodeMixShader", {0: d, 1: a.outputs[0], 2: df.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: b.outputs[0]}); return m
@cached
def m_brass():
    m, nt = mat("brass"); p = opos(nt); n = noise(nt, p, 30., 5., .6); pbsdf(nt, Base_Color=(.86, .58, .24), Metallic=1., Roughness=.16+(n-.4)*.25, Normal=bump(nt, n, .08, .002)); return m
@cached
def m_velvet():
    m, nt = mat("velvet"); p = opos(nt); n = noise(nt, p, 60., 4., .7); pbsdf(nt, Base_Color=mix(nt, n, (.10, .004, .008), (.24, .010, .018)), Roughness=.95, Sheen_Weight=1., Sheen_Roughness=.28, Sheen_Tint=(1., .35, .35), Normal=bump(nt, n, .5, .004)); return m
def m_painting(key, path, scale=1., gain=1., glow=0.):
    """a real old painting: the scan, relief of the paint, canvas, fine cracks, varnish"""
    n = P+"paint_"+key; m = bpy.data.materials.get(n)
    if m: return m
    m, nt = mat("paint_"+key); uv = out(node(nt, "ShaderNodeTexCoord"), 2); p = opos(nt); t = tex(nt, path, uv, ext="EXTEND", interp="Cubic"); bw = out(node(nt, "ShaderNodeRGBToBW", {0: t.outputs[0]}))
    cr = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vm(nt, "ADD", p, vm(nt, "SCALE", noise(nt, p, 5., 3., .6, 1), .12)), "Scale": 9.}, feature="DISTANCE_TO_EDGE")).step(.0, .012, 1, 0)*noise(nt, p, .9, 3.).step(.45, .65)
    x, y, z = xyz(nt, p); weave = ((x*900).sin()*(y*900).sin()) if scale < 1.5 else noise(nt, p, 70., 3.)
    pbsdf(nt, Emission_Color=vm(nt, "MULTIPLY", out(t), (1., .80, .55)), Emission_Strength=glow, Base_Color=vm(nt, "SCALE", mix(nt, cr*.35, out(t), (.06, .04, .02)), gain), Roughness=.36+noise(nt, p, 2., 4.)*.12, Specular_IOR_Level=.12 if glow else .5, Coat_Weight=0. if glow else .35, Coat_Roughness=.10, Normal=bump(nt, bw*1.2+weave*.08-cr*.4, .38, .012*scale)); m.name = n; return m
def painting(key, w, loc, yaw, c, lod=1, gain=1., scale=1., canvas=True, back=False):
    """picture + golden frame + (empty) root; yaw = direction of its normal: 0 looks to -y, 90 to +x, -90 to -x, 180 to +y"""
    i = img(TEX+"p_%s.jpg" % key); h = w*i.size[1]/i.size[0]; r = obj(P+"pic_"+key, None, c, loc); r.rotation_euler = (math.pi/2, 0, math.radians(yaw)); fr = frame.build(w, h, lod=lod, name=P+"fr_"+key, collection=c, back=back, width=.16*min(w, h)); fr.parent = r
    if canvas: a, b = w/2, h/2; q = obj(P+"cv_"+key, mesh(P+"cv_"+key, [(-a, -b, -.02), (a, -b, -.02), (a, b, -.02), (-a, b, -.02)], [(0, 1, 2, 3)], m_painting(key, TEX+"p_%s.jpg" % key, scale, gain), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), c); q.parent = r
    return r, w, h

# ------------------------------------------------------------------ the building
def vault_curve(t):
    """t 0..1 from the cornice to the skylight, right side: x, z, inward normal"""
    a = t*math.pi/2; return HW-.25-(HW-.25-SX)*(1-math.cos(a)), CT+(SZ-CT)*math.sin(a), (-math.cos(a)*(SZ-CT), -math.sin(a)*(HW-.25-SX))
def bay_mesh():
    """one bay of the hall, y 0..-9, both sides, without floor: wainscot, damask, pilaster, cornice, vault with coffers, skylight with glass"""
    if bpy.data.meshes.get(P+"bay_R"): return [bpy.data.meshes[P+n] for n in ("bay_R", "bay_L", "bay_sky", "bay_glass", "orn_R", "orn_L")]
    M = [m_wood(), m_damask(), m_plaster("ivory"), m_gilt(), m_plaster("night"), m_iron(), m_plaster("stone")]; Y0, Y1 = 0., -BAY
    out_ = []
    for sd in (1, -1):
        G = Geo(); X = lambda d: sd*(HW-d)                                                   # d = distance from the wall into the hall
        def sw(pr, m, y0=Y0, y1=Y1): G.sweep([(X(d), z) for d, z in pr], y0, y1, m, flip=sd > 0)
        def bx(d0, d1, y0, y1, z0, z1, m, bev=0.): a, b = sorted((X(d0), X(d1))); G.box((a, min(y0, y1), z0), (b, max(y0, y1), z1), m, bev)
        sw([(0, WZ), (0, CZ)], 1); sw([(.10, 0), (.10, .30), (.085, .34), (.05, .36), (.05, WZ-.12), (.09, WZ-.10), (.12, WZ-.04), (.12, WZ), (0, WZ)], 0)
        n = 5; pw = (BAY-1.5)/n
        for k in range(n):                                                         # raised panels
            y = -.75-pw*(k+.5); bx(.05, .062, y+pw*.42, y-pw*.42, .48, WZ-.22, 0, .006); bx(.055, .095, y+pw*.36, y-pw*.36, .56, WZ-.30, 0, .03)
        # pilaster at both ends of the bay (half each)
        for y0, y1 in ((0, -.42), (-BAY+.42, -BAY)):
            bx(0, .26, y0, y1, 0, .55, 6, .0); bx(0, .22, y0, y1, .55, .70, 3); bx(0, .17, y0, y1, .70, CZ-1.15, 6); bx(0, .24, y0, y1, CZ-1.15, CZ-1.08, 3); bx(0, .30, y0, y1, CZ-.12, CZ, 3)
            for f in range(3): yy = y0+(y1-y0)*(f+.5)/3; bx(.17, .185, yy+.045, yy-.045, .95, CZ-1.4, 3, .006)
        # cornice with teeth
        sw([(0, CZ-.02), (.12, CZ), (.12, CZ+.10), (.18, CZ+.14), (.18, CZ+.38), (.24, CZ+.42), (.42, CZ+.44), (.42, CZ+.62), (.55, CZ+.66), (.72, CZ+.74), (.72, CZ+.86), (.80, CZ+.90), (.84, CZ+1.0), (.25, CZ+1.0)], 2)
        sw([(.185, CZ+.17), (.195, CZ+.17), (.195, CZ+.35), (.185, CZ+.35)], 3); sw([(.725, CZ+.77), (.735, CZ+.77), (.735, CZ+.84), (.725, CZ+.84)], 3)
        nt = 30
        for k in range(nt): y = -BAY*(k+.5)/nt; bx(.24, .38, y+.085, y-.085, CZ+.45, CZ+.60, 2)
        # vault: ribs + coffers mapped on the curve
        na, ny = 4, 5; tb = [.03+(.94)*i/na for i in range(na+1)]; yb = [-.45-(BAY-.9)*i/ny for i in range(ny+1)]
        def V(t, y, d):
            x, z, nn = vault_curve(t); l = math.hypot(*nn); return (sd*(x+nn[0]/l*d), y, z+nn[1]/l*d)
        def patch(t0, t1, y0, y1, d, m, nseg=3):
            T = [t0+(t1-t0)*i/nseg for i in range(nseg+1)]; vs = [V(t, y, d) for t in T for y in (y0, y1)]; G.add(vs, [((2*i, 2*i+1, 2*i+3, 2*i+2) if sd < 0 else (2*i, 2*i+2, 2*i+3, 2*i+1)) for i in range(nseg)], m)
        def ring(a, b, da, db, m):
            """between rectangle a and rectangle b (t0, t1, y0, y1) at depths da, db"""
            sa = [(a[0], a[2]), (a[1], a[2]), (a[1], a[3]), (a[0], a[3])]; sb = [(b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3])]; vs = [V(*q, da) for q in sa]+[V(*q, db) for q in sb]; G.add(vs, [((i, (i+1) % 4, 4+(i+1) % 4, 4+i) if sd > 0 else (i, 4+i, 4+(i+1) % 4, (i+1) % 4)) for i in range(4)], m)
        for i in range(na):
            for j in range(ny):
                r = (tb[i], tb[i+1], yb[j], yb[j+1]); ins = lambda k: (r[0]+k*(r[1]-r[0]), r[1]-k*(r[1]-r[0]), r[2]+k*(r[3]-r[2]), r[3]-k*(r[3]-r[2]))
                ring(r, ins(.07), 0, 0, 2); ring(ins(.07), ins(.09), 0, .04, 3); ring(ins(.09), ins(.11), .04, 0, 3); ring(ins(.11), ins(.13), 0, -.16, 2); ring(ins(.13), ins(.19), -.16, -.16, 2); ring(ins(.19), ins(.21), -.16, -.13, 3); ring(ins(.21), ins(.23), -.13, -.30, 3); q = ins(.23); patch(q[0], q[1], q[2], q[3], -.30, 4, 2)
        for y0, y1 in ((0, -.45), (-BAY+.45, -BAY)): patch(0, 1, y0, y1, .22, 2, 14); ye = y1 if y0 == 0 else y0; T = [i/14 for i in range(15)]; G.add([V(t, ye, d) for t in T for d in (0, .22)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(14)], 2); patch(.02, .98, y0-.1 if y0 == 0 else y0-.05, y1+.05 if y0 == 0 else y1+.1, .235, 3, 14)
        patch(0, tb[0], Y0, Y1, 0, 2, 1); patch(tb[-1], 1, Y0, Y1, 0, 2, 1)
        a = sd*SX; G.box((min(a, a+sd*.5), Y1, SZ-.05), (max(a, a+sd*.5), Y0, SZ+.45), 2); G.box((min(a-sd*.02, a+sd*.1), Y1, SZ+.05), (max(a-sd*.02, a+sd*.1), Y0, SZ+.16), 3); out_.append(G.mesh(P+("bay_R" if sd > 0 else "bay_L"), M))
    G = Geo()
    # skylight: iron arches, purlins, glass
    arc = lambda q: (SX*math.sin(q*math.pi/2)*1.0, SZ+.45+(RZ-SZ-.45)*math.cos(q*math.pi/2)); na = 18; nr = 6; Q = [-1+2*i/na for i in range(na+1)]
    def rib(y, w, d):
        vs = [];
        for q in Q: x, z = arc(q); k = (z-d-SZ-.45)/(max(1e-6, z-SZ-.45)) if False else 1; l = math.hypot(x/SX, 1); vs += [(x, y-w, z), (x, y+w, z), (x*(1-d/SX), y+w, z-d), (x*(1-d/SX), y-w, z-d)]
        fs = []
        for i in range(na): a = 4*i; fs += [(a+j, a+(j+1) % 4, a+4+(j+1) % 4, a+4+j) for j in range(4)]
        G.add(vs, fs, 5)
    for k in range(nr): rib(-BAY*(k+.5)/nr, .035, .16 if k % 3 else .26)
    for i in range(1, na, 2 if False else 3): x, z = arc(Q[i]); G.box((x-.03, Y1, z-.10), (x+.03, Y0, z+.0), 5)
    G.box((-.06, Y1, RZ-.2), (.06, Y0, RZ+.02), 5)
    out_.append(G.mesh(P+"bay_sky", M)); g = Geo(); rr = random.Random(4); ps = BAY/nr
    for k in range(-1, nr):
        for i in range(0, na, 3):
            y0 = max(-BAY, min(0, -ps*(k+.5))); y1 = max(-BAY, min(0, -ps*(k+1.5)))
            for j in range(3): (x0, z0), (x1, z1) = arc(Q[i+j]), arc(Q[i+j+1]); g.add([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], [(0, 1, 2, 3)], 0)
    gl = g.mesh(P+"bay_glass", [m_glass()])
    # ornaments: capitals and rosettes out of the carving kit of the frames
    out_.append(gl); lf = frame.leaf(.42, .20, 6, 1, 2.0, .6, 1); lb = frame.leaf(.62, .26, 6, 1, 1.9, .5, 2); sc = frame.scroll(.10, 2.0, 1, 1.0, .34); ros = frame._cat([frame._tr(frame.leaf(.30, .17, 5, 1, 1.4, .75, 4), rot=i*math.pi/4) for i in range(8)]+[frame._tr(frame.ball(.075, 1, 1.1), (0, 0, .06))])
    cap = frame._cat([frame._tr(lb, (x, .02, 0), math.pi/2, 1) for x in (-.24, 0., .24)]+[frame._tr(lf, (x, .02, .05), math.pi/2, 1.15) for x in (-.34, -.12, .12, .34)]+[frame._tr(sc, (sx*.31, .80, .10), 0 if sx < 0 else math.pi, 1.25, mirror=sx < 0) for sx in (-1, 1)])
    def place(p, M4): v, f, c = p; v4 = np.c_[v, np.ones(len(v))]@np.array(M4).T; return v4[:, :3], (f if np.linalg.det(np.array(M4)[:3, :3]) > 0 else f[:, ::-1]), c
    for sd in (1, -1):
        pts = []
        for y in (0, -BAY): pts.append(place(cap, Matrix(((0, 0, -sd, sd*(HW-.17)), (sd*1., 0, 0, y), (0, 1, 0, CZ-1.08), (0, 0, 0, 1)))))
        for i in range(4):
            for j in range(5):
                t = .03+.94*(i+.5)/4; x, z, nn = vault_curve(t); l = math.hypot(*nn); n = Vector((sd*nn[0]/l, 0, nn[1]/l)); X = Vector((0, 1, 0)); Yv = n.cross(X); o = Vector((sd*x, -.45-(BAY-.9)*(j+.5)/5, z))-n*.30; s = 1.15; pts.append(place(ros, Matrix(((X.x*s, Yv.x*s, n.x*s, o.x), (X.y*s, Yv.y*s, n.y*s, o.y), (X.z*s, Yv.z*s, n.z*s, o.z), (0, 0, 0, 1)))))
        v, f, c = frame._cat(pts); out_.append(frame._to_mesh(P+("orn_R" if sd > 0 else "orn_L"), v, f, c, [m_gilt()]))
    return out_
def end_wall(name, y, face, c, hole=None):
    """wall across the hall at y, looks to -y (face=-1) or +y (face=1): wainscot, damask, cornice, dark lunette above"""
    G = Geo(); s = face; Y = lambda d: y+s*d                                       # d into the hall
    def q(x0, x1, z0, z1, d, m): v = [(x0, Y(d), z0), (x1, Y(d), z0), (x1, Y(d), z1), (x0, Y(d), z1)]; G.add(v, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], m)
    def bx(x0, x1, d0, d1, z0, z1, m, bev=0.): a, b = sorted((Y(d0), Y(d1))); G.box((x0, a, z0), (x1, b, z1), m, bev)
    if hole: (hx, hz0, hz1) = hole; q(-HW, -hx, WZ, CZ+3, 0, 1); q(hx, HW, WZ, CZ+3, 0, 1); q(-hx, hx, WZ, hz0, 0, 1); q(-hx, hx, hz1, CZ+3, 0, 1)
    else: q(-HW, HW, WZ, CZ+3, 0, 1)
    bx(-HW, HW, 0, .05, 0, WZ-.1, 0); bx(-HW, HW, 0, .10, 0, .34, 0, .01); bx(-HW, HW, 0, .13, WZ-.11, WZ, 0, .015)
    n = 10; pw = (2*HW-1.)/n
    for k in range(n): x = -HW+.5+pw*(k+.5); bx(x-pw*.42, x+pw*.42, .05, .062, .48, WZ-.22, 0, .006); bx(x-pw*.36, x+pw*.36, .055, .095, .56, WZ-.30, 0, .03)
    # lunette up to the roof
    zt = CZ+3; bx(-HW, HW, 0, .28, zt, zt+.25, 2, .03); bx(-HW, HW, 0, .30, zt+.09, zt+.15, 3); q(-HW-.3, HW+.3, zt+.2, RZ+.6, -.02, 4)
    return obj(name, G.mesh(name, [m_wood(), m_damask(), m_plaster("ivory"), m_gilt(), m_plaster("night"), m_iron(), m_plaster("stone")]), c)
def bench_mesh():
    G = Geo(); lx, ly = 1.15, .34
    for x in (-.82, .82): G.box((x-.09, -.26, 0), (x+.09, .26, .34), 0, .015); G.box((x-.13, -.31, 0), (x+.13, .31, .05), 0, .012)
    G.box((-lx, -ly, .34), (lx, ly, .42), 0, .015); me = G.mesh(P+"bench_b", [m_wood()]); nx, ny = 56, 18; x = np.linspace(-1, 1, nx)[:, None]; y = np.linspace(-1, 1, ny)[None]; ed = np.clip((1-np.abs(x)**14)*(1-np.abs(y)**6), 0, 1)**.4; tuft = np.minimum(1, np.hypot((x*7) % 1-.5, (y*2.5) % 1-.5)*3.2); z = .42+.13*ed*(.72+.28*tuft)
    v = np.stack([(x*(lx-.02))+0*y, y*(ly-.02)+0*x, z], -1).reshape(-1, 3); cu = frame._to_mesh(P+"bench_c", v, frame._grid(nx, ny), np.zeros(nx*ny), [m_velvet()]); return me, cu
def lathe(name, prof, m, n=28):
    V = [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z) for r, z in prof for k in range(n)]; F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(prof)-1) for k in range(n)]; return mesh(name, V, F, m, smooth=True)
def post_mesh():
    return lathe(P+"post", [(0, 0), (.17, 0), (.175, .012), (.17, .03), (.13, .045), (.06, .06), (.03, .08), (.026, .10), (.024, .84), (.034, .85), (.034, .90), (.026, .91), (.030, .93), (.048, .95), (.055, .98), (.048, 1.015), (.025, 1.035), (0, 1.04)], m_brass())
def rope_mesh(l=1.9, sag=.26, name="rope"):
    n, k = 40, 10; V = []; F = []
    for i in range(n+1):
        t = i/n; x = l*(t-.5); z = .875-sag*(1-(2*t-1)**2); dz = sag*4*(2*t-1)/l; l2 = math.hypot(1, dz)
        for j in range(k): a = 2*math.pi*j/k; r = .021*(1+.0*math.sin(a)); V.append((x-dz/l2*r*math.sin(a), r*math.cos(a), z+r*math.sin(a)/l2))
    F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)]; return mesh(P+name, V, F, m_velvet(), smooth=True)
LAMP_K = (1., .74, .46)
def lamp(name, kind, loc, target, energy, color, c, size=1., size_y=None, spot=None, blend=.6, spread=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA":
        d.size = size
        if size_y: d.shape = "RECTANGLE"; d.size_y = size_y
        if spread: d.spread = math.radians(spread)
    elif kind == "SUN": d.angle = size
    else: d.shadow_soft_size = size
    if spot: d.spot_size = math.radians(spot); d.spot_blend = blend
    o = obj(name, d, c, loc); o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
SIDE = [  # key, width, side, bay, z of the centre
    ("sunflowers", 3.6, -1, 0, 5.3), ("starry", 5.6, 1, 0, 5.2), ("scream", 3.9, -1, 1, 5.5), ("lilies", 5.0, 1, 1, 5.3),
    ("babel", 5.8, -1, 2, 5.2), ("cafe", 3.9, 1, 2, 5.4), ("temeraire", 6.0, -1, 3, 5.2), ("sunrise", 5.6, 1, 3, 5.2), ("adam", 7.0, -1, 4, 5.0), ("almond", 5.2, 1, 4, 5.3), ("redfuji", 5.0, -1, 5, 5.3), ("lilies2", 6.4, 1, 5, 5.0), ("haystacks", 6.0, -1, 6, 5.2), ("babel", 5.8, 1, 6, 5.2), ("starry", 5.6, -1, 7, 5.2), ("sunflowers", 3.6, 1, 7, 5.3)]
UPPER = ["temeraire", "sunrise", "almond", "babel", "redfuji", "lilies2", "crows", "cafe", "sunrise", "haystacks"]
def bay_y(k): return -BAY*(k+.5)
def build_hall(lights=True, side=True, furniture=True):
    """everything that is the same in both worlds. returns a dict"""
    H = {}; c = col(P+"building"); mR, mL, mS, mG, oR, oL = bay_mesh(); H["side"] = {}; H["sky"] = []; H["glass"] = []
    for k in range(int(L/BAY)):
        for sd, m, o in ((1, mR, oR), (-1, mL, oL)):                              # hinge on the floor edge, so a wall can fold outward
            e = obj(P+"hinge_%s%d" % ("R" if sd > 0 else "L", k), None, c, (sd*HW, -BAY*k, 0)); H["side"][(sd, k)] = e
            for q in (m, o): w = obj(q.name+"_%d" % k, q, c, (-sd*HW, 0, 0)); w.parent = e
        H["sky"].append(obj(P+"sky_%d" % k, mS, c, (0, -BAY*k, 0))); g = obj(P+"glass_%d" % k, mG, c, (0, -BAY*k, 0)); g.visible_shadow = False; H["glass"].append(g)
    H["floor"] = obj(P+"floor", mesh(P+"floor", [(-HW-.3, -L-.6, 0), (HW+.3, -L-.6, 0), (HW+.3, 1, 0), (-HW-.3, 1, 0)], [(0, 1, 2, 3)], m_floor()), c)
    H["wall0"] = end_wall(P+"wall_wave", .28, -1, c, hole=(WO/2, WB, WB+WH)); H["wall1"] = end_wall(P+"wall_loop", -L-.12, 1, c)
    pc = col(P+"pictures"); r = obj(P+"wave_root", None, pc, WAVE_C); r.rotation_euler = (math.pi/2, 0, 0); f = frame.build(WO, WH, lod=0, name=P+"wave_frame", collection=pc, width=1.30); f.parent = r; a, b = WO/2, WH/2
    cv = obj(P+"wave_canvas", mesh(P+"wave_canvas", [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [(0, 1, 2, 3)], m_painting("wave", TEX+"wave_empty.jpg", 1.6, 1., .30), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), pc); cv.parent = r; H["wave_root"], H["wave_canvas"] = r, cv
    if side:
        H["pics"] = []
        def hang(key, w, sd, k, y, z, lod, small=False):
            hg = H["side"][(sd, k)]; r, w, h = painting(key, w, (-sd*.17, y+BAY*k, z), 90 if sd < 0 else -90, pc, lod=lod, back=small); r.parent = hg; H["pics"].append((r, key, sd, k, w, h)); return r, w, h
        for key, w, sd, k, z in SIDE:
            r, w, h = hang(key, w, sd, k, bay_y(k), z, 1); H.setdefault("pic_"+key, r)
            G = Geo(); G.box((-w*.28, h/2+.24, .46), (w*.28, h/2+.30, .54), 0, .012); [G.box((x-.012, h/2+.10, .0), (x+.012, h/2+.27, .50), 0) for x in (-w*.2, w*.2)]; q = obj(P+"plamp", G.mesh(P+"plamp", [m_brass()]), pc); q.parent = r
        i = 0
        for k in range(8):
            for sd in (1, -1):
                for dy in (-2.05, 2.05): key = UPPER[(i*7+k) % len(UPPER)]; im = img(TEX+"p_%s.jpg" % key); A = im.size[0]/im.size[1]; hang(key, min(1.65*A, 2.6), sd, k, bay_y(k)+dy, 10.05, 2 if k > 1 else 1, True); i += 1
    if furniture:
        fc = col(P+"furniture"); bb, bc = bench_mesh(); po, ro = post_mesh(), rope_mesh(); H["bench"] = []; H["post"] = []; H["rope"] = []
        for y in (-11.5, -30.5, -39, -47.5, -56, -64): e = obj(P+"bench_e%d" % -int(y), None, fc, (0, y, 0)); e.rotation_euler.z = math.pi/2; H["bench"].append(e); [setattr(obj(P+"bench", m, fc), "parent", e) for m in (bb, bc)]
        for s in (1, -1):
            for k in range(8):
                for i in range(4):
                    y = -BAY*k-1.65-1.9*i; H["post"].append(obj(P+"post", po, fc, (s*(HW-1.7), y, 0)))
                    if i < 3: q = obj(P+"rope", ro, fc, (s*(HW-1.7), y-.95, 0)); q.rotation_euler.z = math.pi/2; H["rope"].append(q)
        for i in range(9):
            x = -7.6+1.9*i; H["post"].append(obj(P+"postw", po, fc, (x, -2.6, 0)))
            if i < 8: H["rope"].append(obj(P+"ropew", ro, fc, (x+.95, -2.6, 0)))
    if lights: H["lights"] = build_lights()
    return H
def build_lights():
    c = col(P+"lights"); w = bpy.data.worlds.new(P+"night"); bpy.context.scene.world = w; nt = w.node_tree or (setattr(w, "use_nodes", True), w.node_tree)[1]; nt.nodes.clear(); d = out(node(nt, "ShaderNodeTexCoord"), 0); z = xyz(nt, d)[2]
    cl = noise(nt, vm(nt, "MULTIPLY", d, (2.2, 1.2, 3.)), 1.4, 8., .6); sky = mix(nt, z.step(0, 1), (.030, .055, .13), (.010, .024, .075)); sky = mix(nt, cl.step(.48, .75)*.8, sky, (.10, .15, .26)); st = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": d, "Scale": 60.})).step(.0, .035, 2.2, 0)*noise(nt, d, 9., 2.).step(.5, .6)
    b = node(nt, "ShaderNodeBackground", {0: vm(nt, "ADD", sky, vm(nt, "SCALE", (.8, .9, 1.), st*(1-cl.step(.45, .6)))), 1: 1.}); node(nt, "ShaderNodeOutputWorld", {0: b.outputs[0]}); q = {}
    q["moon"] = lamp(P+"moon", "SUN", (0, 0, 40), (-5.5, -11., 22.), 5.5, (.62, .76, 1.), c, size=.006)
    q["sky"] = lamp(P+"skylight", "AREA", (0, -L/2, SZ+.2), (0, -L/2, 0), 5200., (.36, .52, 1.), c, size=2*SX-.4, size_y=L-1); q["sky"].visible_camera = q["sky"].visible_glossy = q["sky"].visible_transmission = False
    for i, (key, w_, sd, k, z) in enumerate(SIDE):
        l = lamp(P+"pl_%d" % i, "AREA", (sd*(HW-1.7), bay_y(k), z+3.6), (sd*HW, bay_y(k), z-.3), 230, LAMP_K, c, size=w_*.8, size_y=.25, spread=100); l.visible_camera = False; q["pl_%d" % i] = l
    return q
def camera(name="HL_cam"):
    d = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; d.sensor_width = 36; d.sensor_fit = "AUTO"; d.lens = 24; d.clip_start = .03; d.clip_end = 3000; return o
def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for b in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.node_groups, bpy.data.worlds):
        for i in list(b): b.remove(i)
