---
title: Hogwarts After Dark - how GPT Astra built a whole three.js world
for: Building a huge castle world, village, crowds and music in plain JavaScript with no asset files
source: https://www.callmesensei.app/experiments/hogwarts-after-dark
author: Call Me Sensei (@juminoz)
target: gpt (GPT-6.3 Astra, Ultra effort); lessons for claude too
tags: [world, threejs, javascript, procedural, gpt-astra, steering, benchmark]
added: 2026-12-12
engine: three.js
cost: unknown
tested: not run here
license: none stated (fan work of a known brand, methods only)
---

# Study: Hogwarts After Dark

Showcase: `showcase/hogwarts-after-dark/`. There's no published prompt, so this study works from the repo layout, the build page and the author's replies on X.

## How it was made

- **Many steered threads, not one prompt.** It took 3,140 requests across 42 threads. The author "shared references and kept telling it what to do". This is the opposite of the one-line persistence prompt in `studies/astra-persistence-goal-prompt.md`. Both work on Astra; this one gives more control.
- **Reference images in place of assets.** The author fed in reference images and Astra rebuilt them in code. The author reports a castle with the right structure after about 4 minutes, and 200+ students in the hall in one request.
- **Detail matched to the camera.** The author says Astra judged the level of detail each camera and lighting setup needed: crowds only as detailed as the shot needs.
- **One module per place or system.** Every location, crowd, sky, terrain, sound and score is its own file, so threads can work on parts separately.
- **Checkpoint captures.** It saved 3,412 captures, with 38 named checkpoints like "First silhouettes" at T+00:02:47. These are the progress log and the timelapse.
- **A film and a tour built into the world.** The same scene is a 48-second film, a 40-stop tour and free roaming. The film is the demo, and the controls show what's real.
- **Breadth before speed.** Nothing was optimized. That's fine for a demo, and a known cost.

## What Claude can use

- Use the same layout: one module per place or system, plus a `tour.js` of camera stops that doubles as a screenshot test path.
- Steer with reference images: "match this reference: silhouette first, then light, then detail". Screenshot from the same camera after each step (`skills/world-taste.md`).
- Save a named checkpoint screenshot at each milestone, e.g. `checkpoints/NN-name.png`, with time and notes. Compare new against old to catch things getting worse.
- Make detail fit the shot: say in the brief what the camera sees up close and what stays far away. Use instancing and simple stand-ins for crowds.
- Claude has smaller budgets and no video. So plan fewer, larger, gated steps (`studies/golden-line-brief.md`). Or hand the long, steered build to Astra (CLAUDE.md, "Handing off to GPT Astra").
- **Pick an original setting.** Don't name an existing franchise.

## Patterns added

See "Patterns from Hogwarts After Dark" in `engine/patterns.md`.
