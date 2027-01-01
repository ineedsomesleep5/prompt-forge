"""Turn BVH animations into FBX files that Unity imports as Humanoid. Run it with Blender, nothing to install:

  blender -b --factory-startup --python bvh_to_fbx.py -- --mirror --scale 0.01 --out out_folder clip1.bvh clip2.bvh

--mirror  for files written with the actor's RIGHT at +X while facing +Z (Ajian Motion does this). BVH tools expect the
          actor's LEFT there, so without it "left" drives the right leg and the poses come out twisted.
--scale   0.01 for files in centimetres, 1 for metres.

It also writes rest.fbx, the skeleton standing still. Make the Humanoid avatar from that file and give it to every clip ("Copy
From Other Avatar"). Made from a clip, the avatar takes the first frame, often mid-run, as its neutral stance, and feet and limbs
come out turned wrong. All files of one run must share one skeleton; the script stops if they don't.

Each FBX is read back and compared with the BVH. The script exits with 1 if a joint moved more than 0.1 cm.
"""
import argparse
import os
import sys
import tempfile

import bpy
from mathutils import Vector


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


def stand_at(arm, frame):
    """Put the rest pose, feet on the floor, on a frame outside the clip and stay on that frame."""
    scene, world = bpy.context.scene, arm.matrix_world
    scene.frame_set(frame)
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    bpy.context.view_layer.update()
    low = min((world @ b.head).z for b in arm.pose.bones)
    root = next(b for b in arm.pose.bones if not b.parent)
    m = root.matrix.copy()
    m.translation += world.to_3x3().inverted() @ Vector((0, 0, -low))
    root.matrix = m
    for b in arm.pose.bones:
        b.keyframe_insert("rotation_quaternion", frame=frame)
        b.keyframe_insert("location", frame=frame)
    return joints(arm, frame)


def export(out, animated):
    bpy.ops.export_scene.fbx(filepath=out, object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=animated,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_simplify_factor=0.0, axis_forward="-Z", axis_up="Y")


def convert(path, out, scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_anim.bvh(filepath=path, global_scale=scale, axis_forward="-Z", axis_up="Y",
                            update_scene_fps=True, rotate_mode="QUATERNION")
    arm = skeleton()
    arm.name = "Skeleton"  # the same in every file, so that one avatar fits all
    first, last = (round(x) for x in arm.animation_data.action.frame_range)
    scene.frame_start, scene.frame_end = first, last  # otherwise short clips are padded to 250 frames
    fps = scene.render.fps / scene.render.fps_base
    frames = [first, (first + last) // 2, last]
    before = [joints(arm, f) for f in frames]
    rest = stand_at(arm, first - 10)  # outside the exported range; the exporter takes the default pose from here
    export(out, True)
    still = os.path.join(os.path.dirname(out), "rest.fbx")
    if not os.path.exists(still):
        export(still, False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = round(fps)
    bpy.ops.import_scene.fbx(filepath=out)
    arm = skeleton()
    shift = round(arm.animation_data.action.frame_range[0]) - first
    after = [joints(arm, f + shift) for f in frames]
    before.append(rest)
    after.append({b.name: arm.matrix_world @ b.head_local for b in arm.data.bones})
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
    if len({open(f, encoding="utf-8").read().split("MOTION")[0] for f in a.files}) > 1:
        sys.exit("These files have different skeletons. Convert each skeleton into its own folder.")
    if os.path.exists(os.path.join(a.out, "rest.fbx")):
        os.remove(os.path.join(a.out, "rest.fbx"))
    good = True
    with tempfile.TemporaryDirectory() as tmp:
        for f in a.files:
            name = os.path.splitext(os.path.basename(f))[0]
            good &= convert(mirrored(f, tmp) if a.mirror else f, os.path.join(os.path.abspath(a.out), name + ".fbx"), a.scale)
    sys.exit(0 if good else 1)


main()
