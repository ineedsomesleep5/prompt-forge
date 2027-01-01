---
name: image-blaster
url: https://github.com/neilsonnn/image-blaster
kind: skill
for: turning one image into an explorable 3D world (Gaussian splat environment, movable 3D objects, sound effects) with a local React viewer
works_with: Claude Code (a whole Claude Code project: skills, agents, hooks, rules)
license: MIT
install: git clone https://github.com/neilsonnn/image-blaster && cd image-blaster && claude   # then put an image in input/ and say "blast it and confirm each step with me"
added: 2026-12-10
engine: three.js
cost: high; paid APIs
tested: not run here
tags: [image-to-3d, gaussian-splat, world, props, sound]
---

# image-blaster

**One line:** Give it one image and it makes a 3D scene from it. The room or landscape becomes a World Labs Gaussian splat, the props become separate 3D models, and each prop gets a sound effect.

## What it makes the agent do

1. **Uncover** (`image-blast-uncover`): describe the image in literal, observational language only. It lists the objects that could be pulled out as single items, and writes everything to a strict JSON contract (`IMAGE-BLAST.md`).
2. **Stop and ask**: "Stop here until the user confirms which objects to create."
3. **Plate** (`image-blast-plate`): make a "clean plate", which is the image with the chosen objects removed. Image edits use `nano-banana` by default or `gpt-image-2`.
4. **World** (`image-blast-world`): send the clean plate to World Labs `marble-1.1`. Out comes a Gaussian splat (`.spz`) and a collision mesh (`.glb`).
5. **3D** (`image-blast-3d`): make each object with Hunyuan 3D via FAL. The defaults are 50,000 faces and PBR materials, with `Normal`, `LowPoly` or `Geometry` modes.
6. **SFX** (`image-blast-sfx`): ElevenLabs sound effects via FAL. There's also a `wildcard` skill.
7. **View** it in the React app in `/app`. The app loads local files only, and requests can be resumed if they break off.

Each skill has a matching agent in `.claude/agents/`. Hooks check the input image and the setup before anything runs.

## Why it's interesting for prompting

- **The liftable-object test.** An object qualifies only if it is a "single cleanly segmentable item… whether a human could lift the item or move it by pushing it". It never makes compound assets. This test turns a vague "find the objects" into something the agent can check.
- **A clean plate written in text.** The prompt for the world is the scene description with the removed objects taken out, so the splat won't redraw them. Our briefs can use the same trick: write what remains, not what to leave out.
- **Literal language only.** The agent may only describe what it sees, which stops it inventing atmosphere that the 3D models can't match.
- **Human gates at the costly steps.** The agent must wait for the user to confirm before it spends money on paid API calls (same idea as "roll back what costs" in `engine/patterns.md`).

## Nano Banana 3 (new, 2026-12-08): ideas for 3D-world work

Google released **Nano Banana 3** on 2026-12-08 (sources: [Google blog](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/), [TechCrunch](https://techcrunch.com/2026/12/08/googles-new-image-model-nano-banana-3-brings-non-destructive-editing-chops-with-support-for-layers/), [VentureBeat](https://venturebeat.com/technology/googles-nano-banana-3-is-here-and-now-lets-you-spot-edit-ai-images-upscale-to-8k-and-export-svgs-via-api)). According to the coverage:
- It splits an image into **layers** (background, objects, text).
- It makes **transparent backgrounds**.
- It can **edit one spot** of an image.
- It keeps images more consistent across a back-and-forth edit.
- It upscales images.
- It exports layered SVG through the API.

Why that matters here, as ideas we haven't tested:
- **Better clean plates.** Splitting the background from the objects is exactly the step image-blaster does with a prompt. A layered output could give the world model a cleaner plate.
- **Cut-out objects.** An object on a transparent background, alone, is a cleaner input for image-to-3D (Hunyuan) than a crop of the full scene.
- **Several views of one place.** Better consistency across edits might let you make extra views of the same place before turning it into a splat.
- **Bigger source images.** Upscaling first might give more detail to a splat. That's a guess.

## Notes

- **World Labs Marble and its API will be discontinued on 2027-01-08** (per [World Labs' billing docs](https://docs.worldlabs.ai/marble/support/account-billing), checked 2026-12-10). After that, the world step needs a replacement such as TripoSplat (MIT, single image to splat) or InfiniSplat; neither tested here.
- Needs **World Labs** and **FAL** API keys, so every blast costs money.
- MIT license (Neilson Koerner-Safrata). Last commit 2026-05-14 when added. Not installed here.
- **Read with care:**
  - The Nano Banana 3 details come from news coverage on launch day. Sources disagree on the top upscale size (4K or 8K).
  - The model ID reported in coverage is `gemini-nano-banana-3`. It's said to be paid-tier only, at about the same price as Nano Banana 2.1. I haven't checked either claim against Google's API documentation.
  - image-blaster's default image model is still the older `nano-banana`. Swapping in version 3 is untested.
