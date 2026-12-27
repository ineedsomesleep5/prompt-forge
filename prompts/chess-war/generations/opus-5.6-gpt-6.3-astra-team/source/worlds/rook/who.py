"""which object covers a pixel: b.sh worlds/rook/who.py frame,x,y [frame,x,y ...] (pixels of 1080x1350)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]; os.environ["RK_INRUN"] = "1"; av = sys.argv[sys.argv.index("--")+1:]
import ramgate; ramgate.enter()
import bpy, runpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.argv = ["build_dev.py", "--world", "x"]; runpy.run_path(os.path.join(HERE, "build_dev.py"), run_name="__main__"); s = bpy.context.scene; cam = s.camera
for a in av:
    f, x, y = (int(v) for v in a.split(",")); s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ce = cam.evaluated_get(dg); M = ce.matrix_world; w = 36/ce.data.lens; d = (M.to_3x3()@Vector(((x/1080-.5)*w*.8, (.5-y/1350)*w, -1))).normalized(); o = M.translation.copy(); hits = []
    for i in dg.object_instances:
        ob = i.object
        if ob.type != "MESH" or not ob.data.polygons or not i.show_self or ob.name.startswith("RK_sand"): continue
        Mi = i.matrix_world.copy()
        if abs(Mi.determinant()) < 1e-12: continue
        inv = Mi.inverted(); lo = inv@o; ld = (inv.to_3x3()@d)
        ok, loc, n, k = ob.ray_cast(lo, ld.normalized()) if ob.data.polygons else (False, 0, 0, 0)
        if ok: hits.append(((Mi@loc-o).length, ob.name, tuple(round(v, 2) for v in Mi.to_scale()), tuple(round(v*Mi.to_scale()[0], 1) for v in ob.dimensions) if i.is_instance else tuple(round(v, 1) for v in ob.dimensions), ob.data.materials[ob.data.polygons[k].material_index].name if ob.data.materials else ""))
    hits.sort(); print("WHO", a, "lens %.1f" % ce.data.lens, *hits[:4], sep="\n   ", flush=True)
