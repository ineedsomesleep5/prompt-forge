"""many pictures in ONE queue turn: -- world outdir [L] job job ...   L = rebuild the lands cache first.
job = frame[@res_pct[xSPP]][:x,y,z,tx,ty,tz,lens[,roll]]   e.g. 72@100x96   1@50x32:.2,-50,21,.4,-9,0,23     name of the picture = w_FRAME.png or w_FRAME_n.png for own cameras.  prints TIME per picture and memory"""
import os, sys, time, ctypes
k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
if os.path.exists(os.path.join(HERE, "kn.turn")) and not os.environ.get("KN_CHILD"):          # one turn, several fresh Blenders one after the other: the job in pano.on, then every job that lies in kn.go (waits 60 s for it at most)
    import subprocess, bpy; os.environ["KN_CHILD"] = "1"; t0 = time.time(); os.remove(os.path.join(HERE, "kn.turn")); go = os.path.join(HERE, "kn.go")
    while True:
        print("STAGE at %.0fs" % (time.time()-t0), flush=True); subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--threads", "8", "--python-exit-code", "1", "--python", os.path.join(HERE, "multi.py"), "--", *sys.argv[sys.argv.index("--")+1:]]); print("STAGE DONE at %.0fs" % (time.time()-t0), flush=True); w = time.time()
        while not os.path.exists(go) and time.time()-w < 60: time.sleep(1)
        if not os.path.exists(go) or time.time()-t0 > 1200: break
        q = open(go).read().strip(); os.remove(go)
        if q == "stop": break
        open(os.path.join(HERE, "pano.on"), "w").write(q)
    print("MULTI TURN DONE", flush=True); sys.stdout.flush(); os._exit(0)
import bpy, ramgate; ramgate.enter(); a = [x for x in sys.argv[sys.argv.index("--")+1:] if x != "--"]; W, out = a[0], a[1]; jobs = a[2:]; os.makedirs(out, exist_ok=True); t = time.time()
if os.path.exists(os.path.join(HERE, "pano.on")) and open(os.path.join(HERE, "pano.on")).read().strip() == "save":          # build the king from the snapshot pub/ and save it beside the published file
    import runpy; os.remove(os.path.join(HERE, "pano.on")); os.environ.update(BK_WORLD="king", BK_SAVE=r"{{FOLDER}}/worlds/king/king.v3d.blend", BK_CODE=r"{{FOLDER}}/worlds/board/pub"); runpy.run_path(os.path.join(HERE, "pub", "build_dev.py"), run_name="__main__"); print("MULTI SAVED king.v3d.blend", flush=True); sys.exit(0)
if os.path.exists(os.path.join(HERE, "pano.on")): pm_ = open(os.path.join(HERE, "pano.on")).read().strip() or "full"; os.remove(os.path.join(HERE, "pano.on")); jobs = pm_.split("jobs=")[1].split(";") if "jobs=" in pm_ else jobs; pm_ = pm_.split("jobs=")[0].strip(); import pano; (__import__("pano_d").main_d(pm_) if "dusk" in pm_ else __import__("pano_n").main_n(pm_) if "night" in pm_ else None if pm_ == "frames" else pano.main(pm_)); bpy.ops.wm.read_factory_settings(use_empty=True)          # the panorama first, then the world that uses it
if jobs == ["none"]: print("MULTI DONE", flush=True); sys.exit(0)          # only the pictures
if not bpy.data.worlds: bpy.data.worlds.new("w")
if jobs[0] == "L":
    import bk_lands
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    Q = bk_lands.all_lands(); bpy.data.libraries.write(os.path.join(HERE, "cache", "lands.blend"), set(Q.values()), fake_user=True, compress=False); print("LANDS rebuilt %.0fs" % (time.time()-t), flush=True); del Q; jobs = jobs[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.data.worlds: bpy.data.worlds.new("w")
import bk_scene, look, gate; from mathutils import Vector
t = time.time(); T = bk_scene.build(W); s = T["s"]; look.gpu(s); gate.refresh(W); main = s.camera; print("BUILT %.0fs" % (time.time()-t), flush=True)
c = bpy.data.objects.new("try", bpy.data.cameras.new("try")); s.collection.objects.link(c); c.data.sensor_width = 36; c.data.clip_end = 9000; c.data.clip_start = .05; c.rotation_mode = "QUATERNION"; n = 0
for j in jobs:
    if j == "NB":                                                                  # comparison: the lamps with a blocker collection throw no shadow
        for o in s.objects:
            if o.type == "LIGHT" and o.light_linking.blocker_collection: print("NB lamp", o.name, flush=True); o.light_linking.blocker_collection = None; o.data.use_shadow = False
        continue
    h, _, q = j.partition(":"); f, _, o = h.partition("@"); r, _, sp = (o or "50").partition("x"); f, r, sp = int(f), int(r), int(sp or 32); look.apply(s, W, sp, r == 100); s.render.resolution_percentage = r; s.frame_set(f); look.frame_look(s, W, f); nm = "%s_%04d" % (W[0], f); s.camera = main
    if q: v = [float(x) for x in q.split(",")]; c.location = v[:3]; c.rotation_quaternion = gate.look_quat(Vector(v[3:6])-Vector(v[:3]), (0, 0, 1), v[7] if len(v) > 7 else 0); c.data.lens = v[6]; s.camera = c; nm += "_%d" % n; n += 1
    s.render.filepath = os.path.join(out, nm+".png"); t = time.time(); bpy.ops.render.render(write_still=True); print("TIME %s %d%% %dspp %.1fs" % (nm, r, sp, time.time()-t), flush=True)
import subprocess; print("MULTI DONE", flush=True)
