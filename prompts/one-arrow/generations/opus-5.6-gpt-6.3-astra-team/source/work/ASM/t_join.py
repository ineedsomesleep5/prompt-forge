"""--python work/ASM/t_join.py -- R05 : what join_instances does in a section"""
import sys, os, json; sys.path[:0] = [os.getcwd() + "/core"]; import bpy
a = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1]; import film, lod; SEC = json.load(open("core/sections.json"))[a[0]]; S = film.build([(SEC[0] + SEC[1]) // 2], tuple(SEC)); film.still_blur(S); S.scene.frame_set(SEC[0]); lod.join_instances(list(S.scene.objects)); print("DONE")
