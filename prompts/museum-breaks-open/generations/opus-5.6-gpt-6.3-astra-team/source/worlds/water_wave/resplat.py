"""resplat.py <keep folder> <out folder> <frames a,b,c>: only the spray again, on kept pictures of Cycles"""
import sys, os; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave"); import scene
K, O, F = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
for f in map(int, F.split(",")): scene.spray(f, K, O); print("OUT spray", f, flush=True)
