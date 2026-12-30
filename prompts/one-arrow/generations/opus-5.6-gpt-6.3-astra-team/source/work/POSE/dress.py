"""POSE: dressed soldiers. dress.py -- arm NAME..   (armour only: pose json + armour points for the cloth sim)     dress.py -- build NAME..  (publish/F_<NAME>.blend)
Dressing space: the man stands at the origin and faces +X (P0). NAME = member of core/fighters.json."""
import sys, os; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/POSE/cloth'); sys.path.insert(0, 'work/POSE')
from common import *; import numpy as np, copy, time, json
import samurai as SM, battle as BT, fighters as FT, look_soldier as LS, life as LF
P0 = SM.place_matrix(dict(place=(0, 0, 0)))
WIND = Vector((-.35, 1.5, 0))
def assemble(name, m, cloth, lib="publish"):
    s = reset(); w = m["side"]; V = LS.VAR[(w, m["var"])]; p = BT.P[m["pose"]]; c = append_collection("publish/BODY.blend", "BODY"); c.name = "F_" + name; rig = SM.fix_rig(c, "RIG_F_" + name)
    parts = ["KABUTO", "MASK", "CUIRASS", "SLEEVES", "LEGS", "HANDS"]
    for part in parts:
        mw = V.get("mask_from", w) if part == "MASK" else V.get("kabuto_from", w) if part == "KABUTO" else w
        q = "h" if (name.startswith("cross") and part != "LEGS") or (name in LS.CLOSE and part in ("KABUTO", "MASK")) else "n"; f = P("publish", f"F_lite_{part}_{mw}_{q}.blend"); SM.take(f if os.path.exists(f) else P("publish", f"F_lite_{part}_{mw}_n.blend"), f"{part}_{mw}", part, c)
    n0 = set(c.objects); SM.take(P("publish", "KATANA_LITE.blend"), f"KATANA_{w}", "KATANA", c); SM.take(P("publish", "KATANA_LITE.blend"), f"SAYA_{w}", "KATANA", c, "saya")
    if p.get("weapon") != "katana":            # long weapon or empty hands: the sword stays in its scabbard
        for o in set(c.objects) - n0: o["bone"] = "saya"
    LS.select(c, V, name)                       # what this man does not own
    LS.weapon(c, p.get("weapon"), V, name)
    for o in list(c.objects):
        if o.get("hand") == "SAYA_L": bpy.data.objects.remove(o); continue
        if o.get("hand") == "L" and p.get("openL"): bpy.data.objects.remove(o); continue
        if o != rig and (o.parent is None or o.parent.type == 'ARMATURE') and not o.name.startswith("BODY_"): SM.attach(o, rig)
    if p.get("openL"): LS.open_left(c, rig, p["openL"])
    rep = []; D = SM.solve(p, rep); rig.matrix_world = P0; SM.apply(rig, D); print(name, *rep, sep=" | ")
    if cloth:
        import build as CB, mats as CM
        cc, obs = CB.build("F_" + name, V.get("cloth", "A"), M=LS.cloth_mats(CM, V, name)); relative(obs)
        for o in obs: c.objects.link(o); o["part"] = "CLOTH"
        bpy.data.collections.remove(cc); SM.under_robe(c, rig)
    SM.chin_cord(c, D); SM.hang(c, rig, D, p); SM.settle(c, rig, "CLASH"); 
    if cloth: SM.trim_under(c)
    import skirt; skirt.settle(c, back=6., report=False)
    return c, rig, D, p, V
def info(name, m, D, p):
    d = dict(np.load(P("work/POSE/cloth/data/body.npz"))); bn = [str(b) for b in d["bones"]]; J = {b: [list(r) for r in P0 @ D[b] @ Matrix(d["M"][i].tolist())] for i, b in enumerate(bn) if b in D}
    J["saya"] = [list(r) for r in P0 @ D["saya"]]; v = p.get("vel", {}).get("pelvis", (.5, 0, 0)); TR = LF.track(p, .01); trk = dict(tau=[t for t, _ in TR], bones={b: [[list(r) for r in P0 @ d_[b] @ Matrix(d["M"][i].tolist())] for _, d_ in TR] for i, b in enumerate(bn) if b in D}); h = (m["M"] @ SM.place_matrix(p) @ P0.inverted()).to_3x3().inverted() @ WIND
    json.dump(dict(bones=J, vel=[float(v[0]), float(v[1]), float(v[2]) * .7], wind=[float(x) for x in h], mode="CLASH", track=trk, tail=name in ("cross1", "charge1", "cut2")), open(P(f"work/POSE/cloth/data/pose_F_{name}.json"), "w"))
