---
title: Backyard POV
for: Seeing how real a garden, grass and trees can look in Blender, with every brief and the code
author: Rez (@RezAIT00), shared by Mirza (@b1rkh0ff)
source: https://x.com/RezAIT00/status/2135379666839933154
made_with: Claude Code + 20 Opus 5.6 agents (xhigh) and one orchestrating agent, Blender 5.2 Cycles, Python
kind: film
code: https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov (no license stated)
prompt: https://github.com/RezAIT00/agent-demos/blob/main/prompts/backyard-pov/prompt.md
engine: Blender
tested: not run here; we watched sampled frames of the video
added: 2026-12-23
tags: [blender, photoreal, garden, grass, trees, wind, first-person, film, agent-team]
---

# Backyard POV

One unbroken minute seen through a man's own eyes: he gets up from an armchair, walks into his garden, looks at the grass and up into a tree, and goes back inside. It looks close to phone footage, but every frame is a 3D scene rendered in Blender, with no camera and no AI video model.

- **Watch:** `prompts/backyard-pov/generations/opus-5.6-claude-code-team/backyard-pov.mp4` (60 s, 1080p, with sound). Stills in one picture: `contact_sheet.jpg` in the same folder.
- **Prompt:** `prompts/backyard-pov/prompt.md` is the shared contract, and `prompts/backyard-pov/briefs/` holds one brief for each of the 20 agents.
- **Source code:** `prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/`, about 16,500 lines of Python.
- **Blender scene:** a [separate 1.08 GB download](https://github.com/RezAIT00/agent-demos/releases/tag/backyard-pov-scene) that opens in Blender 5.2 or newer. Rendering it needs about 19 GB of free memory and 6 GB of graphics memory.
- **Study:** `studies/backyard-pov.md`

The prompt, code and video are already in this repo, because it is a fork of Agent Demos. They arrive through the daily sync and are never edited here.

## How it was made

- An orchestrating agent wrote a contract and 20 briefs. The 20 agents then worked at the same time in one folder, each owning one area: lawn, trees, light, camera, the eye, sound, a critic and so on.
- It took 7 h 19 min: about 2 h 40 min of building, then about 4 h 36 min of rendering on one RTX 3090.
- The 20 agents used 682 million tokens, which is $332.37 at list prices. The orchestrating agent isn't counted.

## Read with care

- **"One shot" needs context.** The author says so in the replies, but the repo lists follow-ups during the build: a new no-hands rule, review notes and the go for the final render. It also lists the 20 agents, which the posts leave out.
- **It is a film, not a game.** Each frame took about 9 seconds to render. Nothing here runs live.
- **The scripts don't run from a fresh copy.** The downloaded models, textures and sounds they need aren't in the repo.
- **No license is stated** for the prompt or code. Learn from them and write our own.
- **Other people's work is inside.** The scene and film use free models, scans and recordings, many of them CC BY, so credits must stay with them. They are in `CREDITS-models.md` and `CREDITS-sound.md` beside the video. The Sonniss and Adobe sounds may not be passed on by themselves.
- The most common complaint in the replies is the blinking. The author agrees it was a mistake.
- Time, cost and scene numbers are the author's. We did not check them, apart from adding up the token price, which matches.
