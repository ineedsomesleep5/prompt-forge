import sys, time
from pathlib import Path
import bpy, numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
sys.argv = sys.argv[:1] + ["--"]
import master, freefall_common as fc
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
fc.setup_render(sc, 6, (480, 270), True); master.assemble(sc); sc.render.filepath = str(H / "_prof.exr")
for k in range(2):
    print("=====FRAME", k, flush=True); sc.frame_set(250 + k); bpy.ops.render.render(write_still=True)
