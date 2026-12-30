"""WORLD: snowy cedars -> publish/WORLD_TREES.blend: collections WT_big (5 cedars 24-34 m), WT_far (3 light ones), WT_bush (4 low sprays), WT_bare (3 bare trees / hedge).   Geometry of the cedars from strike/work/BACKDROP/build.py (ours)."""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; from world import NT as WN, new_mat
reset()
def leafmat():
    m, n = new_mat("WORLD_cedar"); geo = n.node("ShaderNodeNewGeometry"); r = geo.outputs["Random Per Island"]; tc = n.node("ShaderNodeTexCoord").outputs["Object"]; no = n.noise(tc, 1.1, 4); f = n.noise(tc, 14., 3); nz = n.math('ABSOLUTE', n.node("ShaderNodeSeparateXYZ", {0: geo.outputs["True Normal"]}).outputs[2])
    leaf = n.mix(r, (.016, .024, .018), (.050, .062, .040)); leaf = n.mix(n.map(n.noise(tc, .5, 2), .55, .75), leaf, (.075, .045, .025)); k = n.map(n.math('ADD', n.math('ADD', n.math('MULTIPLY', nz, .55), n.math('MULTIPLY', no, .9)), n.math('MULTIPLY', f, .5)), .86, 1.22); sn = (.62, .65, .69)
    d = n.node("ShaderNodeBsdfDiffuse", {"Color": n.mix(k, leaf, sn)}).outputs[0]; t = n.node("ShaderNodeBsdfTranslucent", {"Color": n.mix(k, leaf, (.45, .48, .52))}).outputs[0]; n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeMixShader", {0: .3, 1: d, 2: t}).outputs[0]}); return m
def barkmat():
    m, n = new_mat("WORLD_bark"); uv = n.node("ShaderNodeUVMap").outputs[0]; BK = P("assets", "ph", "japanese_cedar_bark", "textures"); a = n.img(BK + "/japanese_cedar_bark_diff_2k.jpg", uv); h = n.img(BK + "/japanese_cedar_bark_disp_2k.png", uv, 1); geo = n.node("ShaderNodeNewGeometry"); pos = n.node("ShaderNodeTexCoord").outputs["Object"]
    wind = n.vmath('DOT_PRODUCT', geo.outputs["Normal"], (.25, -.95, .2)); k = n.math('MULTIPLY', n.map(wind, .1, .9), n.map(n.math('ADD', n.noise(pos, 3., 4), n.math('MULTIPLY', h, .5)), .55, .85)); col = n.mix(k, n.mix(1., a, (.42, .40, .40), 'MULTIPLY'), (.62, .65, .69)); n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .85, "Normal": n.node("ShaderNodeBump", {"Height": h, "Strength": 1., "Distance": .05}).outputs[0]}).outputs[0]}); return m
MB, ML = barkmat(), leafmat()
def mesh(name,V,Fc,mats,mi=None,uv=None,smooth=True):
    me=bpy.data.meshes.new("BD_"+name); V=np.asarray(V,np.float32); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel())
    Fc=[np.asarray(f,np.int32) for f in(Fc if isinstance(Fc,list) else [Fc]) if len(f)]; idx=np.concatenate([f.ravel() for f in Fc]); tot=np.concatenate([np.full(len(f),f.shape[1]) for f in Fc])
    me.loops.add(len(idx)); me.loops.foreach_set("vertex_index",idx); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start",np.concatenate([[0],np.cumsum(tot)[:-1]])); 
    for x in mats: me.materials.append(x)
    if mi is not None: me.polygons.foreach_set("material_index",np.asarray(mi,np.int32))
    if uv is not None: l=me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv",np.asarray(uv,np.float32)[idx].ravel())
    me.polygons.foreach_set("use_smooth",np.full(len(tot),smooth)); me.update(); me.validate(); return me
