---
title: AI 3D game stack (agent + Blender + browser)
for: Games and worlds where an agent (Astra via Codex, or Claude) makes every asset in Blender and ships a fast browser game in three.js
source: https://x.com/gal1an0/status/2132191656073974269 and https://x.com/samgcoder/status/2131849805936898365
added: 2026-12-14
engine: three.js, Blender
cost: varies
tested: list only
tags: [blender, three-js, mcp, procedural, trees, rocks, physics, optimisation, browser-game]
---

# AI 3D game stack

This combines two posts from 2026-12-12/13. Each shows an agent making all the 3D assets itself, then running them in a browser or engine. I checked every license and last-commit date in the repos themselves on 2026-12-14.

## Stack 1: "8 free repos" (@gal1an0)

The post claims it's the stack behind a low-poly panda gliding game that earned "$1,500 on day one", built "in one evening" by someone who has "never written a line of code". **Those are the poster's claims and unverified.** The post reads like engagement bait, and no game or code is linked. The stack itself is solid and standard.

| Repo | Job in the stack | License | Last commit |
|---|---|---|---|
| [openai/codex](https://github.com/openai/codex) | Astra in the terminal; writes the game | Apache-2.0 | 2026-12-14 |
| [blender/blender](https://github.com/blender/blender) | modelling the characters, cliffs and temples | GPL (Blender) | active |
| [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp) | lets the agent drive Blender | GPL (per its LICENSE file today) | 2026-12-14 |
| [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) | three.js scenes as React components | MIT | 2026-12-04 |
| [dimforge/rapier.js](https://github.com/dimforge/rapier.js) | physics: jumps, gliding, crashes | Apache-2.0 | 2026-07-12 |
| [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing) | bloom, depth of field, colour grade | Zlib | 2026-11-01 |
| [gkjohnson/three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | fast raycasts and collision on big maps | MIT | 2026-12-14 |
| [donmccurdy/glTF-Transform](https://github.com/donmccurdy/glTF-Transform) | compresses GLBs (meshopt, Draco, KTX2) so the game loads fast | MIT | 2026-12-09 |

## Stack 2: agent-made forest (@samgcoder)

A demo where "all assets were created from Astra 6.3", rendered in the author's own "Smart Imposters Engine", which isn't public. The author says it used 30% of his weekly usage. No prompt was shared.

| Repo | Job | License | Last commit |
|---|---|---|---|
| [SamG-Coder/ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree) (TreeGen Studio) | Browser tree, plant and rock generator. 896 plant presets, 54 scenery assets, 25 rocks. Seeded JSON recipes, LODs, wind. Exports to three.js, Blender, Unity, Unreal Nanite, Godot. Live: https://samg-coder.github.io/ProcThreeTree/ | MIT | 2026-12-13 |
| [SamG-Coder/BlenderCLI](https://github.com/SamG-Coder/BlenderCLI) | Headless Blender 5.4 Alpha fork, **Windows x64 only**, made for agents. Chained commands (`run car.py validate save car.blend preview draft.png`) and a persistent JSON-lines `--stream` mode. No MCP server needed. | GPL-3.0 | 2026-12-13 |

**Read with care:**
- BlenderCLI is an unsigned preview build.
- It runs any Python with your permissions, and has no sandbox. Only run trusted scripts.

## How to use this

- **Pipeline:**
  1. The agent builds assets in Blender, through BlenderCLI on Windows, Blender MCP, or Patch's cloud Blender.
  2. Plants and rocks come from TreeGen recipes.
  3. Run glTF-Transform on every GLB.
  4. Build the game in R3F (or plain three.js) with Rapier physics, three-mesh-bvh collision and postprocessing for the look.
- **Asset check after each one:**
  - a preview render
  - triangle count against a budget
  - GLB size after glTF-Transform
  - one in-game screenshot from the gameplay camera
- **Which model:** a long unattended build suits Astra in persistence mode (CLAUDE.md, "Handing off to GPT Astra"). Claude works too, driving the same tools with gated steps.
- **Related:**
  - `toolkits/game-engine-building-blocks.md`
  - `studies/hogwarts-after-dark.md` (pure-code assets, no Blender)
  - `studies/astra-persistence-goal-prompt.md` ("use Blender for all the assets")
  - `skills/mengto-skills.md` (game-dev skills)
