"""Run once inside section F, G or H before saving. Swaps only the shape and paper of the three poster cases on the landing wall (SHOPS_CASE_0.._2).
exec(open(r"{{FOLDER}}/seats/SHOPS/out/cases_swap.py", encoding="utf8").read())
The objects stay the same (position, lamp tag, on/off keys); existing materials, images and node groups are used again. A second run changes nothing."""
import bpy, re
def _swap_cases(path=r"{{FOLDER}}/seats/SHOPS/out/shops_case.blend"):
    base = lambda n: re.sub(r"\.\d{3}$", "", n); names = [f"SHOPS_CASE_{i}" for i in range(3)]; done = []
    here = [n for n in names if n in bpy.data.objects and not any(m and base(m.name) == "SHOPS_postbox" for m in bpy.data.objects[n].data.materials)]
    if not here: print("CASES nothing to do"); return done
    old = {k: set(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials", "images", "node_groups", "actions", "collections")}
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = here
    new = {k: [x for x in getattr(bpy.data, k) if x not in old[k]] for k in old}
    for g in new["node_groups"]:                                   # the same groups are already in the section
        o = next((x for x in old["node_groups"] if base(x.name) == base(g.name)), None)
        if o: g.user_remap(o)
    for i in new["images"]:
        o = next((x for x in old["images"] if base(x.name) == base(i.name)), None)
        if o: i.user_remap(o)
    for m in new["materials"]:
        o = next((x for x in old["materials"] if base(x.name) == base(m.name)), None)
        if o: m.user_remap(o)
    for ob in dst.objects:
        t = bpy.data.objects[base(ob.name)]; t.data = ob.data; done.append(t.name)
        for a, b in zip(t.material_slots, ob.data.materials): a.link = "DATA"
        bpy.data.objects.remove(ob)
    for k in ("materials", "images", "node_groups", "actions", "meshes", "collections"):
        for x in new[k]:
            try:
                if x.users == 0: getattr(bpy.data, k).remove(x)
            except ReferenceError: pass
    print("CASES swapped", done); return done
_swap_cases()