def grid(nu,nv,wrap=True):
    a=np.arange(nu if wrap else nu-1); b=np.arange(nv-1); A,B=np.meshgrid(a,b,indexing='ij'); A2=(A+1)%nu
    return np.stack([A*nv+B,A2*nv+B,A2*nv+B+1,A*nv+B+1],-1).reshape(-1,4)
def branch(rg,L,simple=False):
    """a drooping cedar branch along +X: stick + many hanging tufts of tapering 'ropes'"""
    V=[];Fq=[];n=0; k=24 if not simple else 4; nr=24 if not simple else 5; t=np.linspace(0,1,8); ax=np.stack([L*t,.12*L*np.sin(t*2.5+rg.random()*6)*t,L*(.10*t-.42*t**2+.12*t**4*rg.uniform(0,2))],-1)
    for i in range(7):
        w=.055*(1-t[i])*L/4+.008; w2=.055*(1-t[i+1])*L/4+.008
        V+= [ax[i]+(0,w,0),ax[i]-(0,w,0),ax[i+1]-(0,w2,0),ax[i+1]+(0,w2,0)]; Fq.append((n,n+1,n+2,n+3)); n+=4
    Ft=[]
    for j in range(k):
        s=.18+.82*(j+rg.random())/k; p=np.array([np.interp(s,t,ax[:,c]) for c in range(3)]); side=1 if j%2 else -1; ln=L*.33*(1.15-s*.75)*rg.uniform(.6,1.25)
        dr=np.array([.65,side*rg.uniform(.35,.95),-.25-.3*rg.random()]); dr/=np.linalg.norm(dr)
        for r in range(nr):
            u=(r+.5)/nr; b=p+dr*ln*u+(0,0,-.18*ln*u*u); e=dr*(.5 if simple else .8)+rg.normal(0,.55 if simple else .42,3)+(0,0,-.35); e/=np.linalg.norm(e); l=ln*(rg.uniform(.28,.62) if simple else rg.uniform(.14,.34))*(1.1-.5*u); w=np.cross(e,rg.normal(0,1,3)); w/=np.linalg.norm(w)+1e-6; w*=l*(.075 if not simple else .2)
            V+=[b-w,b+w,b+e*l*.6+w*.8-(0,0,l*.08),b+e*l-(0,0,l*.22)]; Fq.append((n,n+1,n+2,n+3)); n+=4
    return np.array(V),np.array(Fq)
def tree(name,seed,H,r0,crown,nb,far=False):
    rg=np.random.default_rng(seed); nu,nv=(40,60) if not far else (6,8); a=np.arange(nu)/nu*2*np.pi; z=np.linspace(0,1,nv)**1.5*H
    A,Z=np.meshgrid(a,z,indexing='ij'); ph=rg.random(6)*6.28
    r=r0*((1-Z/H)**.8*.92+.02)+r0*.75*np.exp(-Z/1.3)*(1+.35*np.cos(5*A+ph[0])+.25*np.cos(8*A+ph[1]))
    r*=1+.05*np.cos(7*A+ph[2]+Z*.05)+.035*np.cos(13*A+ph[3]-Z*.07)+.02*np.cos(3*A+ph[4]+Z*.4)
    bx=.35*np.sin(Z/H*3+ph[4])*Z/H*2; by=.35*np.sin(Z/H*2.3+ph[5])*Z/H*2
    V=np.stack([r*np.cos(A)+bx,r*np.sin(A)+by,Z-.4],-1).reshape(-1,3); Fq=grid(nu,nv); uv=np.stack([A/(2*np.pi)*max(1,round(2*np.pi*r0/1.6)),Z/1.6],-1).reshape(-1,2)
    # last column wraps in uv: fine in this blur
    VV_=[V];FF=[Fq];n=len(V)
    lib=[branch(rg,1.,far) for _ in range(6)]
    for j in range(nb):
        u=((j+rg.random())/nb)**.85; zb=H*(crown+(1-crown)*u*.985); L=(H*.145*(1-u)**.75+.7)*rg.uniform(.6,1.3)*(min(1,.45+u*6)); bv,bf=lib[rg.integers(6)]
        an=j*2.4+rg.normal(0,.5); tilt=rg.normal(.02,.16)+.5*u**3; ca,sa,ct,st=np.cos(an),np.sin(an),np.cos(tilt),np.sin(tilt); v=bv*L
        v=np.stack([v[:,0]*ct-v[:,2]*st,v[:,1],v[:,0]*st+v[:,2]*ct],-1); v=np.stack([v[:,0]*ca-v[:,1]*sa,v[:,0]*sa+v[:,1]*ca,v[:,2]+zb],-1)
        v[:,0]+=np.interp(zb,z,bx[0]); v[:,1]+=np.interp(zb,z,by[0]); VV_.append(v); FF.append(bf+n); n+=len(v)
    V=np.concatenate(VV_); mi=np.concatenate([np.zeros(len(Fq)),np.ones(sum(len(f) for f in FF[1:]))]); UV=np.zeros((len(V),2)); UV[:len(uv)]=uv
    return mesh(name,V,np.concatenate(FF),[MB,ML],mi,UV)
