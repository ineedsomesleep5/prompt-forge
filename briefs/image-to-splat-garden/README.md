---
title: Image to splat, swap a three.js scene for a real-looking Gaussian splat
for: Turning one AI image into a real-looking 3D place (Gaussian splat) on your own computer
engine: three.js
tags: [gaussian-splat, image-to-3d, garden, walk, phone, local-gpu]
---

# Image to splat: swap a three.js scene for a real-looking Gaussian splat

[`prompt.md`](prompt.md) asks a coding agent on your own computer to:
1. turn one AI-generated image (for example, from Nano Banana 3) into a Gaussian splat, using a free model that runs locally;
2. shrink the splat so it loads on phones;
3. use it in place of the procedural scenery of an existing three.js walk in a Claude artifact;
4. prove the result works on phone and desktop sizes before touching the live site.

First written for a personal wedding site, whose garden walk passes engagement photos. Personal details were swapped for `{{PLACEHOLDERS}}` before saving.

How the image was made: a Nano Banana 3 prompt, with the couple's own engagement photos attached as references for the place, light and colour. It asked for no people, a clear path, and a depth map plus layers.

Why it runs locally: World Labs Marble's free plan can make worlds but can't export them, and Marble shuts down on 2027-01-08. Free single-image splat models (InfiniSplat, SHARP, TripoSplat) need a GPU, either your own or a free cloud one.

Related: `skills/image-blaster.md`, `toolkits/nano-banana-repos.md`, `skills/world-taste.md`.

## Runs

None logged yet. Use `/log-run` once it has been run.
