import bpy, sys, os, mathutils
sys.path[:0] = [r"{{FOLDER}}\shared"]
try:
    import ramgate; ramgate.enter()
except Exception as e: print("ramgate", e)
bpy.ops.wm.open_mainfile(filepath=r"{{FOLDER}}\worlds\pawn\pawn_dev.blend"); s = bpy.context.scene
for f, pts in ((341, [(835, 92), (820, 70), (850, 110), (800, 95), (978, 38), (905, 60), (150, 940), (152, 612), (462, 428)]),):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera.evaluated_get(dg); fr = cam.data.view_frame(scene=s); M = cam.matrix_world; tr, br, bl, tl = fr
    for x, y in pts:
        u, v = x/1080, y/1350; p = tl.lerp(tr, u).lerp(bl.lerp(br, u), v); o = M.translation; d = ((M @ p)-o).normalized(); st = o
        for k in range(3):
            hit, loc, nor, idx, ob, mt = s.ray_cast(dg, st, d)
            if not hit: break
            print("PROBE", f, (x, y), k, ob.name, ob.data.name, "faces", len(ob.data.polygons), "dist %.2f" % (loc-o).length, "scale %.3f" % mt.to_scale()[0], [m.name for m in ob.data.materials if m][:3]); st = loc+d*.01
