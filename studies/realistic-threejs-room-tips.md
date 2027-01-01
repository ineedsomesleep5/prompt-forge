---
title: Five workflow tips for photoreal three.js rooms (no 3D assets)
for: Making an indoor three.js scene look like a photo, with baked light, photo textures and close-up checks
source: https://x.com/maxt3chno/status/2132245939792605261
author: @maxt3chno
target: any coding agent (made with GPT-6.3 Astra, High effort, 6 stages); applies to claude
tags: [threejs, realism, lighting, lightmap-bake, textures, qa, sound, workflow]
added: 2026-12-14
engine: three.js
cost: unknown
tested: not run here
---

# Study: five tips for photoreal three.js rooms

The author recreated a well-known film set as a demo, in three.js and esbuild. There are no 3D model files and no Blender: CC0 photo textures and custom sound effects only. It took 104 minutes and 19% of a $20 plan, built in 6 stages, all on High effort. **The film set is someone else's IP, so we keep the tips, not the subject.** These tips don't depend on the model, so they work for Claude too.

## The tips (in our words)

1. **Never let the agent build 3D blind.**
   - After every pass, a headless-browser script renders 4 fixed angles plus close-ups, and the agent looks at them.
   - One-shot code gives dated-looking graphics. Once the agent can see its own mistakes (spiky cloth, objects clipping), quality jumps.
2. **Bake lighting offline, not in WebGL.**
   - The browser can't do multi-bounce global illumination at 60fps.
   - So the agent writes a small Python baker using Embree (CPU ray tracing) that outputs a directional lightmap plus contact AO.
   - The bake takes about 4 minutes on a CPU and gives near-offline shadows in real time.
3. **Procedural shapes are fine; procedural textures look cheap.**
   - Use CC0 photo-scanned materials from Poly Haven or ambientCG.
   - Add stochastic anti-tiling so repeats don't show.
   - Make a custom label atlas for small props (bottles, book covers, dials). This is what removes the "indie demo" look.
4. **Walk the room like a QA tester.** Wide shots hide flaws, so go close into every corner. Fixes the author made:
   - stiff draped cloth → a 100-step Verlet cloth sim
   - cables that looked like bent pipes → more segments and real gravity sag
   - glass that looked like plastic → thick bases and screen-space refraction
5. **The last 15% is optics and sound.**
   - Optics: 4× MSAA, 5-pass Dual Kawase bloom, 35mm film grain.
   - Sound: about 11 short ambient clips (fans, hum, fridge, rain), placed in 3D with Web Audio panners and room reverb.

## How to use them

- Put tips 1 and 4 into every three.js brief as required steps:
  - the 4-angle render plus close-ups after each pass
  - a close-up QA walk before calling it done
  This matches `skills/world-taste.md` and the checkpoint pattern from `studies/hogwarts-after-dark.md`.
- Tip 2 replaces the usual "tune the WebGL lights" loop. Ask for a baked lightmap stage once the geometry is locked.
- Tip 3 fits the splat garden and any scene: prefer real CC0 photo materials to shader noise.
- For sound, ElevenLabs is what the author used. Fish Audio's sound effects (connected here) or synthesized Web Audio also work.

## Patterns added

See "Patterns for photoreal three.js" in `engine/patterns.md`.
