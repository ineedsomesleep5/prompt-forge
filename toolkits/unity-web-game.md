---
title: Unity game toolkit (web and Windows)
for: Building or upgrading a Unity 6 game, especially one that runs in the browser with friends
source: our own work on Starved Games, plus the entries linked below
engine: Unity
cost: varies
tested: used in Starved Games where marked
added: 2026-12-23
tags: [unity, webgl, multiplayer, water, lightning, weather, animation, characters, performance, sounds]
---

# Unity game toolkit

Start here for any Unity game. It says which skill, part or entry to use for each job. **Proven** means it has shipped in Starved Games (Unity 6000.7, URP, browser and Windows). **Not tried** means nobody here has run it.

## Skills to load first

These are Unity's and the Blender skills. On this PC they are installed for both Claude (`~/.claude/skills`) and Codex (`~/.agents/skills`). On another machine, check your skill list and say so if they are missing.

| Job | Skill |
|---|---|
| Run Unity, build, test and take screenshots without clicking | `unity-cli`, then `unity-pipeline` |
| Start a new project | `new-unity-project` |
| Make a rough game feel finished: goal, lighting, juice, sound, menus | `craft-game-floors` |
| Online play, lobbies, lag | `build-multiplayer-game` |
| Smaller, faster browser builds | `optimize-web` |
| Bloom, color, exposure | `urp-postprocessing` |
| Menus and HUD | `ui`, which picks between `ui-ugui` and `ui-uitk` |
| Any model, rig, clothing or export work | `blender-core` first, then `blender-asset-qa` before calling a model done |

## Ready parts

| Need | Use | Status |
|---|---|---|
| Lightning that every player sees the same | `parts/unity-seeded-lightning/` | see its README |
| Graphics quality that settles by itself | `parts/unity-quality-settler/` | see its README |
| Free BVH animations turned into Unity clips | `parts/bvh-to-unity/` | see its README |
| Room codes, matchmaking and connections for friends | private `game-parts` repo (below) | proven |

**Private parts.** Code taken from our own games lives in a private repo, `ineedsomesleep5/game-parts`, cloned next to this one at `../game-parts`. Read its `README.md` if the folder exists. Never copy anything from it into this public repo.

## Library entries worth using in Unity

| Need | Entry | Status |
|---|---|---|
| Hands gripping weapons and tools | `skills/handcraft.md` | proven |
| Vaults, ladders, cover, sharp turns, grabbing items on the run | `skills/ajian-motion.md` | MIT; eight clips tested on a Humanoid character in a test project, not in a game yet. Convert them with the part above |
| Rivers and floods that flow around land | `skills/sierra-water.md`, the solver only | proven, ported to C# |
| Free sounds and characters | `toolkits/cc0-game-assets.md` | proven |
| Weapons, recoil, muzzle flash | `studies/fps-weapons-workflow.md` | not tried |
| Characters, clothing and rigs | `toolkits/character-rigging.md` | not tried as a whole |
| Shared storms, bots that hold seats, stable leaders | `studies/too-close.md` | ideas only |
| Water colour by depth, spray and a breaking flood front | `studies/wave-ride.md` | MIT; needs rewriting for Unity, not tried yet |
| Distant water that looks alive without simulating it | `studies/water-slide.md` | ideas only; non-commercial license, so write our own |
| Ground, grass, wind and light that look natural | `studies/backyard-pov.md` | ideas only; no license, so write our own |
| Banners in the wind, tearing cloth, falling towers, smoke sheets | `skills/physika.md` | recordings baked in Blender; the Unity setup is untested, so try one flag first |
| Fire, explosion and portal looks | `studies/vfx-forge.md` | ideas only; far too heavy to port whole |

Browser code (three.js, GLSL) never drops into Unity. Take the idea, rewrite it in C# or HLSL, and keep the credit.

## Lessons that cost us time

- **Hosting.** The web build is plain files, so any static host works (we use Vercel). Match traffic doesn't go through it: players connect to each other, and a small service only introduces them. Strict home networks need a TURN relay.
- **Two graphics paths.** Try WebGPU first and fall back to WebGL 2. Start iPhones on WebGL 2.
- **Phones die from memory, not only slowness.** Merging scenery into big meshes raised the frame rate but used about two thirds more memory, and phones closed the page. Measure memory after every optimization.
- **Version the network protocol.** Bump a number whenever the messages change, and keep players on different versions in separate queues.
- **One simulation, many views.** Keep the match rules in plain C# with no scene objects. Then you can run a hundred bot matches quickly to check balance.
- **One agent in the Editor at a time.** Give each agent its own git worktree and write down who has the Editor open.
