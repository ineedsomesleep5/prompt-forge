"""FROST: settled snow, rime and mud on armour, cloth, wood, people.  Owner: WORLD.
    import frost;  frost.apply(S, objs, snow=.5, frost=.5, mud=.5, caps=True, cell=.006, base=None)          S may be None (use it in your PUBLISH script: best place, then everything is baked once)
objs = all mesh objects of ONE man / thing together (they shelter each other), standing in their final pose, z up. Call it AFTER posing.
What it does: (1) writes the attribute "fr" (open to the sky, height over the feet) on every mesh, (2) gives every material a copy "<name>~s5f5m5" that ends in the node group WORLD_FROST
(flakes and dust on what looks up, rime on metal, mud from the feet up to the thighs), (3) caps=True: real little snow volumes on shoulders, helmet, sode, bow ... as child meshes "<obj>_snow", which follow
the object, its armature and its modifiers' vertex groups. base = z of the feet (default: lowest point). Far men: caps=False, or cell=.015. Two men may not share mesh data if they stand differently.
Snow 0..1 (.5 = an hour in the snowfall), frost 0..1, mud 0..1. Returns the list of cap objects."""
import bpy, os, sys, math
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import NT, new_mat
from ground import fbm

def snow_material():
    """white, soft, slightly see-through: caps, clods, drifts"""
    m, n = new_mat("WORLD_snowcap")
    if n is None: return m
    pos = n.node("ShaderNodeTexCoord").outputs["Object"]; n1 = n.noise(pos, 38., 4); n2 = n.noise(pos, 260., 3); v = n.node("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 420.})
    h = n.math('ADD', n.math('MULTIPLY', n1, .004), n.math('ADD', n.math('MULTIPLY', n2, .0016), n.math('MULTIPLY', v.outputs["Distance"], .0012)))
    p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": n.mix(n.map(n1, .3, .7), (.79, .80, .80), (.68, .705, .73)), "Roughness": .62, "IOR": 1.31, "Normal": n.node("ShaderNodeBump", {"Height": h, "Strength": .9, "Distance": 1.}).outputs[0], "Subsurface Weight": .6, "Subsurface Scale": .008}); p.inputs["Subsurface Radius"].default_value = (.9, 1., 1.25)
    n.node("ShaderNodeOutputMaterial", {"Surface": p.outputs[0]}); return m

def group():
    g = bpy.data.node_groups.get("WORLD_FROST")
    if g: return g
    g = bpy.data.node_groups.new("WORLD_FROST", "ShaderNodeTree"); I = g.interface; I.new_socket("Surface", in_out='INPUT', socket_type='NodeSocketShader')
    for k in ("Snow", "Frost", "Mud"): s = I.new_socket(k, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = .5
    I.new_socket("Surface", in_out='OUTPUT', socket_type='NodeSocketShader'); n = NT(g); gi = n.node("NodeGroupInput").outputs; go = n.node("NodeGroupOutput")
    geo = n.node("ShaderNodeNewGeometry"); pos = n.node("ShaderNodeTexCoord").outputs["Object"]; N = geo.outputs["Normal"]; nz = n.node("ShaderNodeSeparateXYZ", {0: N}).outputs[2]
    at = n.node("ShaderNodeAttribute", attribute_name="fr"); sky, hgt, ok = n.sep(at.outputs["Color"])[:3]; sky = n.fmix(ok, .75, sky); hgt = n.fmix(ok, 1., n.math('MULTIPLY', hgt, 2.5))       # metres over the feet; without the attribute: no mud
    big = n.noise(pos, 7., 3); mid = n.noise(pos, 34., 4); fine = n.noise(pos, 300., 3, .7)
    # --- mud: solid at the feet, torn upwards, single splashes to the thigh
    sp = n.node("ShaderNodeTexVoronoi", {"Vector": n.vmath('ADD', n.vmath('MULTIPLY', pos, (1, 1, .55)), n.vmath('SCALE', n.noise(pos, 60., 2, col=True), scale=.02)), "Scale": 46.}); r = n.sep(sp.outputs["Color"]); drop = n.math('MULTIPLY', n.math('LESS_THAN', sp.outputs["Distance"], n.math('MULTIPLY', r[0], .42)), n.math('LESS_THAN', r[1], n.map(hgt, .15, 1.15, .75, .0, False)))
    up = n.math('ADD', hgt, n.math('MULTIPLY', n.math('SUBTRACT', big, .5), .9)); coat = n.map(n.math('ADD', up, n.math('MULTIPLY', n.math('SUBTRACT', mid, .5), .5)), .16, .52, 1., 0.)
    mudm = n.math('MULTIPLY', n.math('MAXIMUM', n.math('MULTIPLY', coat, n.map(fine, .3, .6, .55, 1.)), drop), n.math('MULTIPLY', gi["Mud"], 1.6), clamp=True)
    mb = n.node("ShaderNodeBump", {"Height": n.math('ADD', n.math('MULTIPLY', mudm, .0025), n.math('MULTIPLY', fine, .0012)), "Strength": .8, "Distance": 1.}).outputs[0]
    ms = n.node("ShaderNodeBsdfPrincipled", {"Base Color": n.mix(n.map(mid, .35, .7), (.085, .064, .046), (.20, .165, .13)), "Roughness": n.map(big, .35, .65, .38, .8), "Normal": mb}).outputs[0]
    # --- rime: fine white needles, thicker on what faces up or into the wind, in patches
    wind = n.vmath('DOT_PRODUCT', N, (.25, -.85, .45)); rm = n.math('MULTIPLY', n.map(n.math('ADD', n.math('MULTIPLY', mid, .8), n.math('MULTIPLY', big, .7)), .62, .95), n.map(wind, -.5, .9, .12, 1.)); rm = n.math('MULTIPLY', rm, n.map(fine, .34, .64, .15, 1.)); rm = n.math('MULTIPLY', rm, n.math('MULTIPLY', gi["Frost"], 1.15), clamp=True)
    fs = n.node("ShaderNodeBsdfPrincipled", {"Base Color": (.66, .70, .74), "Roughness": .55, "IOR": 1.31, "Normal": n.node("ShaderNodeBump", {"Height": n.math('MULTIPLY', fine, .001), "Strength": .7, "Distance": 1.}).outputs[0]}).outputs[0]
    # --- snow: a broken layer on what looks at the sky, single flakes everywhere else
    lay = n.math('ADD', n.math('MULTIPLY', n.map(nz, .30, .95), 1.0), n.math('MULTIPLY', n.math('SUBTRACT', mid, .5), 1.1)); lay = n.math('ADD', lay, n.math('MULTIPLY', n.math('SUBTRACT', gi["Snow"], .5), 1.0)); lay = n.math('ADD', lay, n.math('MULTIPLY', n.math('SUBTRACT', n.map(n.math('ADD', n.math('MULTIPLY', n.noise(pos, 11., 3), .62), n.math('MULTIPLY', n.noise(pos, 27., 3), .38)), .38, .60), .62), 1.05));          # he moved, it slid off: patches, never a stripe on every plate
    lay = n.math('MULTIPLY', n.map(n.math('ADD', lay, n.math('MULTIPLY', n.math('SUBTRACT', fine, .5), .5)), .55, .85), n.map(sky, .2, .8))
    # single flakes: ragged, unequal, in loose families, half see-through at the rim (no dots)
    fam = n.map(n.math('ADD', n.math('MULTIPLY', n.noise(pos, 19., 3), .7), n.math('MULTIPLY', mid, .5)), .50, .74, .10, 1.); fl = None
    for sc, w in ((118., .60), (270., .62)):
        dv = n.vmath('SCALE', n.vmath('SUBTRACT', n.noise(pos, sc * 1.7, 4, .75, col=True), (.5, .5, .5)), scale=2.4 / sc); v = n.node("ShaderNodeTexVoronoi", {"Vector": n.vmath('ADD', pos, dv), "Scale": sc}); q = n.sep(v.outputs["Color"]); rad = n.math('MULTIPLY', n.math('POWER', q[0], 1.8), w)
        d = n.math('MULTIPLY', n.map(n.math('SUBTRACT', rad, v.outputs["Distance"]), .0, .16, 0., .92), n.math('LESS_THAN', q[1], n.math('MULTIPLY', n.math('MULTIPLY', n.map(nz, -.15, .85), n.fmix(.8, 1., sky)), n.math('MULTIPLY', fam, n.math('MULTIPLY', gi["Snow"], 1.1))))); fl = d if fl is None else n.math('MAXIMUM', fl, d)
    sm = n.math('MULTIPLY', n.math('MAXIMUM', lay, fl), n.math('MULTIPLY', gi["Snow"], 40.), clamp=True)
    sb = n.node("ShaderNodeBump", {"Height": n.math('ADD', n.math('MULTIPLY', sm, .0022), n.math('MULTIPLY', fine, .0014)), "Strength": .8, "Distance": 1.}).outputs[0]
    ss = n.node("ShaderNodeBsdfPrincipled", {"Base Color": n.mix(mid, (.80, .80, .80), (.68, .70, .73)), "Roughness": .6, "IOR": 1.31, "Normal": sb}).outputs[0]
    a = n.node("ShaderNodeMixShader", {0: rm, 1: gi["Surface"], 2: fs}).outputs[0]; a = n.node("ShaderNodeMixShader", {0: mudm, 1: a, 2: ms}).outputs[0]; a = n.node("ShaderNodeMixShader", {0: sm, 1: a, 2: ss}).outputs[0]; n.set(go.inputs[0], a); return g

def refresh():
    """film time: assets carry the group as it was when they were published -> give them all today's"""
    old = [g for g in bpy.data.node_groups if g.name.startswith("WORLD_FROST")]
    if not old: return
    for i, g in enumerate(old): g.name = f"_old_frost{i}"
    new = group(); [g.user_remap(new) for g in old]; print("FROST refreshed", len(old), flush=True)
def dress(mat, snow, frost, mud):
    nm = f"{mat.name[:46]}~s{round(snow*10)}f{round(frost*10)}m{round(mud*10)}"
    if "~s" in mat.name: return mat
    if nm in bpy.data.materials: return bpy.data.materials[nm]
    m = mat.copy(); m.name = nm; nt = m.node_tree; out = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output), None) or next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'), None)
    if not out or not out.inputs["Surface"].links: return mat
    src = out.inputs["Surface"].links[0].from_socket; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = group(); nt.links.new(src, g.inputs[0]); g.inputs["Snow"].default_value = snow; g.inputs["Frost"].default_value = frost; g.inputs["Mud"].default_value = mud; nt.links.new(g.outputs[0], out.inputs["Surface"]); return m

