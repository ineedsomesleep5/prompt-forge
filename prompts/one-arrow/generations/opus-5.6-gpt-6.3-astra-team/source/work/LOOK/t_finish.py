import bpy, sys, os; sys.path.insert(0, "core")
import look, types
S = types.SimpleNamespace(scene=bpy.context.scene, info={}, made={}, path=None)
def lamp(n, e, **k):
    l = bpy.data.lights.new(n, 'POINT'); l.energy = e; o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); [o.__setitem__(a, b) for a, b in k.items()]; return o
a = lamp("FIRE_L_T1", 10); b = lamp("FIRE_L_TESTKEEP", 10, look_keep=1); c = lamp("FIRE_L_TESTMOVE", 10, look_keep=1); c.keyframe_insert("location", frame=1)
look.ROOT = os.path.abspath("tmp/LOOK/t_root"); os.makedirs(look.ROOT, exist_ok=True); look.finish(S)
import json; print("RESULT", a.data.energy, b.data.energy, c.data.energy, [q["name"] for q in json.load(open(look.ROOT + "/cache/LOOK/lamps.json"))])
