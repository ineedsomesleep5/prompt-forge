---
title: Wave Ride, a breaking wave made in code (prompt and code study)
for: Ocean waves, spray, foam and sunlight glowing through water
source: https://github.com/StarKnightt/wave-ride
author: Prasenjit Nayak (StarKnightt), MIT
target: claude (Claude Code, Opus 5.6, high effort)
tags: [water, ocean, wave, flood, spray, foam, light-through-water, webgpu, critic-loop, reference-photos, three-js, unity]
added: 2026-12-23
engine: three.js
license: MIT
cost: about 15 ms a frame at 1080p on an RTX 2070 SUPER, whole scene
tested: ran and rode the built page; code read, not reused yet
---

# Study: Wave Ride

We read the prompt, the build log, the wave checks, and the code for the wave's shape, light, spray and riding, at commit `9b5c3a2`. We also ran the page. Paths are under `references/wave-ride/`.

**The code is MIT.** We may reuse it if we keep the credit: "Copyright (c) 2026 Prasenjit (StarKnightt)", with the license text.

## The wave in four tricks

1. **The wave stands still and the water runs through it** (`src/wave/shape.js`). The scene travels with the curl. The shape is a row of cross-sections, from calm swell to white water, each with the same 32 points and blended into one sheet. It is worked out once, when the page loads.
2. **Time picks the cross-section** (`src/wave/warp.js`). To make the lip throw early, or a section break ahead, the code shifts which cross-section stands where. A frozen shape then looks alive at almost no cost.
3. **Light is measured in metres of water** (`src/wave/field.js`, `bodyLight` in `src/wave/water.js`). A 3D texture stores how far each point is from the surface, how much water the sun crossed to get there, and how much sky it sees. Each pixel bends its line of sight and steps through the wave, collecting light. Thin water glows and thick water goes dark.
4. **Every drop is a formula** (`src/fx/spray.js`). A drop's place, size and light come only from its number and the clock. Any moment can be drawn directly, without playing the ones before it. Only the spray off the board also needs to know where the board has been.

## Details that sell it

- **Two versions of the surface.** Fine ripples only affect the shine. What you see through the water bends with the broad shapes only. Using the fine ripples for both looked like "smeared paint", the critic's first complaint.
- **Spray comes in bunches,** and each bunch travels with its own stretch of water. Even spray looks like fog.
- **Three kinds of spray:** soft mist, hard drops stretched along their path, and torn sheets of water. Sheets fade out near the camera, where they would look like cut-outs.
- **Spray belongs to the ground, not the wave.** Once thrown it falls behind, which shows the speed.
- **Ripples never mirror a second sky.** A ripple that would reflect something below the horizon shows more water instead.
- **Dolphins are drawn to their own picture,** and the water looks them up along the bent ray. Ripples, colour and blur then come for free.

## The prompt

`PROMPT.md` is about a page long. What it does well:

- **The hardest part first, alone.** Build only the wave. No dolphins, controls, film or sound until it holds up beside real photos.
- **A stop for a human look.** The agent writes an honest check with four pictures, then waits until a go file appears. That file can also carry notes.
- **The key moment is named.** "this is the moment people share, make it perfect".
- **A separate critic with a limit.** Four rounds at most, and early rounds count toward it.
- **References never ship.** The 26 photos are only there to compare against.
- **It plans for absence.** "i'm away and can't answer questions", a progress file with the next step in case the power fails, and no heavy rendering while he plays games on the same computer.

## What the build log teaches

- **More rounds didn't mean fewer problems.** Major faults per round were 6, 5, 11, then 8. The jump came when the film and dolphins were added.
- **The checks list what wasn't checked.** The final note says that nobody had listened to the sound and that only one computer had run it.
- **Checking every cut found an old bug:** the board skipped 3 metres in one shot.

## Using it in games (Starved Games)

Starved runs in Unity, so this means rewriting the maths in Unity's shader language and C#, not copying files. The full wave is too heavy for phones, and a river game doesn't need a surfing barrel. We haven't tried any of these yet.

| Idea | What a player would notice | Where | Likely cost |
|---|---|---|---|
| Colour from metres of water, worked out in one go for flat water | River clear at the edge, deep and tinted in the middle | the flat-water branch of `bodyLight` | Low: one formula, but it needs the water depth |
| Fine ripples for shine, broad ones for what is seen through | The river bed stops looking smeared | `src/wave/water.js` | Low |
| Spray as a formula of time, thrown in bunches | A flood front that throws real-looking spray, the same for every player | `src/fx/spray.js` | Medium: overlapping see-through sprites are slow on phones |
| A row of cross-sections shifted by time | A flood that arrives as a rearing, breaking wall | `src/wave/shape.js`, `src/wave/warp.js` | Medium: the most work, and the biggest moment |

Keep the river solver from `skills/sierra-water.md` for where the water goes. This study is about how water looks.

**The same for everyone:** because the shape and spray depend only on time and a number, players who share a clock and a seed see the same flood with nothing extra to send.

## Limits

- Close up, white water is the weakest part. The author says so, and we agree.
- It needs WebGPU and has no phone version.
- It lowers its own resolution when it runs slowly.
