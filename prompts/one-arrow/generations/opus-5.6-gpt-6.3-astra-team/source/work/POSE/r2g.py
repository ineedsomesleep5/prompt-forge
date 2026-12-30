import json,os
def ed(f,L):
    s=open(f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w',encoding='utf8',newline='\n').write(s)
s=open('core/battle.py',encoding='utf8').read(); i=s.index('# ---- 13 hit and reeling'); j=s.index('# ---- 14 fallen')
s=s[:i]+'''# ---- 13 reels back from the raised blade: bent over backwards, front foot off the ground, forearm before his face, the spear falls back over his shoulder; his eyes follow the arrow
P["STAGGER"] = dict(pelvis=(-.16, 0, .76), pelvis_r=(-14, -20, -5), spine=(-4, -11, -3), chest=(-6, -11, -4), head=(30, 4, 8),
    footR=(.44, -.14, -8, -32), liftR=.22, footL=(-.34, .16, 30, 8), kneeR=(1, -.1, .5), kneeL=(1, .5, 0),
    sword=dict(p=(.14, -.44, 1.24), d=(-.42, -.20, .89), e=(.85, -.2, .40)), grip_turn=dict(R=(0, .055), L=(0, 0.)), holdL=fist((.30, .12, 1.60), (.05, -.45, .89), (.94, .25, .05), "L"), hands="grip", elbowR=(-.5, -.6, -1), elbowL=(.3, .9, -.7), weapon="yari", openL=1,
    vel=dict(pelvis=(-1.8, 0, -.7), pelvis_r=(0, -70, -10), chest=(-40, -120, -10), head=(-330, 30, 0), footR=(-.5, 0, 0, -90), liftR=1.1, sword=dict(p=(-1.9, -.1, -.2), rot=(0, 1, 0, -190)), holdL=(-1.5, 0, .4)))
'''+s[j:]; open('core/battle.py','w',encoding='utf8',newline='\n').write(s)
d=json.load(open('core/battle_tuned.json')); d.pop('STAGGER',None); json.dump(d,open('core/battle_tuned.json','w'),indent=1)
f='core/fighters.json'; d=json.load(open(f)); d['groups']['G8']['members']['stagger1'][5]=98; json.dump(d,open(f+'.tmp','w')); os.replace(f+'.tmp',f)
ed('work/POSE/look_soldier.py',[('crest="plank"','crest="plate"'),
 ('if kind not in ("blades", "plank") else (.10, .085, .07), .48, 1)','if kind not in ("blades", "plate") else (.050, .041, .033), .48 if kind != "plate" else .56, 1)'),
 ('    elif kind == "plank": out =','    elif kind == "plate": out = [(-.017, 0), (.017, 0), (.030, .010), (.038, .026), (.036, .046), (.030, .050), (.021, .038), (.010, .042), (0, .055), (-.010, .042), (-.021, .038), (-.030, .050), (-.036, .046), (-.038, .026), (-.030, .010)]      # low, wide, notched iron plate, black with age\n    elif kind == "plank": out ='),
 ('Vector((x, s + z * -.10, z))','Vector((x + (.0025 * math.sin(z * 90) if kind == "plate" else 0), s + z * (-.10 if kind != "plate" else .16) + (x * x * 5. if kind == "plate" else 0), z))'),
 ('    WR.hood(c, rig)\n','    WR.hood(c, rig); WR.fill(c, rig)\n')])
ed('work/POSE/wear.py',[('def soot(c,','''def fill(c, rig):
    """dark quilted under-coat between body and cuirass: nobody looks through an armhole into an empty shell. It swells out to 7 mm behind the plates, 14 mm where there are none"""
    import bmesh
    with bpy.data.libraries.load(SM.P("publish", "BODY.blend"), link=False) as (s, d): d.objects = ["BODY_mesh"]
    b = d.objects[0]; gi = {g.index for g in b.vertex_groups if g.name in ("chest", "spine", "clav.L", "clav.R")}; ga = {g.index for g in b.vertex_groups if g.name.startswith(("upperarm", "forearm"))}; names = [g.name for g in b.vertex_groups]; me = b.data.copy(); W = b.matrix_world.copy(); o = bpy.data.objects.new("POSE_fill", me)
    ok = {v.index for v in me.vertices if sum(g.weight for g in v.groups if g.group in gi) > .55 * max(1e-6, sum(g.weight for g in v.groups)) and sum(g.weight for g in v.groups if g.group in ga) < .25 and 1.0 < (W @ v.co).z < 1.452}
    for n in names: o.vertex_groups.new(name=n)
    bpy.data.objects.remove(b); bm = bmesh.new(); bm.from_mesh(me); bm.transform(W); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ok], context='VERTS'); bm.normal_update(); bm.to_mesh(me); me.update(); c.objects.link(o); o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = Matrix.Identity(4); m = o.modifiers.new("RIG", 'ARMATURE'); m.object = rig
    vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); pl = [q for q in c.all_objects if q.type == 'MESH' and not q.hide_render and q.name.startswith("CUI_") and not any(k in q.name for k in ("kusazuri", "lacing", "sash", "agemaki", "cord"))]; T = SM._bvh(pl, dg); e = o.evaluated_get(dg); em = e.data; X = o.matrix_world; R = X.to_3x3(); n = len(me.vertices); off = np.full(n, .014)
    if T is not None:
        for i, v in enumerate(em.vertices):
            p, nn = X @ v.co, (R @ v.normal).normalized(); h = T.ray_cast(p - nn * .035, nn, .115)
            if h[0] is not None: off[i] = min(.022, max(-.026, h[3] - .035 - .007))
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    for _ in range(10):
        lo = off.copy(); np.minimum.at(lo, E[:, 0], off[E[:, 1]]); np.minimum.at(lo, E[:, 1], off[E[:, 0]]); s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, E[:, 0], off[E[:, 1]]); np.add.at(s_, E[:, 1], off[E[:, 0]]); np.add.at(k_, E.ravel(), 1); off = np.minimum(off, .5 * off + .5 * s_ / np.maximum(k_, 1))
    from mathutils import noise as nz
    for v, q in zip(bm.verts, off): v.co += v.normal * (q - .0025 * abs(nz.noise(Vector((v.co.x * 14, v.co.y * 14, v.co.z * 46)))))
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(SM.mat("POSE_hoodcloth", (.016, .014, .013), .92)); me.shade_smooth(); o["part"] = "HOOD"; print("FILL", n, "verts, behind", len(pl), "plates, offset mm", (np.percentile(off, [5, 50, 95]) * 1000).round(1)); return o
def soot(c,''')])