def arm_points(key, c):
    """armour in dressing space for the cloth sim"""
    vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); V, N = [], []
    for o in c.all_objects:
        if o.type != 'MESH' or not any(x in o.name for x in ("kusazuri", "haidate", "suneate", "_sash", "_do")) or "lacing" in o.name or "CLOTH" in o.name: continue
        a, _ = SM._wm(o, dg); k = max(1, len(a) // 16000); V.append(a[::k]); N += [o.name] * len(a[::k])
    np.savez(P(f"work/POSE/cloth/data/armp_{key}.npz"), v=np.concatenate(V).astype(np.float32), n=np.array(N))
def weights(ms, t):
    """values of the key blocks at t milliseconds (straight lines between the keys); block 0 is the reference"""
    t = min(ms[-1], max(ms[0], t)); i = min(len(ms) - 2, max(0, int(np.searchsorted(ms, t, side='right')) - 1)); u = (t - ms[i]) / (ms[i + 1] - ms[i]); w = [0.] * len(ms); w[i] = 1 - u; w[i + 1] = u; return w
def relative(obs):
    """absolute keys crash Blender now and then (key_evaluate_absolute): the same motion with ordinary relative keys"""
    for o in obs:
        K = getattr(o.data, 'shape_keys', None)
        if not K or K.use_relative or 'keys_ms' not in o.data: continue
        K.use_relative = True; w = weights(list(o.data['keys_ms']), 0.)
        for k, b in enumerate(K.key_blocks): b.relative_key = K.key_blocks[0]; b.slider_min = 0.; b.slider_max = 1.; b.value = w[k] if k else 0.
def keyed(c, rig, D0, p, name, SW):
    ro = next((o for o in c.all_objects if o.get("cloth_rig")), None); pr = bpy.context.preferences.edit; old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'LINEAR'; rel = {}
    if ro:
        for pb in ro.pose.bones: r = pb.bone.matrix_local; rel[pb.name] = (r.inverted() @ P0, D0[pb.name].inverted() @ P0.inverted() @ r); pb.rotation_mode = 'QUATERNION'
    sk = [o for o in c.all_objects if o.get("part") == "CLOTH" and getattr(o.data, "shape_keys", None) and "keys_ms" in o.data]
    if ro: bpy.context.view_layer.update(); [LF.residual(o, p, D0, P0) for o in sk]
    if 'clash' in p: [LF.flex(o, lambda f: FT.clock(f, name), p['clash']) for o in c.objects if o.get('part') == 'ARM']
    for f in sorted(set(FT.FKEYS) | set(range(328, 400) if 'clash' in p else ())):
        t = FT.clock(f, name); D = SM.solve(BT.moved(p, t)); SM.apply(rig, D, f); LF.key_swing(rig, SW, t, f)
        if ro:
            for pb in ro.pose.bones: a, b = rel[pb.name]; l, q, _ = (a @ D[pb.name] @ b).decompose(); pb.location = l; pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
        for o in sk:
            K = o.data.shape_keys; w = weights(list(o.data["keys_ms"]), t * 1000); [(setattr(b, 'value', w[k]), b.keyframe_insert("value", frame=f)) for k, b in enumerate(K.key_blocks) if k]
    pr.keyframe_new_interpolation_type = old
def rel_libs():
    for l in bpy.data.libraries:
        try: l.filepath = "//" + os.path.basename(l.filepath) if os.path.normcase(os.path.dirname(bpy.path.abspath(l.filepath))) == os.path.normcase(P("publish")) else l.filepath
        except Exception as e: print("POSE lib", e)
if __name__ == "__main__":
    a = args(); mode = a[0]; allm = FT.men()
    for name in (a[1:] or list(allm)):
        t0 = time.time(); m = allm[name]; c, rig, D, p, V = assemble(name, m, mode == "build")
        if mode == "arm": info(name, m, D, p); arm_points("F_" + name, c); print("ARM", name, "%.0fs" % (time.time() - t0)); continue
        SM.cloth_rig(c, None, rig, D, P0); SM.body(m["side"], c, rig, None); LS.colours(c, V, name); c["pose"] = m["pose"]; c["var"] = m["var"]; rig["who"] = m["side"]
        LS.extras(c, rig, D, V, name, P0)
        for o in c.objects:                    # the visor gets a dusting only
            if '_visor' in o.name:
                for sl in o.material_slots:
                    if sl.material: k_ = sl.material.name + '_vis'; sl.link = 'OBJECT'; sl.material = bpy.data.materials.get(k_) or (lambda q: (setattr(q, 'name', k_), q)[1])(sl.material.copy())
        SW = LF.swing_bones(c, rig, D, p)
        import compact as CP; CP.compact(c, rig, D, P0, name, 1500000 if name.startswith('cross') else 420000, mail=name.startswith('cross'))
        CP.frosted(c, rig, D, P0, *(FT.BT.P[m['pose']].get('wear') and (.72, .5, .7)) or V.get('frost', (.34, .32, .55)))
        for q in bpy.data.materials:
            if '_vis~' in q.name and q.node_tree:
                for nd in q.node_tree.nodes:
                    if nd.type == 'GROUP' and 'Snow' in nd.inputs: nd.inputs['Snow'].default_value = .10
            if ('_soot~' in q.name or '_skin' in q.name.lower() or '_eye' in q.name.lower()) and q.node_tree:      # living skin melts it
                for nd in q.node_tree.nodes:
                    if nd.type == 'GROUP' and 'Snow' in nd.inputs: nd.inputs['Snow'].default_value = 0.; nd.inputs['Frost'].default_value = .06; nd.inputs['Mud'].default_value = .25; print('MELT', q.name)
        CP.slim(c, name); keyed(c, rig, D, p, name, SW); bpy.context.scene.frame_set(385); bpy.data.orphans_purge(do_recursive=True); SM.share_images(); rel_libs(); publish("F_" + name); print("DRESSED", name, "%.0fs" % (time.time() - t0))
