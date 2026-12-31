"""O3 (inside Blender): solid cuts with curved, rippled glass fractures."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector


def mesh_ob(name, v, f, smooth=False, mats=()):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [list(map(int, q)) for q in f]); me.update()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.solver = "EXACT"; m.object = cut; m.use_self = False
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.remove(m)
    o = bpy.data.objects.new(ob.name + op[0], me); bpy.context.scene.collection.objects.link(o); return o


def wave_sphere(centre, rad, start, amp, wave, rng, sub=5, hack=.35):
    """Ball whose skin carries the rings of a conchoidal fracture spreading from `start`."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); D = np.array([x.co for x in bm.verts]); D /= np.linalg.norm(D, axis=1)[:, None]
    s = np.asarray(start) - centre; s = s / np.linalg.norm(s); d = np.arccos(np.clip(D @ s, -1, 1)) * rad                                  # distance along the skin
    t = np.cross(s, [.37, .81, .44]); t /= np.linalg.norm(t); b = np.cross(s, t); a = np.arctan2(D @ b, D @ t); ph = rng.uniform(0, 6.28, 3)
    wob = 1 + .13 * np.sin(2 * a + ph[0]) + .07 * np.sin(5 * a + ph[1]); w = wave * (.55 + .9 * d / (d + 4 * wave)); k = 2 * math.pi * d * wob / w
    h = amp * (np.abs(np.sin(k / 2)) ** 1.6 - .5) * np.exp(-d / (9 * wave)) + amp * hack * np.sin(17 * a + ph[2]) * np.clip(d / (6 * wave), 0, 1)
    P = np.asarray(centre) + D * (rad + h)[:, None]
    for x, p in zip(bm.verts, P): x.co = p
    me = bpy.data.meshes.new("cutter"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("cutter", me); bpy.context.scene.collection.objects.link(o); return o


def arrays(ob):
    me = ob.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); return v.reshape(-1, 3), [list(p.vertices) for p in me.polygons], [p.use_smooth for p in me.polygons]


def wipe(*obs):
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)


def chip(v, f, at, inward, size, depth, seed=3):
    """Bite out of an edge: at = point on the edge, inward = direction into the glass. Returns verts, faces, smooth flags."""
    rng = np.random.default_rng(seed); at, inward = np.asarray(at, float), np.asarray(inward, float); inward /= np.linalg.norm(inward)
    ob = mesh_ob("whole", v, f); rad = (size * size / 4 + depth * depth) / (2 * depth) * 1.0; c = at - inward * (rad - depth)
    cu = wave_sphere(c, rad, at + inward * depth * .2 + np.array([0, .001, .0006]), depth * .055, size * .16, rng, 6); r = boolean(ob, cu, "DIFFERENCE"); out = arrays(r); wipe(ob, cu, r); return out
