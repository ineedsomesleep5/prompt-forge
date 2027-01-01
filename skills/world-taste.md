---
name: world-taste
url: https://github.com/StarKnightt/world-taste
kind: skill
for: 3D worlds in three.js, react-three-fiber or WebGPU (scenes, browser games, dioramas, cinematic rides)
works_with: Claude Code, Codex, Cursor, Gemini CLI, OpenCode (any Agent Skills agent)
license: MIT
install: npx skills add StarKnightt/world-taste
added: 2026-12-10
engine: three.js
cost: none (guidance)
tested: not run here
tags: [three-js, webgpu, world, art-direction, lighting, reference-photos, critic-loop]
---

# world-taste

**One line:** Art direction, real reference photos and a real-browser visual check, so a 3D scene reads as a real place at a real time of day instead of a tech demo.

## What it makes the agent do

1. **Declare before building:** a block with the world, the time and weather, and the one shot people will remember, shown to the user first.
2. **Pick one of twenty art directions**, each with real numbers for sun angle, sun colour, fog, exposure and palette.
3. **Collect real reference photos** for every planned camera (free-licence, from Wikimedia Commons).
4. **Build one system at a time** (terrain, sky and light, water, grass, trees, props, characters, audio) and after each one, screenshot from fixed cameras, measure, compare with the references and fix the biggest difference.
5. **Not done until there's proof:** a contact sheet with no must-fix flags and the hero shot beside its reference.

It also ships a starter kit of WebGPU modules taken from The Golden Line.

## Why it's interesting for prompting

- It's the "taste" part of a brief, packaged once and reused across builds. A brief can say "use the world-taste skill" instead of repeating art-direction rules.
- "It looks fine to you because you wrote it": the skill is built around not trusting the agent's own eye.
- Proven: The Golden Line (`showcase/golden-line/`), Wave Ride (`showcase/wave-ride/`) and Water Slide (`showcase/water-slide/`) were built with it.

## Worth knowing (checked 2026-12-23, version 1.2.0)

- **How the author runs it:** set a `/goal` as its own command first, then paste the brief. He says a goal written inside the brief doesn't start.
- It also works with PlayCanvas and other engines, not only three.js: you place the camera yourself.
- A second example world, an old Japanese street at blue hour, with notes on what the check caught.

## Notes

- Runs locally; the only network call is to Wikimedia Commons for reference photos.
- Not installed in this repo. To use it here, run the install command, or copy `skills/world-taste/` from its repo into `.claude/skills/`.
