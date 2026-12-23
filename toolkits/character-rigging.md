---
title: Character modeling, rigging and clothing fit
for: Rigged game characters for Unity and other engines: modeling, clothing that fits, animation, and AI 3D tools such as Meshy and Tripo
source: Candidate list for starved-games, plus Kensei (@0xKense1) character-pipeline threads and Ryan Fitzpatrick's avatar post
added: 2026-12-18
engine: Unity, any engine
cost: offline tool
tested: list only
---

# Character modeling, rigging and clothing fit

This is the list for building rigged characters: concept or illustration in, a skinned mesh with clothes that stay on the body, then animation and export. It gathers the candidate repos named for that job, the GitHub URLs from Kensei's Claude Code + Tripo + Blender threads, and Ryan Fitzpatrick's Three.js avatar playground. Licenses and last-commit dates were read from each repo on 2026-12-18. Already tracked, and not repeated here: Blender MCP in `toolkits/ai-3d-game-stack.md` (the repo is now `ahujasid/mcp-for-blender`), Handcraft grips in `skills/handcraft.md`, Clay Graph keyframes in `skills/clay-graph.md`, and Meng To's image-to-rigged-character skills in `skills/mengto-skills.md`.

**Read the licenses before you ship anything.** Two Blender add-ons are GPL, Tripo Studio MCP has no LICENSE file, Charakuru is source-available rather than open source, and several clothing tools have no license file.

