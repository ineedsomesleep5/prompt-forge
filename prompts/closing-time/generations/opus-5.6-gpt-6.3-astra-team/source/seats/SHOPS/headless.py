"""All standing mannequins of MARLOWE & VINE headless, with the plaid one's steel neck cap and threaded pin (director, 00:35).
Works on an opened section file (sec_B .. sec_F). Nothing is saved, no object is added, removed or moved: only the mesh of
SHOPS_FASHION_mann_A, _B, _C, _E, _F, _G is replaced by the same body without head and wig. The plaid one (_D) and the head on the floor stay.
Call, after loading and after the hash check:
    exec(compile(open(r"{{FOLDER}}/seats/SHOPS/headless.py", encoding="utf8").read(), "headless.py", "exec"))
Needs only seats/SHOPS/out/headless.blend beside it (or set HEADLESS_BLEND before the call). HEADLESS_LOG holds the result. A second run changes nothing."""
import bpy, re, os
def _headless(path):
    base = lambda n: re.sub(r"\.\d{3}$", "", n); kinds = ("objects", "meshes", "materials", "images", "node_groups", "actions", "collections", "worlds", "lights", "cameras")
    todo = [o for o in bpy.data.objects if re.fullmatch(r"SHOPS_FASHION_mann_[ABCEFG]", o.name) and not o.data.name.startswith("HL_")]
    if not todo: return ["nothing to do"]
    old = {k: set(getattr(bpy.data, k)) for k in kinds}
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = ["HL_" + o.name for o in todo]
    miss = [o.name for o, n in zip(todo, dst.objects) if n is None]
    if miss: raise RuntimeError("headless.blend lacks " + str(miss))
    new = {k: [x for x in getattr(bpy.data, k) if x not in old[k]] for k in kinds}
    for k in ("node_groups", "images", "materials"):               # the section's own (perhaps shrunk) textures and materials are used, not second copies
        have = {}
        for x in old[k]: have.setdefault(base(x.name).replace("LOD_", ""), x)
        for x in new[k]:
            if base(x.name) in have: x.user_remap(have[base(x.name)])
    log = []
    for o, n in zip(todo, dst.objects):
        a = len(o.data.polygons); o.data = n.data; bpy.data.objects.remove(n)
        for s in o.material_slots: s.link = "DATA"
        log.append(f"{o.name[-1]} {a}->{len(o.data.polygons)}")
    left = [m.name for m in new["materials"] if m.users and base(m.name) in {base(x.name) for x in old["materials"]}]
    if left: raise RuntimeError("double materials " + str(left))
    for k in ("materials", "images", "node_groups", "actions", "meshes"):
        for x in new[k]:
            try:
                if x.users - x.use_fake_user <= 0: getattr(bpy.data, k).remove(x)
            except ReferenceError: pass
    return log
HEADLESS_LOG = _headless(globals().get("HEADLESS_BLEND") or r"{{FOLDER}}/seats/SHOPS/out/headless.blend"); print("HEADLESS", HEADLESS_LOG, flush=True)
