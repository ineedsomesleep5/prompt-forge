---
name: Sea Reel
for: The source of a water simulation, renderer and sound made from scratch for one whale film
url: https://github.com/JimGHTB12/sea-reel
kind: app
license: none stated
tags: [code-film, cuda, fluid-simulation, path-tracing, synthesized-audio, opus, proof]
added: 2026-12-09
engine: CUDA and Python
tested: not run here
---

# Sea Reel

**One line:** A 9.8-second film of a humpback whale breaching through a backlit breaking wave, with every part written from scratch in code by Opus 5.5 in one 6 h 20 min run with no human follow-ups.

Full copy linked at `references/sea-reel/`. Watch: `sea_share.mp4` in the repo.

## Why it's interesting

- **Lower level than anything in Agent Demos.** No three.js, Blender or game engine. Opus wrote its own 3D water simulation (up to 170 million fluid particles and 20 million spray, foam and bubble particles), grew the whale from maths (74,102 vertices), wrote its own volumetric path tracer (1,024 samples per pixel, OptiX used only for ray-triangle hits), and built the sound from the simulation's own data (bubble resonances, the whale's breath and call).
- **The best proof folder we've seen.** `proof/` has frames from each work-in-progress render showing a bug being found and fixed, a test render of the whale's eye, raw simulation and render logs, a spectrogram, exact token usage pulled from the session log, and SHA-256 checksums of every file.
- **A 3-sentence film idea that drives everything** (in `notes/film.md`), plus a beat order the agent treats as fixed.
- Ran on a rented RTX PRO 6000 (96 GB) on Google Colab: a model for running long GPU-heavy agent builds without owning the hardware.

## Use it for

- The bar for "made in pure code": a reference when writing briefs that ask for custom simulation or rendering rather than an engine
- Copying its `proof/` layout and `generation.json` fields into our own `/log-run` records
- Code reference for fluid simulation, volumetric path tracing and physically driven sound

## Notes

- The prompt and the "make-the-film" skill it used aren't published, so we can study the result and the agent's notes, not the brief.
- No license file: learn from it and link to it, don't republish its code or video.
- Study: `studies/sea-reel.md`
