---
title: Too Close, a multiplayer tornado game (code study)
for: A tornado, storm sky and flying debris in one shader, plus multiplayer lobbies and bots
source: https://github.com/spawnite/arcade/tree/main/too-close
author: David Zarinski / Spawnite (MIT-0)
target: Claude Opus (version not stated)
tags: [game, multiplayer, threejs, webgpu, volumetrics, performance, bots]
added: 2026-12-23
engine: three.js on Spawnite
cost: medium; about 58 FPS on an RTX 2070 by the author
tested: not run here
license: MIT-0 (code)
---

# Study: Too Close

No prompt was published, so this studies the code and the agent rules in the repo, at commit `c98dbe1`. We read it and didn't run it. Paths are under `references/spawnite-arcade/too-close/`.

## The tornado

One ray-marching shader draws sky, cloud ceiling and funnel together (`src/views/storm/atmosphere.ts`).

- **Shape:** an axis that leans and sways, plus a radius that grows with height (`readAxis`, `readRadius`). Everything else asks those two functions where the funnel is.
- **Density:** layers of streaks read in polar coordinates from one tiling 64×64×64 noise texture. Finer layers turn faster and climb, which is what reads as spin.
- **Foot:** a collar of torn earth and a dust skirt. The dust bank thins as the camera gets close, so it never hides the cars.
- **Cost:** it is drawn at 0.36 of the screen's width and height on Medium, with up to 40 funnel steps and 15 cloud steps. Per-pixel jitter and the previous frame, moved to match the funnel's turn, hide the low step count. Fine streaks are added back at full resolution.
- **Depth:** the funnel has its own depth, so a barn in front hides it and a barn inside it fades.
- **Debris:** instanced meshes whose whole flight is computed in the vertex shader (`src/views/land/flight.ts`).

## Multiplayer

- **The storm is never sent.** Its path is a pure function of the round's seed and clock (`src/storm/path.ts`), so the server, every player and every replay agree.
- **The seed is auditioned.** Up to 60 candidate paths are tried until one crosses a farm early and again mid-round, so each round gets its set pieces.
- **Nobody waits.** Quick play starts with one person after 10 seconds. Bots fill to eight cars and give up seats as people join, and joining stops in the last 60 seconds (`src/room.ts`, `src/round/fill.ts`).
- **The leader can't flicker.** A rival must be 1 m closer to take the lead, or 2.5 m during the holder's first second. A hit loses it at once (`src/round/leader.ts`).
- **Decisions are pure functions.** `decideFill`, `decideSearch` and `pickLeader` take plain values and return an answer, so tests cover them without a network.

## Performance

- **One table for quality** (`src/views/level.ts`): each level sets march steps, picture size, shadow size, plants, debris and view distance.
- **Measure the card, not its name** (`src/views/pace.ts`): GPU time is sampled on the start line. It uses the lower-quartile time of 12 frames, needs three bad readings to drop a level, and never climbs again after dropping.
- **Phones start at the bottom level**, and sharpness only goes down during a visit, because a hot phone stays hot.

## The agent's rules

From `AGENTS.md`, which the Spawnite tool generates:

- Say what done looks like first: a failing test for a rule; one sentence and a fixed camera for a look.
- Compare screenshots from the same camera, and accept a new reference only after looking at it.
- Profile the first time an effect appears, since that is when shaders stutter.
- Say what passed, what failed and what is unproven.
- Stop after three tries that get no closer, and ask with the shots in hand.

## What we'd change

- The engine is closed, so the networking can be studied only from the game's side. For our own hosting, keep the design and supply the rooms ourselves.
- Shader code leans on `any` types and unexplained constants. Lift the ideas, then retune.

## Using it in Unity (Starved Games)

The TSL shaders won't drop into URP; they would need rewriting in HLSL. These carry over as logic, and can be rewritten in C# under MIT-0:

- Seed-and-clock hazards for storms, floods or a closing zone: sync a seed and a start time instead of positions.
- Bots that hold seats and yield them to players, with a cut-off for late joins.
- The lead margin and hold time, for any "who is winning" marker.
- The start-screen quality test, which suits a WebGL build on unknown hardware.

## Steal this

Added to `engine/patterns.md` under "Patterns from Too Close".
