---
title: Stormrunner, a one-shot browser game
for: A complete small browser game made from one prompt, with rain, lightning, thunder and a rising flood
engine: three.js
tags: [game, one-shot, rain, lightning, thunder, storm, flood, weather, autopilot, three-js, sound]
---

# Stormrunner: a one-shot browser game

[`prompt.md`](prompt.md) asks a coding agent for a complete small game: cross a moor in a storm where high ground draws lightning and low ground slowly floods. It is our test of the reusable template in `library/coding/one-shot-game.md`.

Before sending it, replace `{{FOLDER}}` with an empty output folder and `{{LIBRARY}}` with the path to this repo. Run `npm install` once in `parts/web-game-harness`.

## Runs

| Run | At 25 s | Build time | Files |
|---|---|---|---|
| [Opus 5.6 (Claude Code)](generations/opus-5.6-claude-code/) | <img src="generations/opus-5.6-claude-code/stills/t25.jpg" width="260"> | 28 minutes, no follow-ups | [game](generations/opus-5.6-claude-code/index.html) · [notes](generations/opus-5.6-claude-code/NOTES.md) |

### Opus 5.6 (Claude Code), 2026-12-23

One fresh agent got the first version of the brief and nothing else. The stills are ours, on a seed it didn't use for its own pictures. We reran its 11 tests and all pass. **No person has played it yet.**

![Six moments from one run](generations/opus-5.6-claude-code/stills/sheet.jpg)

What reads well:
- The goal is clear in every frame, and orange always means help.
- The flood changes the land: by 115 s the path is a strip between two sheets of water.
- Paying attention pays off. A simple player that ignores warnings lost all 40 runs, and one that obeys them won 37.

Weak spots:
- The brightest flash washes the whole ground to near white.
- The glow over the lighthouse looks more like a column of fire than a beam.
- Long grass hides part of the warning ring.
- Rain falls inside the huts.
- It hasn't been tried on a real phone, and nobody has listened to the sound.

### What we changed in the brief afterwards

- Defined "hollow", and asked that warnings can be escaped at walking speed.
- Said it must open by double-clicking. Browsers refuse module scripts opened that way.
- Added a careless and a careful test player. The autopilot's win rate alone says little: a small change in its reaction time moved it from 39 wins to 22.
- Asked for a pause button on phones, a phone target we can measure on a PC, readable flashes and a clean folder at the end.
