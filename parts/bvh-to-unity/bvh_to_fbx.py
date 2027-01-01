"""Turn BVH animations into FBX files that Unity imports as Humanoid. Run it with Blender, nothing to install:

  blender -b --factory-startup --python bvh_to_fbx.py -- --mirror --scale 0.01 --out out_folder clip1.bvh clip2.bvh

--mirror  for files written with the actor's RIGHT at +X while facing +Z (Ajian Motion does this). BVH tools expect the
          actor's LEFT there, so without it "left" drives the right leg and the poses come out twisted.
--scale   0.01 for files in centimetres, 1 for metres.

Each FBX is read back and compared with the BVH. The script exits with 1 if a joint moved more than 0.1 cm.
"""
import argparse
import os
import sys
import tempfile

import bpy


def mirrored(path, folder):
    """The same motion seen in a mirror: x positions change sign, and so do turns about y and z."""
    lines = open(path, encoding="utf-8").read().splitlines()
    flip, i = [], 0
    while not lines[i].strip().startswith("MOTION"):
        w = lines[i].split()
        if w and w[0] == "OFFSET":
            lines[i] = lines[i][:lines[i].index("OFFSET")] + f"OFFSET {-float(w[1]):.6f} {w[2]} {w[3]}"
        elif w and w[0] == "CHANNELS":
            flip += [c in ("Xposition", "Yrotation", "Zrotation") for c in w[2:]]
        i += 1
    for k in range(i + 3, len(lines)):
        v = lines[k].split()
        if v:
            assert len(v) == len(flip), f"{path}: line {k + 1} has {len(v)} numbers, expected {len(flip)}"
            lines[k] = " ".join(f"{-float(x):.6f}" if f else x for x, f in zip(v, flip))
    out = os.path.join(folder, os.path.basename(path))
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out


def skeleton():
    return next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")


def joints(arm, frame):
    bpy.context.scene.frame_set(frame)
    return {b.name: (arm.matrix_world @ b.head).copy() for b in arm.pose.bones}


def convert(path, out, scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_anim.bvh(filepath=path, global_scale=scale, axis_forward="-Z", axis_up="Y",
                            update_scene_fps=True, rotate_mode="QUATERNION")
    arm = skeleton()
    first, last = (round(x) for x in arm.animation_data.action.frame_range)
    scene.frame_start, scene.frame_end = first, last  # otherwise short clips are padded to 250 frames
    fps = scene.render.fps / scene.render.fps_base
    frames = [first, (first + last) // 2, last]
    before = [joints(arm, f) for f in frames]
    bpy.ops.export_scene.fbx(filepath=out, object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=True,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_simplify_factor=0.0, axis_forward="-Z", axis_up="Y")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = round(fps)
    bpy.ops.import_scene.fbx(filepath=out)
    arm = skeleton()
    shift = round(arm.animation_data.action.frame_range[0]) - first
    after = [joints(arm, f + shift) for f in frames]
    moved = max((a[n] - b[n]).length for a, b in zip(before, after) for n in a) * 100
    print(f"{'ok' if moved < 0.1 else 'BAD'} {os.path.basename(out)}: {len(before[0])} bones, "
          f"{last - first + 1} frames at {fps:g} fps, worst joint error {moved:.3f} cm")
    return moved < 0.1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--scale", type=float, default=0.01)
    p.add_argument("--mirror", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    os.makedirs(a.out, exist_ok=True)
    good = True
    with tempfile.TemporaryDirectory() as tmp:
        for f in a.files:
            name = os.path.splitext(os.path.basename(f))[0]
            good &= convert(mirrored(f, tmp) if a.mirror else f, os.path.join(os.path.abspath(a.out), name + ".fbx"), a.scale)
    sys.exit(0 if good else 1)


main()
