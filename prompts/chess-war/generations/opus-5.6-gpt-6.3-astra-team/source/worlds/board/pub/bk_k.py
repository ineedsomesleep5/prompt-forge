"""the cloud squares of the opening from frame 20 on: no hard lumps under the puffs, a soft misty ground, more puffs along the gold edge. frames 1-19 stay as they are (loop with the king)"""
from bk_scene import *
import bk_soft as S
A0 = 20
def floor():
    m, n = army._begin("BD_kfloor"); P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; a = n.add(n.mul(n.noise(P, .42, 4., .6), .7), n.mul(n.noise(P, 1.9, 4., .62), .3)); army._end(n, n("ShaderNodeEmission", Color=n.mix(n.mr(a, .36, .64), (.33, .31, .35), (.64, .58, .57)), Strength=1.)); return m
def run(T):
    g = np.random.default_rng(777); fm = floor()
    for q, o in list(T["slabs"].items()):
        if code(q) != "K": continue
        me = o.data.copy(); me.name = "BD_kslab_"+q; nv, nf = len(me.vertices), len(me.polygons); co = np.empty(nv*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); mi = np.empty(nf, np.int32); me.polygons.foreach_get("material_index", mi); lt = np.empty(nf, np.int32); me.polygons.foreach_get("loop_total", lt); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); k = [m.name for m in me.materials].index("BD_cloud")
        w = np.zeros(nv, bool); w[li[np.repeat(mi, lt) == k]] = True; lump = w & (co[:, 2] > -.545); base = w & (np.abs(co[:, 2]+.55) < .004); st = np.concatenate([[0], np.cumsum(lt)[:-1]]); flat = np.logical_and.reduceat(base[li], st) & (mi == k)
        co[lump, 2] = -.95; co[base, 2] = -.30; me.vertices.foreach_set("co", co.ravel()); me.materials.append(fm); mi[flat] = len(me.materials)-1; me.polygons.foreach_set("material_index", mi); me.update(); print("KSQUARE", q, var(q), "lumps", int(lump.sum()), "floor", int(flat.sum()), flush=True)
        o2 = o.copy(); o2.name = "BD_kslab_"+q; o2.data = me
        for c in o.users_collection: c.objects.link(o2)
        if o.animation_data and o.animation_data.action:
            a = o.animation_data.action.copy(); o2.animation_data.action = a
            if getattr(o2.animation_data, "action_slot", 1) is None: o2.animation_data.action_slot = a.slots[0]
        hide(o, [(-3, A0-1)], -3, 155); hide(o2, [(A0, 155)], -3, 155)
        n = 150; t = g.uniform(-4.95, 4.95, n); e = 4.95-g.random(n)**1.4*1.1; sd = g.integers(4, size=n); x = np.choose(sd, [t, t, e, -e]); y = np.choose(sd, [e, -e, t, t]); z = g.uniform(-.25, .22, n); s_ = g.uniform(1.3, 2.2, n)
        m_ = 90; fx, fy = g.uniform(-4.2, 4.2, (2, 4*m_)); f = np.hypot(fx, fy) > (L.FOOTS[var(q)]+.7 if var(q) != "p" else 0.); fx, fy = fx[f][:m_], fy[f][:m_]; x, y, z, s_ = np.concatenate([x, fx]), np.concatenate([y, fy]), np.concatenate([z, g.uniform(-.25, .15, len(fx))]), np.concatenate([s_, g.uniform(2., 3.2, len(fx))]); n = len(x)
        P = sq(q)+np.stack([x, y, z], -1); a = np.arctan2(y, x); v = np.stack([-np.sin(a), np.cos(a), 0*a], -1)*.004; life = np.full(n, 4000.); P0, born = S.still(P, v, g.uniform(.10, .42, n), life, .0004)
        S.add(T, "BD_krim_"+q, P0, v, born, life, s_*.55, s_*1.35, "snow", [(A0, 155)], own_clock=lambda f: f, day=True, albedo=(.93, .90, .90), density=.80, drag=.0004, seed=ord(q[0])*5+int(q[1]), near=.6)
        nt = bpy.data.objects["BD_krim_"+q+"_card"].data.materials[0].node_tree; mx = next(k for k in nt.nodes if k.type == "OUTPUT_MATERIAL").inputs[0].links[0].from_node; src = mx.inputs[0].links[0].from_socket; vn = nt.nodes.new("ShaderNodeValue"); vn.name = "grow"; mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(src, mu.inputs[0]); nt.links.new(vn.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0])
        for f, x_ in ((A0-1, 0.), (A0+9, 1.)): vn.outputs[0].default_value = x_; vn.outputs[0].keyframe_insert("default_value", frame=f)
        for nm in ("BD_weather_"+q, "BD_krim_"+q):                                  # the cloud rides on its square when the ground heaves
            c = bpy.data.objects[nm].constraints.new("COPY_LOCATION"); c.target = o; c.use_x = c.use_y = False; c.use_z = True
