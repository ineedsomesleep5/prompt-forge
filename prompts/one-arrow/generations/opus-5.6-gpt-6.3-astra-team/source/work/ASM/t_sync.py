"""Where do the ~0.5 ms per instance go? Same fighter: as published (13.7 k instances) against joined. Warm sync at 1 sample, 320x180."""
import sys, time; sys.path.insert(0, 'core'); from common import *; import lod
reset(); s = gpu(); c = append_collection("publish/SAM_A_CLASH.blend", "SAM_A_CLASH"); night_studio(); cam = camera((0, -4, 1.4), (-.5, 0, 1), 40); setup_render(w=320, h=180, spp=1, denoise=False); s.cycles.use_adaptive_sampling = False; s.render.use_persistent_data = True
for f in (1, 100): cam.location.x = f * .01; cam.keyframe_insert("location", frame=f)
mode = args()[0]; e = bpy.data.objects.new('E', None); s.collection.objects.link(e)
if mode == 'move':
    for o in c.all_objects:
        if o.parent is None: o.parent = e
    for f in (1, 100): e.location.x = f * .01; e.keyframe_insert('location', frame=f)
def run(tag):
    s.render.use_motion_blur = True; R = []
    for f in (2, 3, 4): t = time.perf_counter(); s.frame_set(f); bpy.ops.render.render(); R.append(time.perf_counter() - t)
    s.render.use_motion_blur = False; Q = []
    for f in (5, 6): t = time.perf_counter(); s.frame_set(f); bpy.ops.render.render(); Q.append(time.perf_counter() - t)
    print(f"SYNC {tag}: cold {R[0]:.2f}  warm {R[2]:.2f}  without motion blur {Q[1]:.2f}", flush=True)
run("published"); lod.join_instances(list(s.objects)); run("join_instances"); t = time.time(); o = lod.realize(c, "A_one"); print("realize", round(time.time() - t, 1)); s.collection.children.unlink(c); o.parent = e; run("one mesh")
