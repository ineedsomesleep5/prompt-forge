---
name: The Golden Line
for: The source of an endless train ride in three.js, with terrain, trees, sky and cinematic cameras made in code
url: https://github.com/StarKnightt/golden-line
kind: app
license: MIT
tags: [three-js, webgpu, procedural, code-film, cinematic-cameras, claude-code]
added: 2026-12-09
engine: three.js
cost: unknown
tested: not run here
---

# The Golden Line

**One line:** An endless steam-train ride through procedural European countryside at golden hour, in three.js on WebGPU, with every model, texture and sound made in code.

Full copy linked at `references/golden-line/`. Ride it: https://starknightt.github.io/golden-line/

## Why it's interesting

- Built by Claude in Claude Code from a **short, casual brief** (about 300 words) plus a goal line and a critic loop, and the result is excellent. The proof that you don't always need a 3,000-word spec.
- `PROMPT.md` publishes the brief unedited, including every message added mid-build. Rare and valuable: you can see exactly how the builder steered.
- Director mode, five cameras, frame-by-frame video rendering: a good reference for any cinematic web piece.
- Uses a separate art-direction skill, [world-taste](https://github.com/StarKnightt/world-taste), to pick the look before building.

## Use it for

- The "goal + critic loop" style of brief (see `library/agents/goal-critic-loop.md`)
- Code reference for procedural terrain streaming, synthesized train audio and camera direction in three.js

## Notes

- MIT licensed, so its code can be reused with credit.
- Study: `studies/golden-line-brief.md`