def snowpads(me, seed, frac=.35, rs=1.):       # soft lumps of snow lying on the boughs
    g = np.random.default_rng(seed); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); q = [p for p in me.polygons if p.material_index == 1 and abs(p.normal.z) > .35 and g.random() < frac]; vv, ff = [], []; k = 0; th = np.linspace(0, 6.283, 7)[:-1]
    for p in q:
        c = np.array(p.center); r = g.uniform(.035, .11) * rs; a = V[list(p.vertices)]; d = a[2] - a[0]; d /= np.linalg.norm(d) + 1e-6; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s) + 1e-6
        for z, w in ((-.12, .92), (.30, .78)): vv += [c + d * np.cos(t) * r * w * 1.7 + s * np.sin(t) * r * w + np.array((0, 0, r * z * .8)) for t in th]
        vv.append(c + np.array((0, 0, r * .42))); ff += [(k + i, k + (i + 1) % 6, k + 6 + (i + 1) % 6, k + 6 + i) for i in range(6)] + [(k + 6 + i, k + 6 + (i + 1) % 6, k + 12) for i in range(6)]; k += 13
    m2 = bpy.data.meshes.new("pads"); m2.from_pydata([tuple(v) for v in vv], [], ff); m2.materials.append(SN); m2.shade_smooth(); return m2
def put(cn, name, me, pads=0, seed=0, rs=1.):
    c = coll(cn); o = bpy.data.objects.new("WORLD_" + name, me); c.objects.link(o)
    if pads: p = bpy.data.objects.new("WORLD_" + name + "_s", snowpads(me, seed, pads, rs)); c.objects.link(p); bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    print(name, len(o.data.polygons), flush=True)
from frost import snow_material; SN = snow_material()
for i, (H, r, c, nb) in enumerate([(31, .62, .16, 95), (26, .48, .10, 95), (34, .78, .24, 85), (23, .40, .07, 100), (29, .55, .35, 65)]): put("WT_big", f"cedar{i}", tree(f"cedar{i}", 100 + i, H, r, c, nb), .13, i)
for i, H in enumerate((27, 23, 31)): put("WT_far", f"cfar{i}", tree(f"far{i}", 200 + i, H, .42, .06, 120, True))
for i in range(4):
    rg = np.random.default_rng(300 + i); V = []; Fq = []; n = 0
    for j in range(16): v, f = branch(rg, rg.uniform(.6, 1.5)); t = rg.uniform(.3, 1.2); an = rg.uniform(0, 6.28); v = np.stack([v[:, 0] * np.cos(t) - v[:, 2] * np.sin(t), v[:, 1], v[:, 0] * np.sin(t) + v[:, 2] * np.cos(t)], -1); v = np.stack([v[:, 0] * np.cos(an) - v[:, 1] * np.sin(an), v[:, 0] * np.sin(an) + v[:, 1] * np.cos(an), v[:, 2]], -1); V.append(v); Fq.append(f + n); n += len(v)
    put("WT_bush", f"bush{i}", mesh(f"bush{i}", np.concatenate(V), np.concatenate(Fq), [MB, ML], np.ones(sum(map(len, Fq)))), .10, 40 + i, .45) if i < 1 else None
