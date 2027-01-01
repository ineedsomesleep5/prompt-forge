---
title: Wave Ride (surf inside a giant wave)
for: Surfing inside a giant glowing wave, with its full prompt
author: Prasenjit Nayak (@prasenx, StarKnightt)
source: https://x.com/prasenx/status/2135795913511837700
made_with: Claude Code + Opus 5.6 (high effort), with the world-taste skill
kind: interactive
code: in repo (MIT)
prompt: https://github.com/StarKnightt/wave-ride/blob/main/PROMPT.md
engine: three.js
tested: yes, on an RTX 2070 SUPER at 1080p (about 67 fps while riding)
added: 2026-12-23
tags: [water, ocean, wave, surfing, spray, foam, dolphins, sunlight, webgpu, three-js]
---

# Wave Ride

You surf inside a huge breaking wave, with sunlight glowing through the wall and dolphins swimming inside it. Watch a 48-second film, or ride it yourself. The wave, light, spray, dolphins and sound are all made in code, with no image, model or audio files.

- **Ride it:** https://starknightt.github.io/wave-ride/ (Chrome or Edge on a computer; no phone controls)
- **Repo:** `references/wave-ride` · **Prompt:** `PROMPT.md` in the repo, unedited
- **Study:** `studies/wave-ride.md`
- **Skill it used:** `skills/world-taste.md`
- **Posts:** the [first post](https://x.com/prasenx/status/2135372183044059479) and the [video on how it was made](https://x.com/prasenx/status/2135795913511837700)
- **More by the same author:** `toolkits/prasenjit-builds.md`

## How it was made

- One long prompt plus his skill, then "a few rounds of fixes" after he played it.
- About 3 hours and 620,000 output tokens, fixes included.
- The prompt made the agent build only the wave first, then stop and wait for his go-ahead before adding anything else.
- A separate critic agent compared pictures of it with 26 real photos, for four rounds.

## What we saw when we ran it

- Ready in 4.7 seconds from a local copy, with no errors.
- Riding: 67 to 69 fps, and the slowest 1% of frames took about 23 ms. A smooth 60 fps allows 16.7, so there are small dips.
- Riding, pumping for speed, climbing, wiping out and the drone view all worked.
- The view from inside the wave is the best part. In the drone view, the white water looks a little like snow.

## Read with care

- **The critic never passed it.** The last round still listed 8 major problems and called it "a good console game or game trailer". He worked on all 8, but no critic judged the result.
- **It isn't quite one prompt.** He says so himself, and the build log lists notes he gave along the way.
- Time and token counts are the author's. We didn't transcribe the voice-over in his video.