def crystals(S, objs, n=30, size=(.0012, .0032), up=.15, near=None, r=.12, seed=1, name="FROST_crystals"):
    """MACRO: n real snow crystals (grown clumps, not a texture) lying on the upward faces and in the hollows of objs. near = (x,y,z), r: only within r metres of it.  Follows the first object. For B1, B7, B8."""
    from world import NT; from snow import _cloud_mesh, _scatter
    objs = [o for o in (objs.all_objects if hasattr(objs, "all_objects") else objs) if o.type == 'MESH' and "_snow" not in o.name]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); g = np.random.default_rng(seed); C, N, A = [], [], []
    for o in objs:
        q = _tri(o, dg)
        if not q: continue
        v, t, _ = q; a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; m = np.cross(b - a, c - a); L = np.linalg.norm(m, axis=1) + 1e-15; w = g.random((len(t), 2)); f = w.sum(1) > 1; w[f] = 1 - w[f]; ctr = a + (b - a) * w[:, :1] + (c - a) * w[:, 1:]; ok = m[:, 2] / L > up
        if near is not None: ok &= np.linalg.norm(ctr - np.array(near), axis=1) < r
        C.append(ctr[ok]); N.append((m / L[:, None])[ok]); A.append((L * np.clip(m[:, 2] / L, 0, 1) ** 1.5)[ok])
    if not C or not sum(map(len, C)): return None
    C, N, A = map(np.concatenate, (C, N, A)); fam = np.exp(2.2 * fbm(C[:, 0] / .018 + C[:, 2] / .02, C[:, 1] / .018, 77, 2)); p = A * fam; i = g.choice(len(C), min(n, len(C)), replace=False, p=p / p.sum()); s = np.exp(g.uniform(np.log(size[0]), np.log(size[1]), len(i))); P3 = C[i] + N[i] * s[:, None] * .22
    lib = S.asset("publish/WORLD_FLAKES.blend", "WF_near"); k = g.integers(0, 6, len(i)); e = np.stack([np.arctan2(-N[i][:, 1], np.maximum(N[i][:, 2], .05)) + g.normal(0, .3, len(i)), np.arctan2(N[i][:, 0], np.maximum(N[i][:, 2], .05)) + g.normal(0, .3, len(i)), g.uniform(0, 6.28, len(i))], 1)
    o = bpy.data.objects.new(name, _cloud_mesh(name, P3, s=s, k=k, e=e)); S.scene.collection.objects.link(o); md = o.modifiers.new("gn", 'NODES'); md.node_group = _scatter(name, lib); o.parent = objs[0]; o.matrix_parent_inverse = objs[0].matrix_world.inverted(); return o
