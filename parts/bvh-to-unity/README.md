---
name: BVH animations to Unity
kind: part
for: Turning free BVH animation files into FBX clips that play correctly on a Unity Humanoid character
engine: Unity, through Blender
license: MIT
cost: none at run time
tested: Blender 5.2 and Unity 6000.7 on 2027-01-01, with eight Ajian Motion clips on a rigged character. Not used in a game yet
tags: [animation, bvh, fbx, retarget, humanoid, blender, unity]
added: 2027-01-01
---

# BVH animations to Unity

Unity can't open BVH files. This script converts a batch of them with Blender, reads each result back, and fails if any joint moved more than 0.1 cm.

## Use it

```bash
blender -b --factory-startup --python bvh_to_fbx.py -- --mirror --scale 0.01 --out fbx RailDash.bvh LadderWalk.bvh
```

- `--mirror`: needed for Ajian Motion (`skills/ajian-motion.md`). Its files put the actor's right at +X while facing +Z, the opposite of what BVH tools expect.
- `--scale`: 0.01 when the file is in centimetres, 1 for metres.

Then in Unity, set the FBX's rig to **Humanoid** and play the clip on your own character.

## Check it

1. The script prints `ok` for each file and exits with 1 if one is bad.
2. **Look at the character from the side.** A mirrored file also passes the script, and Unity still calls its skeleton valid. The signs are a runner who leans backwards and legs that cross.

## Traps we hit

- **Replacing an FBX keeps the old skeleton setup.** If you convert a file again, delete both the FBX and its `.meta` before copying the new one in. Otherwise the pose stays twisted.
- **Short clips got padded to 250 frames.** That is Blender's default length. The script sets the real one.
- **Pictures taken in a single editor step can show an old pose.** Call `BakeMesh` on the skinned mesh before each picture.
- **The clip's bare skeleton is 100 times too big in Unity.** That doesn't affect your own character.
