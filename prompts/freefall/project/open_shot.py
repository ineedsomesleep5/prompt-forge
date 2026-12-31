"""Open a live FREEFALL shot in a fresh Blender session, optionally saving a packed still."""
import argparse
from pathlib import Path
import sys
import bpy

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("frame", type=int, choices=range(1, 721), metavar="1-720")
parser.add_argument("--save", type=Path)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
frame = args.frame
if args.save and args.save.exists():
    raise FileExistsError(args.save)
ranges = [(1, 170, "part1a"), (171, 336, "part2"), (337, 417, "part3"),
          (418, 431, "spark"), (432, 599, "part3"), (600, 720, "part4")]
start, end, shot = next(row for row in ranges if row[0] <= frame <= row[1])
root = args.folder.resolve() / "frozen" / shot
if not (root / "seats/o1/master.py").is_file():
    raise FileNotFoundError(f"Restore the production archives first. Missing {root}")
sys.path.insert(0, str(root / "seats/o1"))
import master

scene = bpy.context.scene
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
master.fc.setup_render(scene, 32, (1920, 1080), True)
built = master.assemble(scene)
if not all(built.values()):
    raise RuntimeError(f"Incomplete build: {built}")
scene.frame_start, scene.frame_end = start, end
scene.render.motion_blur_shutter = master.o1cam.shutter(frame)
scene.frame_set(frame)
bpy.context.view_layer.update()
print(f"FREEFALL {shot} frame {scene.frame_current} objects {len(scene.objects)}")
if args.save:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()), compress=True)