def _tri(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); n = len(me.vertices)
    if not n or not len(me.polygons): ev.to_mesh_clear(); return None
    v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); same = n == len(o.data.vertices); ev.to_mesh_clear()
    M = np.array(o.matrix_world, np.float32); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; return v, t.reshape(-1, 3), same

def apply(S, objs, snow=.5, frost=.5, mud=.5, caps=True, cell=.006, base=None, seed=0):
    objs = [o for o in (objs.all_objects if hasattr(objs, "all_objects") else objs) if o.type == 'MESH' and not o.hide_render and "_snow" not in o.name and len(o.data.polygons)]
    if not objs: return []
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = [(o, *g) for o in objs for g in [_tri(o, dg)] if g]
    lo = np.min([v.min(0) for _, v, _, _ in G], 0); hi = np.max([v.max(0) for _, v, _, _ in G], 0); base = lo[2] if base is None else base; span = max(hi[0] - lo[0], hi[1] - lo[1]); cell = max(cell, span / 900); lo2 = lo[:2] - 3 * cell; nx, ny = (int((hi[i] - lo2[i]) / cell) + 5 for i in (0, 1)); rng = np.random.default_rng(7 + seed)
    zt = np.full(nx * ny, -1e9, np.float32); ow = np.full(nx * ny, -1, np.int32); nzt = np.zeros(nx * ny, np.float32)
    for k, (o, v, t, _) in enumerate(G):           # what the sky sees: highest point per cell, whose it is, how flat
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(b - a, c - a); L = np.linalg.norm(n, axis=1) + 1e-12; ar = np.abs(n[:, 2]) / 2; cnt = np.clip(np.ceil(ar / cell ** 2 * 2.2), 1, 40000).astype(int)
        if cnt.sum() > 6e6: cnt = np.maximum(1, (cnt * (6e6 / cnt.sum())).astype(int))
        r = np.repeat(np.arange(len(t)), cnt); u = rng.random((len(r), 2)).astype(np.float32); f = u.sum(1) > 1; u[f] = 1 - u[f]; p = a[r] + (b[r] - a[r]) * u[:, :1] + (c[r] - a[r]) * u[:, 1:]
        i = ((p[:, 0] - lo2[0]) / cell).astype(int) * ny + ((p[:, 1] - lo2[1]) / cell).astype(int); od = np.argsort(p[:, 2], kind="stable"); i, z, q = i[od], p[od, 2], np.abs(n[:, 2] / L)[r][od]; best = np.full(nx * ny, -1e9, np.float32); bn = np.zeros(nx * ny, np.float32); best[i] = z; bn[i] = q; w = best > zt; zt[w] = best[w]; ow[w] = k; nzt[w] = bn[w]
    Z = zt.reshape(nx, ny)
    for o, v, t, same in G:
        if not same or o.data.get("fr_done") == o.name: continue
        if o.data.users > 1 and any(q is not o and q.data == o.data for q in objs): o.data = o.data.copy()
        i = np.clip(((v[:, 0] - lo2[0]) / cell).astype(int), 1, nx - 2); j = np.clip(((v[:, 1] - lo2[1]) / cell).astype(int), 1, ny - 2); sky = np.zeros(len(v), np.float32)
        for di, dj in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)): sky += (v[:, 2] > Z[np.clip(i + di, 0, nx - 1), np.clip(j + dj, 0, ny - 1)] - .012) / 5.
        A = np.ones((len(v), 4), np.float32); A[:, 0] = sky; A[:, 1] = np.clip((v[:, 2] - base) / 2.5, 0, 4); at = o.data.attributes.get("fr") or o.data.attributes.new("fr", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", A.ravel())
    for o in objs:
        for s in o.material_slots:
            if s.material and s.material.node_tree: s.material = dress(s.material, snow, frost, mud)
    if not caps or snow <= .02: return []
    OW = ow.reshape(nx, ny); ok = (OW >= 0) & (nzt.reshape(nx, ny) > .45); s = lambda a, di, dj: np.roll(np.roll(a, di, 0), dj, 1); st = np.zeros_like(Z)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): st = np.maximum(st, np.abs(Z - s(Z, *d)))
    X = lo2[0] + (np.arange(nx) + .5) * cell; Y = lo2[1] + (np.arange(ny) + .5) * cell; XX, YY = np.meshgrid(X, Y, indexing="ij"); no = fbm(XX / .075 + seed, YY / .075, 31, 3); n2 = fbm(XX / .022, YY / .022 + seed, 37, 2)
    ok &= (st < cell * 1.45) & (no + .35 * n2 > .62 - 1.35 * snow); ok[:2] = ok[-2:] = False; ok[:, :2] = ok[:, -2:] = False
    nb = lambda a: sum(s(a, *d).astype(int) for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)))
    for _ in range(2): ok = np.where(ok, nb(ok) >= 4, nb(ok) >= 6) & (OW >= 0) & (st < cell * 3)
    e = ok.copy(); r1 = max(1, int(round(.011 / cell)))          # narrow ledges (the edge of every armour plate) keep snow only here and there: no white stripes
    for _ in range(r1): e = e & s(e, 1, 0) & s(e, -1, 0) & s(e, 0, 1) & s(e, 0, -1)
    for _ in range(r1 + 1): e = e | s(e, 1, 0) | s(e, -1, 0) | s(e, 0, 1) | s(e, 0, -1)
    ok &= e | (fbm(XX / .055 + 9, YY / .055 + seed, 41, 2) > .16)
    R = max(2, int(round(.030 / cell))); D = np.zeros((nx, ny), np.float32); e = ok.copy()
    for _ in range(R): D += e; e = e & s(e, 1, 0) & s(e, -1, 0) & s(e, 0, 1) & s(e, 0, -1)
    ok &= True; T = (.006 + .026 * snow) * np.sqrt(np.clip(1 - (1 - D / R) ** 2, 0, 1)) * (.75 + .45 * no + .25 * n2); Zs = Z.copy()
    for _ in range(3): c = ok.astype(np.float32); w = c + sum(s(c, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))); Zs = np.where(ok, (Zs * c + sum(s(Zs * c, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1)))) / np.maximum(w, 1), Zs)
    top = np.where(D > 1, np.maximum(Zs, Z) + T, Z - .002); out = []; mat = snow_material(); f = ok[:-1, :-1] & ok[1:, :-1] & ok[1:, 1:] & ok[:-1, 1:]
    for k, (o, v, t, same) in enumerate(G):
        i, j = np.nonzero(f & (OW[:-1, :-1] == k))
        if len(i) < 14: continue
        q = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1); u, q = np.unique(q, return_inverse=True); q = q.reshape(-1, 4); V = np.stack([XX.ravel()[u], YY.ravel()[u], top.ravel()[u]], 1)
        e = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1); e, ec = np.unique(e, axis=0, return_counts=True); be = e[ec == 1]; bv = np.unique(be); dg_ = np.zeros(len(V)); np.add.at(dg_, be.ravel(), 1)
        for _ in range(5): sm_ = np.zeros_like(V); np.add.at(sm_, be[:, 0], V[be[:, 1]]); np.add.at(sm_, be[:, 1], V[be[:, 0]]); V[bv] = .45 * V[bv] + .55 * sm_[bv] / dg_[bv, None]          # round the cut edge: no stair steps of the grid
        al = np.zeros((len(V), 3)); an = np.zeros(len(V))
        for a_, b_ in ((0, 1), (1, 0)): np.add.at(al, e[:, a_], V[e[:, b_]]); np.add.at(an, e[:, a_], 1)
        inn = np.setdiff1d(np.arange(len(V)), bv); V[inn] = .6 * V[inn] + .4 * al[inn] / an[inn, None]
        me = bpy.data.meshes.new(o.name[:50] + "_snow"); inv = np.array(o.matrix_world.inverted(), np.float64); rest = not any(m.type == 'ARMATURE' for m in o.modifiers); me.from_pydata((V @ inv[:3, :3].T + inv[:3, 3]).tolist(), [], q.tolist()); me.shade_smooth(); me.materials.append(mat); c = bpy.data.objects.new(me.name, me); (o.users_collection[0] if o.users_collection else bpy.context.scene.collection).objects.link(c); c.parent = o; c.matrix_parent_inverse = Matrix(); c["frost_cap"] = 1; out.append(c)
        if not rest and S is not None and hasattr(S, "warn"): S.warn(f"frost: {o.name} is bent by an armature, its snow cap follows the object only (apply frost to baked meshes)")
    print(f"FROST {len(objs)} objects, cell {cell*1000:.0f} mm, {len(out)} caps, {sum(len(c.data.polygons) for c in out)} faces", flush=True); return out
