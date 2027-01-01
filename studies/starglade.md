---
title: Starglade build brief and Nano Banana 3 asset pipeline
for: Making all the pixel art and sounds of a game with an image model, and splitting a build between agents
source: https://github.com/kevintngo/starglade/blob/main/BRIEF.md
author: Kevin Ngo (@kevin_t_ngo)
target: claude (multi-agent build) + nano-banana-3
tags: [game, pixel-art, nano-banana, multi-agent, audio, pipeline]
added: 2026-12-11
engine: WebGL2
cost: unknown
tested: not run here
license: none stated
---

# Study: Starglade's brief and asset pipeline

## The prompt

[BRIEF.md](https://github.com/kevintngo/starglade/blob/main/BRIEF.md) is about 14,500 words, and the repo has no license, so it's linked here, not copied. Its sections:
1. What we are making
2. Hard rules
3. Names
4. Space, scale and projection
5. The map
6. Game feel
7. Art pipeline
8. Asset contracts
9. Preview page
10. Lanes and folder ownership
11. Reporting
12. Round 2: the HUD and skill animations
13. Round 3: a full 1v1 match

## What makes it work

1. **One contract for every agent.** The planner owns the brief. Each agent "stays in its lane": it owns certain folders and writes only to them. If something in the brief is wrong, agents say so in their report rather than "working around it silently". This is how you run many agents on one game without them overwriting each other.
2. **Measure the model, then plan in its units.** The pipeline lane measured that Nano Banana 3 draws a 2K 16:9 image at 5.67 source pixels per art pixel, and a 2K square sprite sheet at 8, "whatever the prompt says". So every image is planned in art pixels, checked against a **size chart** (Sola is 52 px tall, trees 120 to 190), and snapped to that grid by a script. The prompt never has to get the pixels exactly right.
3. **Projection is defined once, in numbers.** `sy = wy × 0.6`, and 1 unit of height is 1 pixel. Every ground decal, shadow and telegraph uses the same 0.6 squash, so art from different agents fits together.
4. **A "verified facts" section about the model.** It lists the endpoints, parameters, cost (about $0.06 and 40 s per 2K image), and known habits: it keeps the input's pose, confuses left and right, and makes semi-transparent glows that turn into rings when the palette is snapped. The fix is a rule: "Do not bake wide light halos into ground or sprites; glow comes from the engine's lights."
5. **Reference images, each with a stated job.** For example: "match the pixel density, palette and rendering style of image 1; do not copy its content". The style keys travel with every call.
6. **Sound made as images.** One image holds a 3×3 animation sheet on top and a full-width spectrogram underneath. The spectrogram's time axis is tied to the frames, frequency is on a log scale from 250 Hz to 9.6 kHz, loudness is shown with a heat palette, and silence is pure black. A script turns it into a WAV, so the sound is timed to the animation by construction.
7. **Rules against problems you can see.** "Rich, not pale: never fix readability with haze, fog or desaturation." "Nothing floats: every prop has a contact shadow, feet don't slide." "No rotating sprites at runtime: flip only."
8. **Prove first, a budget, and a gallery.** Prove each recipe on one small example at game scale before running the batch. Stop and report before spending more than about $40 per lane. Every milestone image goes on a preview page with an honest label.
9. **Originality rules.** Its mechanics are "like League of Legends", but it never names an existing game, studio or artist in a prompt, and never feeds screenshots of other games to a model.

## What to steal

- For any game or site that uses a lot of AI art: measure the model's real pixel density, write a size chart, and let a script do the snapping.
- Keep a "verified facts" section about each model in briefs, and update it as you learn its habits.
- Make paired assets (an animation and its sound, a sprite and its normal map) in **one image**, so they stay in sync.
- For big builds, use lanes with folder ownership, and keep one living brief that later rounds add sections to.

## Patterns added

Measure the model's grid, Verified facts about the model, Pair assets in one image, and Lanes with folder ownership. All four are in `engine/patterns.md`.
