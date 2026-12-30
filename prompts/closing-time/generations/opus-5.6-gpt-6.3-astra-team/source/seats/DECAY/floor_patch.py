"""test only: bakes SHELL's terrazzo and food tile again with the current common/decay.py and maps, on the staged floor objects"""
import sys, bpy
def run():
    sys.path.insert(0, r"{{FOLDER}}/seats/SHELL"); import mats
    for im in list(bpy.data.images):                                    # the maps baked into shell.blend are older than the files on disk
        if im.filepath.replace('\\', '/').endswith(('decay_maps/ground.exr', 'decay_maps/food.exr', 'decay_maps/ground_b.exr')): im.name = 'old_' + im.name; im.filepath = '//old_' + str(id(im)) + '.exr'
    for ob, fn in (("SHELL_floor_ground", lambda: mats.terrazzo("T_terrazzo")), ("SHELL_floor_food", lambda: mats.ceramic("T_foodtile"))):
        o = bpy.data.objects.get(ob)
        if o is None: continue
        o.data.materials[0] = fn(); n = o.data.materials[0].node_tree.nodes.get("DK_Wet"); k = o.data.materials[0].node_tree.nodes["DK_Map"].image; import numpy as np; a = np.empty(len(k.pixels), np.float32); k.pixels.foreach_get(a); print("FLOOR map", k.filepath, "water", round(float((a[::4] > 0).mean()), 3)); print("FLOOR", ob, n.node_tree.name, "linked", n.outputs[0].is_linked)
