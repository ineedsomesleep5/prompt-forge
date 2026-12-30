import bpy
f=[c for c in bpy.data.materials["SHELL_terrazzo"].node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if "DK_Near" in c.data_path][0]; k=[p for p in f.keyframe_points if p.co[0]==770][0]; k.co[0]=759; k.handle_left[0]=755; k.handle_right[0]=763; f.update()
print("CURVE", [(n, round(f.evaluate(n), 3)) for n in (745, 747, 750, 753, 756, 759, 765, 775, 793, 810, 819, 835, 850)])
