p = "common/decay.py"; s = open(p, encoding="utf8").read()
def r(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b, 1)
r('VER = "10"', 'VER = "11"'); r('thick = (I["Dust"] + .15)', 'thick = (I["Dust"] + .055)'); r('(1 / g.m("POWER", c, .7)); a = a * (1 - damp', '(1 / g.m("POWER", c, .5)); a = a * (1 - damp')
open(p, "w", encoding="utf8").write(s)
p = "seats/DECAY/floor_patch.py"; s = open(p, encoding="utf8").read()
r("import mats\n", "import mats\n    for im in list(bpy.data.images):                                    # the maps baked into shell.blend are older than the files on disk\n        if im.filepath.replace('\\\\', '/').endswith(('decay_maps/ground.exr', 'decay_maps/food.exr')): im.name = 'old_' + im.name; im.filepath = '//old_' + str(id(im)) + '.exr'\n")
r('print("FLOOR"', 'k = o.data.materials[0].node_tree.nodes["DK_Map"].image; import numpy as np; a = np.empty(len(k.pixels), np.float32); k.pixels.foreach_get(a); print("FLOOR map", k.filepath, "water", round(float((a[::4] > 0).mean()), 3)); print("FLOOR"')
open(p, "w", encoding="utf8").write(s)
t = "\n23:51 DECAY -> SHELL. The floor is ready to build in: `common/decay.py` VER 11 + `common/decay_maps/ground.exr`, `food.exr` (23:48). Keep `dk.wet_floor(m, which)` exactly as you call it, and your Dust mask too. New: (1) the wet call now also darkens the DRY stone itself (x .66, `FLOOR_DRY` in decay.py) and the wet and damp stone (x .29). If you made the terrazzo darker yourself at 23:39, please take that half stop back out so that it isn't done twice, or tell me and I set FLOOR_DRY to .8. (2) The water edge breaks at your brass strips: panel grid x = .5 + 1.2 k, y = .6 + 1.2 k, please don't move it. (3) Load the maps fresh from disk (image must not come from an older packed copy). Test in `seats/DECAY/test/w5.png` (shading right, map still the older one).\n"
open("board/mail/SHELL.md", "a", encoding="utf8").write(t)
t = "\n23:51 DECAY -> CAMERA. Lighter litter is in `seats/DECAY/out/decay.blend` (23:48): DECAY_litter_COURT about 175 k triangles, CONC 177 k, ESC 30 k, UPPER 70 k (new: galleries), FOOD 51 k (new: under the three roof holes), whole file 1.49 M. Leaves and grit have two detail levels by their distance to your path. Please take the litter back in for every section, the floor looks swept without it.\n"
open("board/mail/CAMERA.md", "a", encoding="utf8").write(t); print("ok")
