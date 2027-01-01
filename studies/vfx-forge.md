---
title: VFX Forge, fifteen shader effects (code study)
for: Lightning, fire, explosions, smoke, water bursts, portals and shields in plain shaders
source: https://github.com/kevintngo/vfx-forge
author: Kevin Ngo (MIT)
target: Claude Opus 5.6
tags: [vfx, webgl2, glsl, fluid, volumetrics, lightning, water, fire, unity]
added: 2026-12-23
engine: WebGL2
cost: high; 8 to 13 ms a frame on an M5 Max by the author
tested: not run here
license: MIT
---

# Study: VFX Forge

No prompt was published, so this studies the two guides and parts of the code, at commit `52b2b79`. We read the guides, the fluid solver, the water engine and the lightning, fire and depth-charge effects in part. We didn't run it. Paths are under `references/vfx-forge/`.

## How it's organised

- **A small engine and one file per effect.** `engine/` holds the solver, sky, terrain, rocks, plants, water and lens. Each file in `effects/` registers one effect with the same few functions: `reset`, `step`, `camera`, `render`, `look`.
- **Everything replays exactly.** Fixed 60 steps a second and seeded randomness only. `render` may never advance the simulation. So "second 2.6 of lightning" is always the same picture, and any change can be compared.
- **The agent can see its work.** `tools/render.mjs` drives a headless Chrome: `--t` for a still, `--sheet` for several moments in one image, `--bench` for timings. Shader errors are printed at the end of every run.
- **The guides record failures**, not just the API: "some cloud groups read as animals", "a dark square is painted under the effect".

## The effects worth learning from

### Lightning (`effects/lightning.js`)

- **Shape:** `buildBolt` splits a line in two again and again, pushing each midpoint sideways by a random share of its length. Side branches grow the same way, thinner and dimmer. A branch that would cross another on screen is thrown away and retried.
- **Timing is a hand-written table.** The first strike reads 1.0, 0.55, 0.24, then 0.12 on successive 1/60 s frames, then strikes again at 0.8 and 0.75. That flicker is what makes it look real.
- **Order:** a faint leader creeps down, the main stroke fires, the side branches fade over 8 frames, and the clouds, rain and ground are lit by the same numbers.

### Fire, smoke and explosions (`engine/05_fluid.js`, `06_volume.js`)

- A 3-D gas grid with heat, fuel, smoke and flame, run entirely in fragment shaders, so it needs no compute shaders.
- **Glow must follow thickness.** Light given off has to scale with how opaque the smoke is. Otherwise fire is either invisible or a white blob.
- **Hide the box.** Smoke fades before the edge of its grid, and ground shadows fade too, or a dark square shows.
- On High, the fire's grid is 104×152×104. That is one hero effect filling the frame, not many campfires.

### Water (`engine/17_water.js`, `effects/water.js`)

- The ocean is a sum of waves computed from time alone, so its height at a given second is always the same.
- Foam does have a history. When time jumps, it replays the last 30 foam steps (0.15 s each) to catch up instead of storing it.
- The depth charge adds about 290,000 water particles, 120,000 spray particles and a mist grid on High. It is a splash for a film shot, not a flood that fills a valley.

## Cost

The author's figures, at 1280×720 on an Apple M5 Max: a full landscape takes 8 to 13 ms a frame and 224 to 321 MB of graphics memory, before the effect itself. A 60 FPS frame is 16.7 ms in total. Treat the scenes as references, and take single ideas from them.

## Using it in Unity (Starved Games)

The code is MIT, so it can be ported if the copyright and license text go with it. It is GLSL and JavaScript, so it means rewriting as HLSL and C#, not importing.

1. **Lightning first.** `buildBolt` is plain math on the CPU and ports to C# directly. Build the bolt from the round's seed, draw it as camera-facing strips, and drive the bolt, cloud glow and one light from the same brightness table. It is cheap, and every player sees the same strike.
2. **The meteor, frost and explosion as filmed effects.** Render them with `tools/render.mjs` on a plain background and use the frames as flipbook sprites. This needs an edit to the effect, because each one draws its whole landscape.
3. **Foam that catches up.** For the flood, compute the water from the clock and replay a few seconds of foam for someone who joins late.
4. **Don't port the gas solver** for normal fires. It is far too heavy for many fires in a browser game.

The game already has storm, flood and wildfire hazards, so these are upgrades to how they look, not new systems.
