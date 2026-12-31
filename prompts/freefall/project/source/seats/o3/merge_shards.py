import bpy, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.data.collections.new("O3_SHARDS"); bpy.context.scene.collection.children.link(C); out = []
for t in "abcde":
    out += json.load(open(f"{HERE}/stage/shards_{t}.json"))
    with bpy.data.libraries.load(f"{HERE}/stage/shards_{t}.blend") as (a, b): b.objects = list(a.objects)
    for o in b.objects: C.objects.link(o)
base = {}
for m in list(bpy.data.materials):                                # one material per name again
    n = m.name.split(".")[0]; k = base.setdefault(n, m)
    if k is not m: m.user_remap(k); bpy.data.materials.remove(m)
for n, m in base.items(): m.name = n
json.dump(out, open(f"{HERE}/shards.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=f"{HERE}/shards.blend"); print("MERGED", len(out), "shard kinds", sorted({o["src"] for o in out}), [m.name for m in bpy.data.materials])
