---
title: Starglade
for: A sci-fi pixel-art battle game where an image model made all the art
author: Kevin Ngo (@kevin_t_ngo)
source: https://x.com/kevin_t_ngo/status/2131041299927339474
made_with: Claude (code, with a planner/lane agent setup) + Nano Banana 3 on fal (all art, and sound effects drawn as spectrograms) + ElevenLabs (music, voices); custom WebGL2 engine, TypeScript, Vite
kind: game
code: in repo (no license stated)
prompt: https://github.com/kevintngo/starglade/blob/main/BRIEF.md
added: 2026-12-11
engine: WebGL2
tested: not run here
tags: [game, pixel-art, moba, abilities, minions, bot, hud, nano-banana, sound]
---

# Starglade

A top-down 1v1 MOBA in sci-fi pixel art that runs in the browser: a three-lane map, two champions with full ability kits, minions, a bot and a HUD. **Every picture in it started as a Nano Banana 3 image**: the map, the characters, the spells and the HUD. Even the **sound effects** started as images. They were painted as spectrograms and turned into audio by a script.

- **Play:** https://kevintngo.github.io/starglade/
- **Breakdown video:** [the X post](https://x.com/kevin_t_ngo/status/2131041299927339474) (2 min 34 s, 2026-12-10)
- **Code:** https://github.com/kevintngo/starglade (last commit 2026-12-10, no license file)
- **Prompt:** [BRIEF.md](https://github.com/kevintngo/starglade/blob/main/BRIEF.md). It's the whole brief and the contract for every agent, about 14,500 words over three rounds. Real generation prompts are saved next to their outputs in `art-src/`, for example `art-src/brand/prompts.json` and `art-src/audio/reference_prompt.txt`.
- **Study:** `studies/starglade.md`

## How it was made

According to the README and BRIEF.md:
- **A planner agent ("Fable") owns the brief.** Other agents each work in their own "lane" (champion, props, map, effects, HUD, audio, engine) and write only to their own folders.
- **Art:** Nano Banana 3 on fal, with style key images passed as references. Python scripts in `tools/` cut the images out, turn them into true pixel art, lock them to a palette and pack them into atlases.
- **Sound effects:** each one is a single image. The top 75% is a 3×3 sprite sheet of the animation, and the bottom 25% is a spectrogram timed to those frames. `tools/audio/` turns the spectrogram into a WAV.
- **Music and voices:** ElevenLabs.
- **Code:** written with Claude. It's a WebGL2 renderer with G-buffer lighting and a fixed 60 Hz simulation, plus Playwright "tour" scripts that play a match and check the rules.

## Notes

- No license is stated, so this is a reference to study and learn from, not code to copy.
- I read the repo but didn't watch the video.
