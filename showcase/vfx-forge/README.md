---
title: VFX Forge
for: Fifteen film-style effects such as lightning, fire, explosions, smoke, portals and shields
author: Kevin Ngo (@kevin_t_ngo)
source: https://x.com/kevin_t_ngo/status/2135360835937772021
made_with: Claude Opus 5.6 + hand-written WebGL2 / GLSL, no libraries; sound effects in the post's video made on fal
kind: interactive
code: https://github.com/kevintngo/vfx-forge (MIT)
added: 2026-12-23
engine: WebGL2
tested: not run here
tags: [vfx, lightning, fire, explosion, smoke, frost, water, portal, shield, meteor, black-hole, webgl2, shaders]
---

# VFX Forge

Fifteen film-style effects drawn live by shaders in the browser, each in its own full landscape: meteor strike, black hole, lightning, fire, frost, explosion, depth charge, colored smoke, portal, autocannon, teleport, shield, warp jump, ion cannon and a sword dance. There are no image textures, model files or libraries; even the rocks, trees and clouds are code.

- **Watch:** https://kevintngo.github.io/vfx-forge/ (videos). **Warning:** bright flashes.
- **Run it live:** fetch `references/vfx-forge` and open its `index.html` in a desktop browser. It needs a strong graphics card. `index.html?effect=lightning` opens one effect.
- **Prompt:** not published
- **Study:** `studies/vfx-forge.md`

## How it was made

The post says Claude Opus 5.6 made it, and the commits are co-authored by it. The repo ships two guides written for whoever adds the next effect (`docs/ENGINE.md`, `docs/WORLD.md`) and a command-line tool that renders stills, contact sheets, video and timings.

## Read with care

- The author works at fal, which made the sounds. The sounds aren't in the main branch.
- How long it took, and how much a person steered it, isn't stated. Someone asked in the replies whether the model checked its own renders; we saw no answer.
- The timings in the guides are the author's, on an Apple M5 Max. We read the code and watched the post's video, but didn't run it.
- Same author as Starglade (`showcase/starglade/`) and Handcraft (`skills/handcraft.md`).
