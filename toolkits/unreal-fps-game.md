---
title: Unreal FPS game toolkit
for: Building a first-person shooter in Unreal Engine with Claude Code
source: https://x.com/0xKense1/status/2130676295730155525
added: 2026-12-10
engine: Unreal
cost: varies
tested: list only
tags: [unreal, fps, shooter, weapons, movement, enemy-ai, real-cities, sound, performance, mcp]
---

# Unreal FPS game toolkit

The 12 repos from Kensei's post, grouped as he grouped them. Licenses and last-commit dates were checked in each repo on 2026-12-10; the one-line descriptions are the post's, with notes from the repos' own READMEs.

**Read the licenses before you ship anything.** Two have no license file (all rights reserved by default) and one is research-only.

| # | Repo | What it's for | License | Last commit | Notes |
|---|---|---|---|---|---|
| 1 | [Unreal MCP](https://github.com/chongdashu/unreal-mcp) | Claude drives the Unreal editor: places objects, builds blueprints | **none stated** | 2025-04-22 | Stale. UE 5.8 reportedly ships its own MCP server. See `skills/unreal-mcp.md` |
| 2 | [GASShooter](https://github.com/tranek/GASShooter) | Full shooter sample: weapons, ammo, reloads, hits | MIT | 2021-12-03 | Built for **Unreal Engine 4**'s Gameplay Ability System; read it, expect porting work |
| 3 | [PBCharacterMovement](https://github.com/ProjectBorealis/PBCharacterMovement) | Fast, classic PC-shooter movement | MIT | 2025-06-08 | Project Borealis's movement component |
| 4 | [Action Roguelike](https://github.com/tomlooman/ActionRoguelike) | A whole Unreal game with readable enemy AI | **none stated** | 2026-12-07 | "Project Orion", a co-op action roguelike sample in UE5 C++. Fine to learn from; ask before reusing code |
| 5 | [Cesium for Unreal](https://github.com/CesiumGS/cesium-unreal) | Real cities on a real globe in Unreal | Apache-2.0 | 2026-12-08 | Full-scale WGS84 globe and 3D Tiles streaming |
| 6 | [GVHMR](https://github.com/zju3dv/GVHMR) | Turns a phone video of a person into an animation | **research and non-profit only** | 2026-09-15 | Commercial use needs permission from the authors |
| 7 | [Pedalboard](https://github.com/spotify/pedalboard) | Layer gunshots, add room echo and distance in Python | GPL-3.0 | 2026-11-09 | Use it as a tool to make sound files; GPL matters only if you ship its code |
| 8 | [librosa](https://github.com/librosa/librosa) | Find the exact moment each shot hits, to sync sound and picture | ISC | 2026-12-09 | Standard Python audio analysis |
| 9 | [Unreal Audio DSP Collection](https://github.com/alexirae/unreal-audio-dsp-collection-UE5) | Ready audio effects inside Unreal | MIT | 2026-06-27 | As MetaSound nodes, source effects and submix effects |
| 10 | [Tracy](https://github.com/wolfpld/tracy) | Shows which frame stutters and why | BSD-3-Clause | 2026-12-09 | Frame profiler |
| 11 | [meshoptimizer](https://github.com/zeux/meshoptimizer) | Makes heavy 3D models lighter | MIT | 2026-12-08 | Mesh simplification and GPU-friendly reordering |
| 12 | [Streamline](https://github.com/NVIDIA-RTX/Streamline) | Plugs DLSS-style upscaling into a game | MIT-style (NVIDIA) | 2026-10-16 | Cross-vendor upscaling integration |

## Also mentioned in the workflow article (not checked)

- Unreal Engine 5.8's built-in MCP server, and Epic's "Unreal Engine Skills for Claude Code" plugin (MIT, per the article). No links were given; find them on Epic's site before relying on them.
- Fab (Epic's asset store), Epic's free sample projects, and Epic's Game Animation Sample for locomotion.

## How the pieces fit (from the article)

Claude Code + the editor MCP builds the world → PCG graphs place repeating props from Fab kits → a hero imported on the Manny skeleton plays Epic's animations → gameplay lives in its own plugin, tested by a bot on a grey-box map → measure only cooked builds (Tracy) → trailer from Movie Render Queue → Shipping build.
