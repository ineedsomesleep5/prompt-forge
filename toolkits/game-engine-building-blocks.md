---
title: Game engine building blocks
for: Adding AAA-style systems (physics, terrain, navigation, animation, effects) to a game with Claude Code or Codex
source: https://x.com/liyana_coder/status/2130342998986850728
added: 2026-12-10
engine: Godot, custom, three.js
cost: varies
tested: list only
tags: [physics, terrain, textures, particles, voxel, pathfinding, animation, meshes, noise, godot]
---

# Game engine building blocks

The 10 repos from Liyana's post (8 December 2026), each one a system you'd otherwise write yourself. Licenses and last-commit dates were checked in each repo on 2026-12-10. Unlike the Unreal list (`unreal-fps-game.md`), every one here has a permissive open-source license.

The post's advice: give Claude Code or Codex the relevant docs and ask it to integrate the systems your project needs.

| # | Repo | What it's for | License | Last commit | Notes |
|---|---|---|---|---|---|
| 1 | [Jolt Physics](https://github.com/jrouwe/JoltPhysics) | Rigid bodies, collisions, believable physics | MIT | 2026-12-09 | Used in Horizon Forbidden West and Death Stranding 2 (per the post). C++ |
| 2 | [Terrain3D](https://github.com/TokisanGames/Terrain3D) | Huge sculptable, paintable terrain with LOD and foliage | MIT | 2026-11-21 | **Godot** |
| 3 | [Material Maker](https://github.com/RodZill4/material-maker) | Procedural textures from nodes, and painting on 3D models | MIT | 2026-12-05 | Standalone app, built on Godot |
| 4 | [Effekseer](https://github.com/effekseer/Effekseer) | Particle effects: explosions, magic, combat, environment | MIT | 2026-10-30 | Editor plus runtimes for several engines |
| 5 | [Voxel Tools for Godot](https://github.com/Zylann/godot_voxel) | Diggable, destructible voxel worlds with caves and streaming | MIT | 2026-12-04 | **Godot** |
| 6 | [Recast & Detour](https://github.com/recastnavigation/recastnavigation) | Navigation meshes, pathfinding, crowds with avoidance | zlib | 2026-02-27 | The standard navmesh library. C++ |
| 7 | [ozz-animation](https://github.com/guillaumeblanc/ozz-animation) | Load, play and blend skeletal animation | MIT | 2026-08-01 | For your own engine. C++ |
| 8 | [The Forge](https://github.com/ConfettiFX/The-Forge) | Cross-platform rendering framework for a custom engine | Apache-2.0 | 2026-08-27 | Big, low-level. C++ |
| 9 | [meshoptimizer](https://github.com/zeux/meshoptimizer) | Simplify, optimise and compress meshes | MIT | 2026-12-08 | Also in `unreal-fps-game.md`. Has a JS/WebAssembly build for the browser |
| 10 | [FastNoise2](https://github.com/Auburn/FastNoise2) | Fast noise for procedural terrain and textures, with a node editor | MIT | 2026-11-05 | C++ |

## Which ones fit what we build

- **Browser and three.js builds** (most of `prompts/`): meshoptimizer works directly; the rest are C++ or Godot. Worth knowing as reference implementations: an agent can read Recast or Jolt to learn how a real navmesh or physics solver works before writing a lighter version in JavaScript.
- **Godot projects:** Terrain3D, Voxel Tools and Material Maker are the core of a strong Godot stack.
- **Custom engines:** Jolt, Recast, ozz-animation, The Forge and FastNoise2 together cover physics, AI movement, animation, rendering and world generation.
