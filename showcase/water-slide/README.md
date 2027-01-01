---
title: Water Slide (ride a tube from a jungle down into the sea)
for: A tube ride through simulated water that reacts to the player
author: Prasenjit Nayak (@prasenx, StarKnightt)
source: https://x.com/prasenx/status/2138998633941139957
made_with: Claude Code + Opus 5.6, with the world-taste skill
kind: interactive
code: in repo (PolyForm Noncommercial 1.0.0, no commercial use)
engine: raw WebGPU, no engine
tested: yes, on an RTX 2070 SUPER at 1080p (about 71 fps, after it lowered its own resolution to 78%)
added: 2027-01-01
tags: [water, slide, river, rapids, foam, jungle, ocean, first-person, webgpu, simulation]
---

# Water Slide

You sit in an orange ring and ride a see-through tube from high above a jungle down into the sea. The water in the tube is a real water simulation that reacts to you, and everything is made in code: one 0.35 MB page with no images, models or sound files.

- **Ride it:** https://starknightt.github.io/water-slide/ (Chrome or Edge on a computer). Lean with the mouse or A and D. Lean left at the fork for the jungle route.
- **Repo:** `references/water-slide`
- **Prompt:** not published in full. He quotes only the start: "build a hyperrealistic water slide"
- **Study:** `studies/water-slide.md`
- **Skill it used:** `skills/world-taste.md`
- **More by the same author:** `toolkits/prasenjit-builds.md`, `showcase/wave-ride/`

## How it was made

- About 12 hours, by the author's account. He let Claude choose between three.js and raw WebGPU, and it chose WebGPU.
- The order was one still picture, then moving water, then the ride. Each step had to hold up before the next one started.
- A fresh critic each round compared it with pictures of real slides and named the worst thing first.

## What we saw when we ran it

- Ready in 12 to 15 seconds from a local copy, with no errors. The author's newer card takes about 7.
- We rode the jungle route to the end, 50.7 seconds: 71 fps, and the slowest 1% of frames took about 21 ms.
- It can't hold 60 fps at full resolution on this card: a 1080p frame takes 19 to 20 ms. It lowered the picture to 78% by itself within the first 20 seconds.
- The tube is the best part: wet plastic, light through the walls, and water that climbs the outside of each bend.
- The open sea at the end is the weakest. Its waves look smooth and painted.

## Read with care

- **Not for commercial games.** The license forbids it without the author's permission. Learn from it, and write our own code.
- He lists these flaws himself: short shins, no hands, even waves, smooth rock, palms that look flat up close.
- He tested on one computer only. Phones, Firefox and Safari are untested.
- Time, and how the critic worked, are the author's account.
