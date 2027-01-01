---
title: Water Slide, simulated water that stays affordable (code study)
for: Running water, rapids and foam that react to the player and stay affordable
source: https://github.com/StarKnightt/water-slide
author: Prasenjit Nayak (StarKnightt), PolyForm Noncommercial 1.0.0
target: claude (Claude Code, Opus 5.6)
tags: [water, river, rapids, flood, foam, glitter, shallow-water, simulation, webgpu, track, tunnel, first-person, critic-loop, unity]
added: 2027-01-01
engine: raw WebGPU
license: PolyForm Noncommercial 1.0.0 (ideas only for anything commercial)
cost: whole scene about 19 to 20 ms a frame at 1080p on an RTX 2070 SUPER, 14 to 15 ms at 78% scale (its own bench)
tested: ran and rode the built page; code read, not reused
---

# Study: Water Slide

We read the code for the track, water, surface, camera and ride at commit `995ccfc`, and rode the page. Paths are under `references/water-slide/`. We didn't read the jungle, drop or sound code closely.

**Ideas only.** The license forbids commercial use, so don't copy or translate its code into a game we might sell. Everything below is described in our own words so we can build it ourselves.

## How the water works

1. **Simulate only the water near the player** (`src/flow.js`, `src/shaders/flow.wgsl`). The trough is unrolled into a flat strip of 1152 by 384 cells, each 1 cm wide. The strip follows the rider, and its far end wraps round to the front. The maths is the standard one for shallow water, 960 small steps a second.
2. **The world pushes on it.** Bends throw the water outward, joints in the plastic make standing ripples, and the ring presses down like a boat. Foam appears where the water is squeezed together.
3. **Everywhere else plays a recording** (`src/film.js`, `src/shaders/film.wgsl`). At load time it simulates two small patches of thin running water and keeps 48 frames of each. The last 10 blend into the first, so they loop without a seam. The far trough uses them, and so do the sea's small ripples.
4. **Distant glitter becomes a soft streak.** Each recorded frame stores how steep the ripples are and how much that varies. When ripples get smaller than a pixel, the surface turns rougher by that amount. Without this, far water sparkles and crawls.
5. **Plastic and water are one surface** (`src/shaders/shell.wgsl`). The water is only a film, so one shader handles the wall, the water, the bubbles and the reflection. There is no second see-through layer to sort.

## Details that sell it

- **The track is two short lists:** how far along, how much it bends, and how steep it is (`src/track.js`). A small solver adjusts the bends so that both routes end where they should.
- **Dark tunnels hide the scene change.** The world outside moves while you can't see it.
- **Eyes adjust.** Leaving a tunnel, the picture is too bright for a moment.
- **Legs that don't obey** (`src/ride.js`). Each joint hangs on its own spring, no two are equally stiff, and the feet tense up before a drop. That is most of the feeling of being there.
- **Motion blur like a phone camera,** with a few drops on the lens that never cover the middle.
- **It lowers its own resolution** in steps of 8% when it can't keep 60 fps, down to 72%.
- **Any moment can be redrawn.** The ride runs in fixed steps, so a jump to a given second replays the last few and gives the same picture each time.

## How it was built

- **Still, then water, then ride.** No controls until one frame looked real.
- **A new critic each round,** so nobody gets used to the flaws. It names the worst thing first.
- **Tools inside the page:** draw second N, time each pass, map the water depth. That let the agent check its own work with numbers.

## Using it in games (Starved Games)

None of this has been tried. All of it would be written new, in Unity's own shader language.

| Idea | What a player would notice | Likely cost |
|---|---|---|
| Record a looping patch of our own river solver and play it on distant water | Rivers that look alive all the way to the horizon | Low while playing: one texture array |
| Turn ripple detail into roughness with distance | No crawling sparkle on far water | Low |
| A fine simulated strip around the player, for wading and rapids | Water that parts round your legs and piles up on rocks | Medium to high. Windows version only |
| Overbright for a moment when leaving a cave or building | Stepping outside feels real | Low: the exposure is already there |
| Uneven springs on first-person arms and weapons | Hands that feel alive, not animated | Low |

Keep the solver from `skills/sierra-water.md` for where a flood goes. Take light, spray and depth colour from `studies/wave-ride.md`, which is MIT. This study adds the recording trick and the calmer distant water.

## Limits

- Heavy. On our RTX 2070 SUPER a full 1080p frame takes 19 to 20 ms, and 60 fps allows 16.7. The author measured about 2.2 GB of graphics memory. Not for phones or the browser version of Starved.
- The open sea is weak. Use Wave Ride for that.
- The prompt isn't published, so how he steered it is his own account.
