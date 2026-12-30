import sys, time; sys.path.insert(0, 'core'); import film, lod
f = int(sys.argv[sys.argv.index("--") + 1]); S = film.build([f], (f - 10, f + 10)); t = time.time(); S.scene.frame_set(f); print("frame_set", round(time.time() - t, 1)); lod.join_instances(list(S.scene.objects)); lod.fit(S, list(S.scene.objects), 2.4); print("fit all", round(time.time() - t, 1))
