---
title: Hogwarts After Dark
for: Seeing how big a browser world made only in code can get
author: Call Me Sensei / Hyperbond Studio (@juminoz, co-founder)
source: https://x.com/juminoz/status/2131618062478778389
made_with: GPT-6.3 Astra (Ultra effort). three.js r187, WebGL2, Web Audio, plain JavaScript, Vite
kind: world
code: in repo (no license for its own code; three.js is MIT)
prompt: not published (3,140 requests across 42 threads, heavily steered)
added: 2026-12-12
engine: three.js
tested: not run here
tags: [three-js, webgl2, castle, village, forest, lake, crowds, night, music, procedural]
---

# Hogwarts After Dark

**This is a benchmark for what AI can make with three.js and plain JavaScript.** It's a whole explorable castle, village, forest, lake, train and score. It has **no model, texture or audio files**: every mesh and texture is made in code, and the music is synthesized in web workers.

- **Live:** https://www.callmesensei.app/experiments/hogwarts-after-dark/live (WebGL2, desktop, press B for sound)
- **Page, with the 7:51 film, timelapse and 38 build checkpoints:** https://www.callmesensei.app/experiments/hogwarts-after-dark
- **Code:** https://github.com/call-me-sensei-app/hogwarts-after-dark at `701d5eb` (2026-12-12). 80 files, about 1.4 MB.
- **Study:** `studies/hogwarts-after-dark.md`

## What's in it

- a 48-second opening film, a guided tour of 40 locations, and free walking or broom flight (WASD, F to switch walking and flying)
- the path from the station through the village and up to the castle; a moving staircase, a hidden passage and a two-player chess game
- 200+ background students in the hall; windows that show the grounds; a soundscape that follows you
- One JS file per place or system: `castle.js` (58 KB), `hall.js` (70 KB), `library.js` (68 KB), `forest.js` (79 KB), `village.js`, `train.js`, `stairs.js`, `lessons.js`, `villagers.js`, `soundscape.js`, `score.js`, `tour.js`, `sky.js`, `terrain.js` and more.

## Build numbers (from the author's page)

| | |
|---|---|
| Active build time | 2 h 22 m |
| Tokens | 429.4 M (424.09 M cached input, 4.20 M new input, 1.13 M output) |
| Requests | 3,140 across 42 threads |
| API-equivalent cost | $248.27 |
| Captures | 3,412 (38 checkpoints in the build log) |

## Read with care

- **IP.** This is an unofficial fan version of Warner Bros' Hogwarts. Keep it as a reference for technique and scale only. **We don't build recreations of existing franchises.** Use the methods for original worlds.
- **No license** for the app code. Read it and learn from it; don't copy it into your projects. Not linked as a submodule for that reason.
- **The author's own limits:**
  - some interiors load at doorways
  - many shops and towers are exterior only
  - the students follow scripts, with little face detail
  - it's unoptimized, and some scenes run at about 25fps on an M5 Max
  - he aimed for breadth, not quality
- **The claims are the author's.** That includes "no assets needed" and "no use for Claude now". The build stats are in `main.js` (line ~80) and on the page.