def shrub(seed, H, stems):          # winter shrub: many thin stems from one foot
    g = np.random.default_rng(seed); V, F = [], []
    def limb(q, d, L, r, lev):
        m = 4; ring = None; q = q.copy(); d = d.copy()
        for s in range(m + 1):
            x = np.cross(d, (0, 0, 1.)) + (1e-3, 0, 0); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.arange(3) / 3 * 6.283; w = r * (1 - .6 * s / m); k = len(V); V.extend(q + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * w)
            if ring is not None: F.extend([(ring + i, ring + (i + 1) % 3, k + (i + 1) % 3, k + i) for i in range(3)])
            ring = k
            if lev < 3 and s > 0:
                for _ in range(g.integers(1, 3)): e = d + g.normal(0, .55, 3) + (0, 0, .12); limb(q, e / np.linalg.norm(e), L * g.uniform(.35, .6), w * .6, lev + 1)
            q = q + d * L / m; d = d + g.normal(0, .13, 3) + (0, 0, .05); d /= np.linalg.norm(d)
    for _ in range(stems): a = g.uniform(0, 6.28); t = g.uniform(.1, .75); limb(np.array((np.cos(a) * .08, np.sin(a) * .08, -.05)), np.array((np.cos(a) * np.sin(t), np.sin(a) * np.sin(t), np.cos(t))), H * g.uniform(.5, 1.), .007 * H, 0)
    V = np.array(V); return mesh(f"bush{seed}", V, np.array(F, np.int32), [MB], None, np.stack([V[:, 0], V[:, 2]], 1))
for i, (H, st) in enumerate(((1.3, 9), (.9, 12), (1.7, 7))): put("WT_bush", f"bush{i + 1}", shrub(700 + i, H, st))
def bare(seed, H):          # leafless tree: tapering tubes, five levels
    g = np.random.default_rng(seed); V, F, U = [], [], []
    def limb(p, d, L, r, lev):
        k = 6 if lev < 2 else 4 if lev < 3 else 3; m = 5; q = p.copy(); dd = d.copy(); ring = None
        for s in range(m + 1):
            x = np.cross(dd, (0, 0, 1.)); x = x / np.linalg.norm(x) if np.linalg.norm(x) > .05 else np.array((1., 0, 0)); y = np.cross(dd, x); w = r * (1 - .55 * s / m); a = np.arange(k) / k * 6.283; idx = len(V); V.extend(q + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * w)
            if ring is not None: F.extend([(ring + i, ring + (i + 1) % k, idx + (i + 1) % k, idx + i) for i in range(k)])
            ring = idx
            if lev < 4 and s > (1 if lev == 0 else 0):
                for _ in range((1 if g.random() < .5 else 2) if lev < 3 else (1 if g.random() < .6 else 0)): e = dd + g.normal(0, .75, 3) + (0, 0, .05); limb(q.copy(), e / np.linalg.norm(e), L * g.uniform(.42, .68), w * .62, lev + 1)
            q = q + dd * L / m; dd = dd + g.normal(0, .16, 3) + (0, 0, .03); dd /= np.linalg.norm(dd)
    limb(np.array((0, 0, -.3)), np.array((.05, .03, 1.)), H * .55, H * .02, 0); V = np.array(V); F = np.array(F, np.int32); return mesh(f"bare{seed}", V, F, [MB], None, np.stack([V[:, 0] * .6 + V[:, 1] * .4, V[:, 2] * .6], 1))
for i, H in enumerate((9, 7, 5)): put("WT_bare", f"bare{i}", bare(500 + i, H))
publish("WORLD_TREES")
