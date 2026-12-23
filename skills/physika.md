---
name: Physika (agent-friendly physics engine for Blender and USD)
source: https://github.com/voyager-so/physika
author: Ravi Parikh / Voyager (@ravisparikh)
license: engine MIT or Apache-2.0 (your choice); Blender add-on GPL-3.0
target: any coding agent (Claude Code, Codex, Cursor); Blender 4.5+; macOS, Linux, Windows
tags: [physics, rigid-body, destruction, fracture, blender, usd, alembic, jolt, skill, gpt-astra]
added: 2026-12-17
engine: Blender, any engine (baked export)
cost: offline tool
tested: not run here
for: Physics and destruction baked in Blender
kind: library
install: git submodule update --init references/physika
---

# Physika: rigid-body physics and destruction an agent can bake

Post: https://x.com/ravisparikh/status/2133273784983355654 (2026-12-16) · Repo: https://github.com/voyager-so/physika (at `3839fdf`, 2026-12-16) · Copy: `references/physika` (submodule) · Agent manual: `skills/physika/SKILL.md` in the repo

## What it is

- A free, open-source physics engine built on **Jolt** (the C++ rigid-body solver used in games and VR). It's a drop-in replacement for Blender's built-in Bullet bake.
- It was made because agent-written Blender scenes kept going wrong: objects passed through each other, and huge scenes took hours to bake.
- **On top of Jolt:**
  - **Load-aware destruction:** it computes real forces, contacts and friction through the bonds. This replaces hand-tuned invisible "glue".
  - **Material-like fracture:** concrete crumbles, glass shards, wood splinters.
  - **Deformation:** a wrecking ball craters a wall instead of breaking it along pre-cut lines.
- **Benchmarks (the authors', reproducible from the repo):**
  - 2.4–21.9× faster than Blender's solver across 8 scenes
  - 145k dominoes in 2 min 14 s, against 49 min in Blender
  - 100k rocks in 5 min, against 53 min
  - a 20k-piece building that stands still until it's hit; in Blender, 7,174 pieces sag more than 1 m first
  - It may not be faster on small scenes, because of a fixed startup cost.
- **Coming soon (per the author):** smoke, fire, cloth and liquids.

## Four ways to use it

| Way | Start |
|---|---|
| Your coding agent | `npx skills add voyager-so/physika`, or point the agent at the repo |
| Blender | install the extension; a **Bake** button sits on Blender's own rigid-body settings |
| Plain Python, no Blender | build a scene with `physika.Scene`, export **USD or Alembic** |
| Command line | `uvx physika bake scene.blend --json` writes a baked .blend and a **JSON report of what happened or what to fix** |

The README describes the agent workflow: describe the shot, and the agent builds it in Blender, bakes it, looks at the frames and fixes what it sees.

## How to use it in our projects

- **Games:** pre-bake big physics moments (a collapse, an avalanche, crumbling stone) and play them back as animation. For three.js, bake to USD and convert, or export Alembic or glTF from Blender. The author hasn't tried three.js yet.
- **Films:** destruction shots in Blender with real fracture. It renders like a normal bake.
- **Agent loop:** the `--json` report plus rendered frames is the "edit, then evaluate" loop (see `skills/clay-graph.md`). Try `--tiny` (4 frames) before a full bake.
- **Licenses:** the engine is MIT/Apache, so it's fine anywhere. The Blender add-on is GPL-3.0, which matters only if you redistribute the add-on itself.

## Related

- `toolkits/ai-3d-game-stack.md`, the Blender asset route. Rapier is for live in-browser physics; Physika is for pre-baked spectacle.
- `studies/realistic-threejs-room-tips.md` (bake offline, don't fight real-time)
