---
title: Blender character + VFX pipeline (Claude drives Blender)
for: One hero character taken from loose parts to a rigged, textured, game-ready model with cloak physics and smoke / fire / lightning, all set up by Claude in code
source: Kensei (@0xKense1) "iron sorcerer" post, https://x.com/0xKense1/status/2134300535754805653 (2026-12-19, 13 repos)
added: 2026-12-20
engine: Blender, any engine
cost: offline tool
tested: list only
tags: [blender, character, rigging, cloak, spring-bones, textures, smoke, fire, lightning]
---

# Blender character + VFX pipeline (Claude drives Blender)

Kensei's post shows an "iron sorcerer" character with a video. It started as a raw model in 365 loose pieces. Claude welded it into one body, armoured the gloves plate by plate, and hung the cloak on 63 bones that swing on their own. It also set up green smoke, fire and lightning in code. The post lists the 13 free tools used. In the replies Kensei says rig and weights were done in code with no manual painting, and that cleanup was "zero manual", only small fixes where something stretched. He says the full workflow is in a linked article, which we have not read. Licenses and last-push dates below were read from each repo on 2026-12-20.

Already tracked, not repeated in detail: Blender MCP (`toolkits/ai-3d-game-stack.md`, `toolkits/character-rigging.md` row 12) and UniRig (`toolkits/character-rigging.md` row 17). This list adds the mesh cleanup, cloak, texture, VFX and export pieces.

**Read the licenses before you ship.** MeshLib is **non-commercial and education only**. Spring Bones and geonodes have **no LICENSE file**. Several add-ons are GPL, which matters only if you redistribute them, not for the models they make.

| # | Repo | What it's for | License | Last push | Notes |
|---|---|---|---|---|---|
| 1 | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Claude drives Blender: build, pose, render | GPL-3.0 | 2026-12-16 | Already tracked. 40k stars. |
| 2 | [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) | Python mesh processing: merge loose parts, clean, decimate | GPL-3.0 | 2026-02-03 | The "365 pieces into one body" step. |
| 3 | [MeshLib](https://github.com/MeshInspector/MeshLib) | Fast repair, booleans, remeshing | **Non-commercial & education license (AMV Consulting)** | 2026-12-20 | GitHub shows NOASSERTION. Commercial use needs a paid license. Use PyMeshLab or Blender's own remesh for a released game. |
| 4 | [UniRig](https://github.com/VAST-AI-Research/UniRig) | AI auto-rig for almost any character | MIT | 2026-06-04 | Already tracked. README points to SkinTokens as the successor. |
| 5 | [MakeHuman](https://github.com/makehumancommunity/makehuman) | Free parametric human bodies | AGPL (code), CC0 (assets) | 2024-08-19 | LICENSE.md: output is yours with no limits, because the assets are CC0. Kensei used it as the base for the gloves. Repo is quiet since 2024. |
| 6 | [Spring Bones](https://github.com/artellblender/springbones) | Blender add-on: bones that lag and bounce (cloak, hair, cords) | **none stated** | 2026-03-29 | Repo is one script plus a README. No LICENSE file; ask before reusing the code. Baked bone animation can still go to any engine. Alternative: Wiggle 2 (GPL-3.0) in `toolkits/character-rigging.md`. |
| 7 | [Ucupaint](https://github.com/ucupumar/ucupaint) | Layered texture painting inside Blender | GPL-3.0 | 2026-12-16 | Bake the layers to plain PBR maps before export. |
| 8 | [Mantaflow](https://github.com/tum-pbs/mantaflow) | Smoke and fire solver (Blender's built-in one) | Apache-2.0 | 2021-05-17 | GitHub shows NOASSERTION; LICENSE is Apache-2.0. Already inside Blender, so no install. Renders or VDBs, not real-time. |
| 9 | [OpenVDB](https://github.com/AcademySoftwareFoundation/openvdb) | Volume format for smoke and fire | Apache-2.0 | 2026-12-18 | Opens in Blender, Houdini and Unreal. Unity has no native VDB; use baked flipbooks. |
| 10 | [geonodes](https://github.com/al1brn/geonodes) | Write Geometry Nodes in Python (e.g. branching lightning) | **none stated** | 2026-12-01 | No LICENSE file. Has `AGENTS.md`, `claude.md` and `llms.txt`, so it's written for agents. Supports Blender 5.2 and 5.3. |
| 11 | [Cycles](https://github.com/blender/cycles) | Path tracer behind the frames | Apache-2.0 | 2026-12-08 | Built into Blender. |
| 12 | [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Frames to final video | LGPL-2.1+ (some parts GPL-2+) | 2026-12-20 | GitHub shows NOASSERTION; LICENSE.md explains it. |
| 13 | [glTF Blender IO](https://github.com/KhronosGroup/glTF-Blender-IO) | Export the rigged, animated character as glTF / GLB | Apache-2.0 | 2026-12-19 | Built into Blender. Godot, Unreal, three.js, and Unity through glTFast. |

## How the pieces fit

1. Claude opens Blender through MCP for Blender (or Blender Lab MCP / BlenderCLI from the other toolkits).
2. Weld and repair the loose parts with PyMeshLab (MeshLib only for non-commercial work).
3. Body base from MakeHuman if needed. Rig with UniRig or Rigify; weights in code.
4. Cloak and dangling parts on Spring Bones (or Wiggle 2), then bake to keyframes.
5. Paint layers in Ucupaint, bake to PBR maps.
6. VFX: Mantaflow smoke and fire saved as OpenVDB; lightning from geonodes.
7. For a film: render in Cycles and join the frames with FFmpeg. For a game: export with glTF Blender IO and bake the VFX to flipbooks or particles in the engine, because volumes don't run in real time.

## Notes

- The video and the "zero manual cleanup" claim are Kensei's own. We have not reproduced them.
- The workflow article linked from the post was not read.
- A reply says it also worked with GPT-6.3 Astra. Kensei answered that he tried Astra twice and the result was "really solid".
- This is a one-hero-character film pipeline. For many game characters, pair it with `toolkits/character-rigging.md`.
