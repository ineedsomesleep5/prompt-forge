"""my shell in the section, haze stretched into the west wing, then LIGHT's air pass"""
import bpy
exec(open(r"{{FOLDER}}/seats/SHELL/pre_swap.py",encoding="utf8").read())
hz=bpy.data.objects["LIGHT_haze"]; M=hz.matrix_world.copy(); I=M.inverted(); W=[M@v.co for v in hz.data.vertices]; print("ADDED haze",[(round(min(w[i] for w in W),2),round(max(w[i] for w in W),2)) for i in range(3)],"slots",[m.name for m in hz.data.materials])
mn=min(w.x for w in W)
if "west" in ARGS.get("haze","west"):
    for v,w in zip(hz.data.vertices,W):
        if w.x<mn+.01: w.x=-20.35; v.co=I@w
exec(open(r"{{FOLDER}}/common/air_pre.py",encoding="utf8").read())
