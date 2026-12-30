"""cheap check of POSE's new men without the GPU: faces, instances, memory"""
import sys, time; sys.path.insert(0, 'core'); import film, lod
f = int(sys.argv[sys.argv.index("--") + 1]); S = film.build([f], (f - 5, f + 5), only=["POSE"]); film.scene_cost(S.scene); film.still_blur(S); lod.join_instances(list(S.scene.objects)); print("commit", round(film.commit_now(), 1))
