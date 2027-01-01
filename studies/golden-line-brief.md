---
title: The Golden Line build brief
for: A short brief with a goal and a critic that produced a cinematic train ride in the browser
source: https://github.com/StarKnightt/golden-line/blob/master/PROMPT.md
author: Prasenjit (StarKnightt)
target: claude (Claude Code)
tags: [short-brief, goal, critic-loop, three-js, cinematic-cameras]
added: 2026-12-09
engine: three.js
cost: unknown
tested: not run here
license: MIT
---

# Study: The Golden Line build brief

## The prompt

The full brief, MIT licensed, is in `references/golden-line/PROMPT.md`. Key lines:

> build an endless cinematic train ride in the browser [...] everything made in code: train, terrain, trees, water, sky, sound. no image files, no 3d model files.

> the feeling: a beautiful old passenger train crossing the countryside at golden hour, like the opening shot of a movie. warm low sun, long shadows, haze in the valleys, light flickering through trees.

> cinematic cameras (this is the most important part): [...]

> critic loop: a separate critic compares screenshots of each camera against refs\ side by side and lists what looks fake or ugly. fix and repeat. max 5 rounds. keep 60fps on an RTX 4060.

Set with a **goal** that defines done:

> index.html runs as an endless cinematic train ride, director mode records cleanly at 60fps, and the critic's last round found nothing major (or 5 rounds are done).

## Structure

1. One-line task with the hard constraint (all in code)
2. **The feeling**: a cinematic image in a few sensory phrases
3. The world: a plain list of what's in it
4. Cameras, **flagged as the most important part**, each one a single line
5. Modes and controls
6. Time of day and sound, one line each
7. "realism over cartoon. it must look beautiful in the first second."
8. Process: pick the art direction with a skill, download 6-10 real reference photos, then a **critic loop** against those photos, capped at 5 rounds, with a performance floor
9. Mid-build additions: video render spec, HUD, and stopping the critic loop

## What it does well

- **Short and casual, still precise where it counts.** It's lowercase and informal, but cameras, modes, keys, fps and GPU are exact.
- **Says what matters most.** "this is the most important part" tells the agent where to spend effort.
- **Real reference photos + a separate critic.** The agent judges its screenshots against real photos side by side, not against its own idea of good. This is a strong anti-self-flattery move.
- **A bounded loop with a goal.** "max 5 rounds" plus a goal that defines done stops endless polishing.
- **Art direction as a separate, reusable skill.** Taste lives in one place and gets reused across builds.
- **Steering mid-build is normal.** The follow-ups (video spec, HUD, end the loop) show you don't need everything in message one.

## What we'd change

- The two contradictory follow-up messages cost a correction message; one clear instruction would have been enough.
- "it must look beautiful in the first second" is the right idea, but has no test. The Clockmaker-style proof gates (colour bins, phone-size thumbnail) would make it checkable.
- Video render requirements came late. Asking for the deterministic `renderAt(t)` contract up front avoids retrofitting it.

## Steal this

- **Goal + critic loop with a cap** (added to `engine/patterns.md`).
- **Reference photos as ground truth** for any visual build (added to `engine/patterns.md`).
- Flag the single most important part out loud.
- Our reusable version: `library/agents/goal-critic-loop.md`.
