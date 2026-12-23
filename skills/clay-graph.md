---
name: Clay Graph (animation software with a built-in MCP)
source: https://claygraph.com
author: Kiaran Ritchie (@kiaran_ritchie)
license: proprietary. Free tier (free for commercial use); Pro is $349 once or $25/mo, and free during early access. Needs an account and an online check at least every 72 h.
target: any agent over MCP (shown with GPT-6.3 Astra in Codex); Windows 64-bit only
tags: [animation, keyframe, rigging, openusd, mcp, windows, gpt-astra, csharp]
added: 2026-12-17
engine: Blender, Unity, Unreal (export)
cost: offline tool
tested: not run here
for: Agent-made keyframe animation
kind: mcp-server
---

# Clay Graph: an agent animates a rig through MCP

Post: https://x.com/kiaran_ritchie/status/2132892169233158294 (2026-12-15): "Astra 6.3 can do keyframe animation!" · Site: https://claygraph.com · Docs: https://claygraph.com/docs

## What it is

Kiaran Ritchie's own 3D animation app (Windows, early access):
- **Stage:** built on an OpenUSD stage.
- **Rigging:** modular rigging, skinning and weight painting, face rigs.
- **Animation:** keyframe and non-linear animation, retargeting, procedural locomotion.
- **Physics and scripting:** PhysX 5 physics with powered ragdolls, C# behaviours.
- **Rendering:** a GPU path tracer.
- **File formats:** imports and exports FBX, USD, glTF, OBJ, STL and BVH.
- **For agents:** **500+ registered commands and a built-in MCP server**, so an outside agent (Codex/Astra, Claude) can drive it.

## What the demo showed

Astra keyframed a character animation through the MCP. The author rates the result "intermediate animator level". It's fully editable, and it cost about 5% of a weekly Plus plan. He plans to try directing it with pose sketches and video reference next.

## His lessons (from replies)

1. **A tight iteration loop.** The agent needs a fast way to change the motion and judge the result. In Clay Graph that's two MCP calls: edit, then evaluate.
2. **Animate a zeroed control rig, not raw joints.** A rig with clean, zeroed controls is easier to reason about, for agents and for human animators.
3. Do a few prompted revisions, then hand-tune.
4. It's cheap enough to run many agents trying different ideas in parallel.

## How to use it

- **Making your own animations** (e.g. to replace Mixamo clips before an open-source release):
  - The motion an agent keys in Clay Graph is your own work.
  - Export it to glTF or FBX for three.js.
  - Then run your pose gate on it.
- **The pattern works anywhere:** a zeroed rig, plus an edit tool, plus an evaluate tool (a render or pose check) in a tight loop. The same works with Blender MCP or BlenderCLI.
- **Cautions:**
  - It's proprietary and Windows-only.
  - The free tier covers modelling, texturing and scripting; check which tier includes keyframe animation and MCP once early access ends.

## Related

- `skills/handcraft.md` (finger and grip layers on top)
- `toolkits/ai-3d-game-stack.md` (Blender route)
- "Rehearse the body" in `studies/cpp-3d-styles.md`