| # | Repo | What it's for | License | Last commit | Notes |
|---|---|---|---|---|---|
| 1 | [blender-skills (EL4CTEO)](https://github.com/EL4CTEO/blender-skills) | Agent skills for Blender modeling, retopo, rigging, clothing fit, animation, export and QA | MIT | 2026-12-16 | README: 28 skills and 45 headless tools for Blender 5.2 LTS and 5.3. Includes `blender-character-rigging` and `blender-clothing` (fit clothing, transfer weights, check penetration). Kensei links this repo. **Name clash:** [arjun988/blender-skills](https://github.com/arjun988/blender-skills) is a different MIT pack (README: 95 skills, includes a Meshy 3D skill). Last commit 2026-12-10. Picked EL4CTEO because the brief asked for rigging and modeling workflows, and Kensei's threads point here. |
| 2 | [threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) | Browser-game skills, including optional Tripo 3D generation, rigging and retarget | MIT | 2026-12-10 | Owner is Majid Manzarpour. Built for Three.js, not Unity. `threejs-3d-generator` uses the Tripo API (`TRIPO_API_KEY`) for text/image/multiview to 3D, rigging and animation retarget. Same author: [blender-game-skills](https://github.com/majidmanzarpour/blender-game-skills), MIT, last commit 2026-12-03, one skill that turns concept art into a rigged GLB or FBX. |
| 3 | [opengame](https://github.com/nexu-io/opengame) | Game agent for Unity and Unreal, plus templates and publishing | Apache-2.0 | 2026-12-19 | README: drives Unity / Unreal from Claude Code, Codex, DeepSeek and other local agents. Templates shown in the README are HTML5 / Three.js. Bundled KayKit characters are CC0. **Name clash:** [leigest519/OpenGame](https://github.com/leigest519/OpenGame) is a CUHK research framework for web games (Apache-2.0, last commit 2026-09-03). Picked nexu-io because the brief asked for a Unity and Unreal game agent toolkit. Marketing claims on the README ("$100K game", "AAA-grade") are the project's own. |
| 4 | [crucible](https://github.com/codepawl/crucible) | Web 3D engine with an MCP server so agents can build scenes | MIT | 2026-12-19 | Owner is codepawl. Realtime web engine, `.cru` scenes, MCP, GLB export. Many other repos are named crucible (C2, Haskell, storage). This is the one whose description is a 3D engine with an MCP server. |
| 5 | [dream-loop](https://github.com/achimala/dream-loop) | Image-gen target, Blender or code build, critic loop | MIT | 2026-09-10 | Owner is achimala. README: tested with GPT-6 Astra in Codex; Blender MCP or scripting preferred for custom 3D. GitHub `pushed_at` is 2026-12-02; the default-branch commit is 2026-09-10. |
| 6 | [charakuru-claude-code](https://github.com/kokushin/charakuru-claude-code) | Unofficial Claude Code skill: one illustration to a VRM with spring bones and expressions, via Tripo Studio MCP | MIT | 2026-11-29 | **38 stars** on 2026-12-18. Python. Topics match the brief. Kit not included. README says it targets Charakuru kit 1.1.1; the kit repo now shows version 2.0.0. **Read with care.** |
| 7 | [Charakuru](https://github.com/nanocle/Charakuru) | Official kit: one full-body image becomes a VRM 1.0 avatar | Charakuru Source-Available License v2.0 | 2026-12-06 | Not open source. Business use is free below JPY 100,000,000 revenue or funding; above that needs a written agreement. No redistribution. Needed if you use row 6. |
| 8 | [Tripo Studio MCP](https://github.com/Tripo-Developer/Tripo-Studio-MCP) | Official skill and OAuth setup: generate, texture, rig and export from Tripo Studio | **none stated** | 2026-12-18 | No LICENSE file in the repo root. Uses a Tripo Studio account and credits. Auto-rig presets include Unity, Unreal, Mixamo and VRM. Kensei: [thread](https://x.com/0xKense1/status/2132495464809271786). |
| 9 | [Tripo MCP](https://github.com/Tripo-Developer/tripo-mcp) | Older official MCP: text to 3D, imported into Blender | MIT | 2025-04-14 | README: alpha, needs the Tripo Blender add-on. Stale next to Studio MCP. Kensei: [thread](https://x.com/0xKense1/status/2127859748506886172). |
| 10 | [Tripo Python SDK](https://github.com/Tripo-Developer/tripo-python-sdk) | Official Python client: multiview, rig, retarget, mesh edit | MIT | 2026-12-01 | README: 1.0.0 uses API v3; v2 shut down 2026-10-31. Kensei uses this for multiview character sheets. |
| 11 | [Tripo 3D for Blender](https://github.com/Tripo-Developer/tripo-3d-for-blender) | Official Blender add-on: text, image or multiview to 3D | MIT | 2025-11-06 | Needs a Tripo API key. |
| 12 | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Community MCP so an agent can drive Blender | GPL-3.0 | 2026-12-16 | Formerly `ahujasid/blender-mcp`. Already in `toolkits/ai-3d-game-stack.md`. Kensei links this URL on some threads. |
| 13 | [Blender MCP (Blender Lab)](https://projects.blender.org/lab/blender_mcp) | Official lightweight Blender MCP: Python, API docs, screenshots | GPL-3.0 | 2026-09-29 | Not on GitHub. README and LICENSE read on projects.blender.org. Kensei's later threads call this "blender's own mcp". Distinct from row 12. |
| 14 | [AutoRemesher](https://github.com/huxingyi/autoremesher) | Automatic quad remesh of a heavy triangle mesh | MIT | 2026-12-07 | Desktop tool (Qt). Kensei: [thread](https://x.com/0xKense1/status/2123879132090245223). |
| 15 | [Robust Weight Transfer](https://github.com/sentfromspacevr/robust-weight-transfer) | Copy skin weights from a body onto clothes, including armpits and crotch | GPL-3.0 | 2026-12-15 | Blender add-on. Based on the SIGGRAPH Asia 2023 paper. GPL matters if you redistribute the add-on. |
| 16 | [Dem Bones](https://github.com/electronicarts/dem-bones) | Extract linear-blend skinning and bones from example poses | BSD-3-Clause | 2025-01-16 | C++ library plus command-line tools. Kensei lists it for pulling bones and weights out of example poses. |
| 17 | [UniRig](https://github.com/VAST-AI-Research/UniRig) | Auto-rig humans, animals and other meshes | MIT | 2026-06-04 | README now points to SkinTokens as the successor. Kensei calls it Tripo's open-source auto rigger. |
| 18 | [GameRig](https://github.com/Arminando/GameRig) | Game-engine deform rigs on top of Rigify | GPL-2.0 | 2026-02-26 | README: developed for Blender 4.5.4 LTS and 5.0. Single deform hierarchy, no bendy bones. |
| 19 | [Wiggle 2](https://github.com/shteeve3d/blender-wiggle-2) | Spring bones for cloth, hair and dangling parts | GPL-3.0 | 2024-04-18 | Last commit is old. Kensei uses it for plates, cords and capes. |
| 20 | [Animation Retargeting](https://github.com/Mwni/blender-animation-retargeting) | Copy a walk or other clip from one armature to another | **none stated** | 2026-08-09 | No LICENSE file. Fine to learn from; ask before reusing code. |
| 21 | [Mixamo Converter](https://github.com/enziop/mixamo_converter) | Mixamo clips to root motion | GPL-3.0 | 2022-09-26 | Stale. Kensei lists it for Unreal root motion. Unity Humanoid import is a separate step. |
| 22 | [ai-3d-character-pipeline](https://github.com/bakboem/ai-3d-character-pipeline) | 4-view concept to Tripo Studio MCP, Blender weights, Mixamo bake, meshopt GLB | MIT | 2026-12-14 | README name: charpipe. Whole-body dressed meshes swapped at runtime, sharing one Mixamo library. Demo is Three.js / WebGPU ([senk.dev](https://senk.dev)). The GLB path can still feed Unity. |
| 23 | [threejs-playground](https://github.com/ryanfitzpatrickio/threejs-playground) | Three.js avatar, outfit and cloth experiments | MIT | 2026-07-21 | Ryan Fitzpatrick's post ([X](https://x.com/rfitzpatrick_io/status/2080275912357285924)) links this repo and says Hunyuan / Tripo / Meshy clothes can be applied to open-source skeletons with mesh-merge tools. README: avatar/outfit pipeline, garment cloth, Mesh2Motion default skeleton, Mixamo route, Tripo-sourced meshes. Outfit reference notes target a UBC 65-joint skeleton. `public/assets/simoutfits/LICENSE.txt` is a separate asset notice. Three.js, not Unity. |
| 24 | [glTFast](https://github.com/Unity-Technologies/com.unity.cloud.gltfast) | Unity's glTF / GLB importer, including skinned characters | Apache-2.0 | 2026-08-25 | Useful when the pipeline exports GLB rather than FBX. Kensei lists it on the warrior thread. |

## How the pieces fit

For a Unity battle-royale character, the short path is:

1. Draw a front / side / back sheet, empty hands, A-pose.
2. Generate the mesh with Tripo Studio MCP (row 8) or Meshy. threejs-game-skills and arjun988/blender-skills show how an agent can call those APIs; neither is a Unity editor plugin.
3. Clean, remesh and fit clothes in Blender. Drive Blender with MCP for Blender or Blender Lab MCP. Use EL4CTEO blender-skills for rigging and clothing checks, AutoRemesher or UniRig / GameRig for topology and bones, Robust Weight Transfer when a garment must follow a body.
4. Retarget locomotion (Animation Retargeting, Mixamo, Handcraft for grips). Spring bones or Wiggle 2 for loose cloth. Clay Graph if a person is keying hero motion.
5. Export FBX, or GLB through glTFast. Check penetration, triangle budget and a walk cycle in Unity.

Charakuru is the VRM / VTuber route, not a Unity combat rig. dream-loop and crucible help look and scene review; they do not replace a character rig. opengame is a studio agent around Unity / Unreal, not a clothing solver. ai-3d-character-pipeline is the closest end-to-end dressed-character recipe, written for a web ARPG. threejs-playground is the clothing-on-a-shared-skeleton reference, also for the browser.

Kensei's threads were readable on X. Extra repos he lists (PyMeshLab, trimesh, QuadriFlow, Mixamo retarget helpers, Unreal export add-ons) are real, but they are cleanup and engine-export tools rather than the core of this list.
