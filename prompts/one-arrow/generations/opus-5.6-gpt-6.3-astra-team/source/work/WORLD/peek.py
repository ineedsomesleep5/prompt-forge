"""names of my things inside a packed section (reads the list only). q.py cpu --gb 1 -- --python work/WORLD/peek.py -- file"""
import bpy, sys
import os; f = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); f = f if os.path.exists(f) else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), sys.argv[sys.argv.index("--") + 1])
with bpy.data.libraries.load(f) as (a, b): o = [x for x in a.objects if x.startswith("WORLD_")]; m = [x for x in a.meshes if x.startswith("WF_soft")]; c = list(a.materials)
print("PEEK back", [x for x in o if "back" in x], "soft", len(m), "snow", len([x for x in o if "snow" in x]))
