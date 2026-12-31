"""A2 public entry point. Assembly is deterministic, independent of frame order."""
from pathlib import Path
import bpy,sys,os
D=Path(__file__).resolve().parent; ROOT=D.parents[1]
sys.path[:0]=[str(D),str(ROOT/'common')]
import lighting,air as fx,caustics
def build(scene,collection):
    air=bpy.data.collections.get("AIR")
    if not air:
        air=bpy.data.collections.new("AIR")
        scene.collection.children.link(air)
    lighting.build(scene,collection)
    caustics.build(collection)
    if not os.environ.get('A2_NO_AIR'):fx.build(scene,air)

