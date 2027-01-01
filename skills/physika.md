---
name: Physika (agent-friendly physics engine for Blender and USD)
source: https://github.com/voyager-so/physika
author: Ravi Parikh / Voyager (@ravisparikh)
license: engine MIT or Apache-2.0 (your choice); Blender add-on GPL-3.0
target: any coding agent (Claude Code, Codex, Cursor); Blender 4.5+; macOS, Linux, Windows
tags: [physics, rigid-body, destruction, fracture, cloth, soft-body, hair, smoke, liquid, blender, usd, alembic, vat, jolt, skill, gpt-astra]
added: 2026-12-17
engine: Blender, any engine (baked export)
cost: offline tool
tested: not run here (re-read at version 0.5.0 on 2027-01-01)
for: Cloth, soft bodies, smoke and destruction baked in Blender and played back
kind: library
install: git submodule update --init references/physika
---

# Physika: cloth, soft bodies and destruction an agent can bake

Post: https://x.com/ravisparikh/status/2133273784983355654 (2026-12-16) · Second post: https://x.com/Stefan_3D_AI/status/2138982307197288759 (2027-01-01, Stefan Vaskevich) · Repo: https://github.com/voyager-so/physika (at `6f44e4c`, version 0.5.0, 2026-12-30) · Copy: `references/physika` (submodule) · Agent manual: `skills/physika/SKILL.md` in the repo

## What it is

- A free, open-source physics engine built on **Jolt** (the C++ rigid-body solver used in games and VR). It's a drop-in replacement for Blender's built-in Bullet bake.
- It was made because agent-written Blender scenes kept going wrong: objects passed through each other, and huge scenes took hours to bake.
- **On top of Jolt:**
  - **Load-aware destruction:** it computes real forces, contacts and friction through the bonds. This replaces hand-tuned invisible "glue".
  - **Material-like fracture:** concrete crumbles, glass shards, wood splinters.
  - **Deformation:** a wrecking ball craters a wall instead of breaking it along pre-cut lines.
- **Rigid-body benchmarks (the authors', from our first look, reproducible from the repo):**
  - 2.4–21.9× faster than Blender's solver across 8 scenes
  - 145k dominoes in 2 min 14 s, against 49 min in Blender
  - 100k rocks in 5 min, against 53 min
  - a 20k-piece building that stands still until it's hit; in Blender, 7,174 pieces sag more than 1 m first
  - It may not be faster on small scenes, because of a fixed startup cost.

## New since our first look (0.2 to 0.5)

| What | In short | Needs |
|---|---|---|
| **Cloth** | Bakes Blender's own Cloth modifier. Measured cotton, denim, silk and jersey. Handles pins, wind, sewing and pressure | NVIDIA GTX 16 / RTX 20 or newer, or an Apple chip |
| **Tears** | Cloth rips along the edges you mark, seams burst and pins let go | same |
| **Soft bodies** | Jelly, pillows and flesh keep their volume | same |
| **Hair and fur** | A preview. The way it moves can still change | same |
| **Smoke, fire, liquids** | Also dust from breaking walls. Fire is a preview, and explosions can split or fade early | Metal or Vulkan graphics |
| **Game formats** | glTF for rigid pieces, vertex animation textures (VAT) for cloth, picture sheets for smoke | see below |

**Cloth against Blender (the authors' test, 61 scenes made to be hard):** with one press each, Physika came out clean in 58 and Blender in 17. With tuning, Blender reached 42. For soft bodies, tuning made the two alike in 50 of 59 scenes, so the gain there is mostly less fiddling.

## Four ways to use it

| Way | Start |
|---|---|
| Your coding agent | `npx skills add voyager-so/physika`, or point the agent at the repo |
| Blender | install the extension; a **Bake** button sits on Blender's own rigid-body settings |
| Plain Python, no Blender | build a scene with `physika.Scene`, export **USD, Alembic, glTF or VAT** |
| Command line | `uvx physika bake scene.blend --json` writes a baked .blend and a **JSON report of what happened or what to fix** |

The README describes the agent workflow: describe the shot, and the agent builds it in Blender, bakes it, looks at the frames and fixes what it sees.

## How to use it in our projects

- **Games:** pre-bake big physics moments (a collapse, an avalanche, crumbling stone) and play them back as animation. Good uses are a banner in the wind, a sail that tears or a tower that falls.
  - **It is a recording.** A baked cape won't react to the player. For that, use spring bones or the engine's own cloth.
  - **Godot** is the only engine the authors tested. Their **Unity and Unreal** shaders are marked untested, so try one short flag first.
  - Large VAT textures must stay uncompressed, which is heavy for a browser game.
- **Films:** destruction shots in Blender with real fracture. It renders like a normal bake.
- **Agent loop:** the `--json` report plus rendered frames is the "edit, then evaluate" loop (see `skills/clay-graph.md`). Try `--tiny` (4 frames) before a full bake.
- **Read `docs/limits.md` before a cloth bake.** It lists faults that give no warning: open coats slip off the shoulders, trouser legs bunch up, and cloth can end up under a thin table.
- **Licenses:** the engine is MIT/Apache, so it's fine anywhere. The Blender add-on is GPL-3.0, which matters only if you redistribute the add-on itself.

## Related

- `toolkits/ai-3d-game-stack.md`, the Blender asset route. Rapier is for live in-browser physics; Physika is for pre-baked spectacle.
- `studies/realistic-threejs-room-tips.md` (bake offline, don't fight real-time)
