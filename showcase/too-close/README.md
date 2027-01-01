---
title: Too Close
for: A multiplayer storm-chasing game with a tornado, cars, lobbies, voice chat and bots
author: David Zarinski (@Pixel369)
source: https://x.com/Pixel369/status/2135592256501608496
made_with: Claude Opus (version not stated) + three.js (WebGPU/TSL) on the Spawnite engine
kind: game
code: https://github.com/spawnite/arcade/tree/main/too-close (code MIT-0; engine closed; art and sounds vary)
added: 2026-12-23
engine: three.js on Spawnite
tested: not run here
tags: [game, multiplayer, tornado, storm, weather, cars, lobbies, voice-chat, bots, three-js, webgpu]
---

# Too Close

A multiplayer storm-chasing game in the browser: everyone drives after the same tornado, the closest car scores fastest, and rivals slam you into it. The tornado is one ray-marched shader, and the game has lobbies, quick play, voice chat and bots that give up their seats to people.

- **Play:** https://spawnite.com/games/too-close/85618478
- **Code:** `references/spawnite-arcade/too-close`, or [on GitHub](https://github.com/spawnite/arcade/tree/main/too-close)
- **Prompt:** not published
- **Study:** `studies/too-close.md`

## How it was made

The author says they asked Opus for a storm-chasing game, and that 14 hours later it had lobbies, voice and matchmaking with no server set up. Rooms, queues and voice come from the Spawnite platform; the game configures them in about 40 lines (`src/room.ts`).

The repo includes the agent's working rules (`AGENTS.md`), the tests, and the Python scripts that shape the cars.

## Read with care

- The author is one of the two copyright holders named in the Spawnite engine license, so the post is also promotion for it.
- "14 hours" is the author's claim. We read the code but didn't play or run the game.
- The README's speed figure is about 58 FPS with eight cars, Medium, 1080p, on an RTX 2070. It's their own measurement.
- **Licenses:** the game code is MIT-0, the tornado included. The engine (`@spawnite/engine`) is closed, and a game that includes it can only be made public through Spawnite. Files marked `platform` in a `catalog.json` may only be used in games on Spawnite's engine; `cc0` files are free anywhere.
