"""q.py scene -- --python work/ASM/t_mem.py -- FRAME only=POSE : where does the memory of a film scene go (no GPU, no render)? images, meshes, evaluated meshes, commit after each step"""
import sys, os, time; sys.path.insert(0, "core"); import bpy, film
from collections import defaultdict
A = sys.argv[sys.argv.index("--") + 1:]; F = int(A[0]); only = next((x[5:].split(",") for x in A if x.startswith("only=")), None); c0 = film.commit_now(); S = film.build([F], None, {}, only, ()); s = S.scene; c1 = film.commit_now()
s.frame_set(F); dg = bpy.context.evaluated_depsgraph_get(); c2 = film.commit_now(); seen = {}; n = 0; mv = 0
for i in dg.object_instances:
    o = i.object
    if o.type != 'MESH': continue
    n += 1; seen.setdefault(o.data.name_full + str(o.data.as_pointer()), (len(o.data.polygons), len(o.data.vertices), o.name))
print(f"MEM empty {c0:.1f} | built {c1:.1f} | evaluated {c2:.1f} GB | {n} instances of {len(seen)} meshes, {sum(v[0] for v in seen.values())/1e6:.2f} M faces")
for k in sorted(seen.values(), reverse=True)[:8]: print("   mesh %.2f Mf %s" % (k[0] / 1e6, k[2]))
used = set()
def walk(nt):
    for q in nt.nodes:
        if getattr(q, "image", None): used.add(q.image)
        if getattr(q, "node_tree", None): walk(q.node_tree)
for m in bpy.data.materials:
    if m.users and m.node_tree: walk(m.node_tree)
R = []
for im in used:
    w, h = im.size; ch = 1 if im.channels == 1 else 4; b = 2 if im.is_float else 1; R.append((w * h * ch * b * 1.33 / 2**30, im.name_full, w, h, im.colorspace_settings.name))
print(f"IMAGES {len(R)} used, {sum(r[0] for r in R):.2f} GB on the GPU (and once more in RAM while loading)")
for r in sorted(R, reverse=True)[:12]: print("   %.3f GB %s %dx%d %s" % r)
print("commit after image sizes", round(film.commit_now(), 1), "GB")
if "render" in A:
    import threading; top = [0]; run = [1]
    def w():
        while run[0]: top[0] = max(top[0], film.commit_now()); time.sleep(.2)
    threading.Thread(target=w, daemon=True).start(); film.settings(S, 4, .25, final=True); film.still_blur(S); import lod; lod.join_instances(list(s.objects)); lod.fit(S, list(s.objects), 1.); film.fmt(s, "png"); s.render.filepath = film.P("work/ASM/fin/mem.png"); print("commit before render", round(film.commit_now(), 1), flush=True)
    for g in (F, F + 1): top[0] = 0; s.frame_set(g); bpy.ops.render.render(write_still=True); print(f"RENDERED f{g}: peak {top[0]:.1f} GB, after {film.commit_now():.1f} GB", flush=True)
