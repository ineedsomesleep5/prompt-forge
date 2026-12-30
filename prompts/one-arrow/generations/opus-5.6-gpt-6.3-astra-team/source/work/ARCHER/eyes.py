import sys; sys.path.insert(0, 'core'); from common import *
import film, cam, numpy as np
S = film.build([64], None, {}, ['B1'], []); s = S.scene; s.frame_set(64); dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.get('part') == 'MASK' and '_eye' in o.name:
        e = o.evaluated_get(dg); me = e.data; w = np.array([e.matrix_world @ v.co for v in me.vertices]); print('EYE', o.name, len(w), w.min(0).round(4), w.max(0).round(4), [m.name for m in me.materials], [c.name for c in o.users_collection])
        for m in me.materials:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b: print('   MAT', m.name, 'rough', round(b.inputs['Roughness'].default_value, 3), b.inputs['Roughness'].is_linked, 'coat', b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value, 'ior', b.inputs['IOR'].default_value, 'trans', b.inputs['Transmission Weight'].default_value, 'base', [round(x, 3) for x in b.inputs['Base Color'].default_value], b.inputs['Base Color'].is_linked)
        # what fraction of the front of the ball the lens sees, and which normals
        for f in (34, 64, 90):
            s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); C = np.array(cam.at(f)['loc']); e = o.evaluated_get(dg); me = e.data; M = e.matrix_world; hit = []
            for p in list(me.polygons)[::max(1, len(me.polygons) // 1500)]:
                c = M @ p.center; n = (M.to_3x3() @ p.normal).normalized(); d = (Vector(C) - c).normalized()
                if n.dot(d) < .1: continue
                h = s.ray_cast(dg, Vector(C), -d); t = h[1]; q = Vector(C); k = 0
                while h[0] and h[4].name.startswith(('ARCHER_', 'BOW', 'WORLD')) and k < 30: q = h[1] - d * .0005; h = s.ray_cast(dg, q, -d); k += 1
                if h[0] and h[4].name == o.name and (h[1] - c).length < .002: hit.append(tuple(2 * n.dot(d) * n - d))
            if hit: H = np.array(hit); print('   f', f, 'seen', len(hit), 'mirror dir mean', H.mean(0).round(2), 'x', H[:, 0].min().round(2), H[:, 0].max().round(2), 'y', H[:, 1].min().round(2), H[:, 1].max().round(2), 'z', H[:, 2].min().round(2), H[:, 2].max().round(2))
            else: print('   f', f, 'not seen')
