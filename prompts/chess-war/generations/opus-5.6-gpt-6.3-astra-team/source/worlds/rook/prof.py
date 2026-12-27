"""where does the time go: renders one frame with parts switched off. b.sh worlds/rook/prof.py 735,818 [spp]"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
os.environ["RK_INRUN"] = "1"; av = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[-2:]
import ramgate; ramgate.enter()
import runpy, bpy, look
sys.argv = ["build_dev.py", "--world", "x"]; runpy.run_path(os.path.join(HERE, "build_dev.py"), run_name="__main__"); s = bpy.context.scene
import gate; gate.refresh("rook"); look.gpu(s); look.apply(s, "rook", 64, False); s.render.resolution_percentage = 100; spp = int(av[1]) if len(av) > 1 else 48
def go(tag, f, n=spp):
    s.cycles.samples = n; s.cycles.adaptive_min_samples = min(n, 12); t = time.time(); bpy.ops.render.render(write_still=False); print("PROF %d %-22s %5.1fs" % (f, tag, time.time()-t), flush=True)
GR = dict(dust=["RK_dust"], blast=["RK_blast", "RK_spray"], veils=["RK_blast_veil", "RK_spray_veil", "RK_veil", "RK_sheets"], burst=["RK_burst"], riders=["RK_ride", "RK_disc"], grains=["RK_pour", "RK_puffs"], fort=["RK_fort"])
print("OBJ", [o.name for o in s.objects if o.type == "MESH" and not o.name.startswith("RKS_") and not o.name.startswith("RKB_")][:80])
for f in [int(x) for x in av[0].split(",")]:
    s.frame_set(f); look.frame_look(s, "rook", f); go("first (sync)", f, 1); go("1 spp", f, 1); go("ALL", f)
    for k, pre in GR.items():
        obs = [o for o in s.objects if any(o.name.startswith(p) for p in pre) and not o.hide_render and o.type != "EMPTY"]
        if not obs: continue
        an = [(o, o.animation_data.action if o.animation_data else None) for o in obs]
        for o in obs:
            if o.animation_data: o.animation_data.action = None
            o.hide_render = True
        go("without "+k, f)
        for o, a in an:
            if a: o.animation_data.action = a
            o.hide_render = False
    go("ALL again", f)
