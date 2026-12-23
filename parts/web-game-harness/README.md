---
name: Web game harness
kind: part
for: Building a browser game an agent can play and photograph by itself, at any second, the same way every time
engine: any browser game (canvas, three.js, WebGL2, WebGPU)
license: MIT (our own)
cost: none
tested: 3 test groups pass in Chrome on Windows, 2026-12-23; used for the whole Stormrunner test run
tags: [testing, autopilot, screenshots, contact-sheet, threejs, browser, game-loop]
added: 2026-12-23
---

# Web game harness

Two files. `game-loop.js` runs the game in fixed steps with seeded chance. `shoot.mjs` lets an autopilot play to the seconds you name, saves a picture of each, joins them into one sheet and reports anything broken.

This is the piece that lets an agent see its own work. Use it from the first hour of any browser game.

## Use it

1. Copy `game-loop.js` next to your game.
2. Describe the game to `startGame`: `create`, `step`, `render`, `readInput`, `autopilot`, `summary`. `example/index.html` is a whole game in 40 lines.
3. In this folder run `npm install` once, then:

```bash
node shoot.mjs path/to/game --t 0,5,20,60 --seed 1 --out shots
```

It prints JSON and exits with 1 if the page crashed, a file was missing, a picture came out almost empty, or the graphics card wasn't used. Look at `shots/sheet.png` yourself: it catches broken, not ugly.

## Two rules make it work

- **`step` never reads the clock or `Math.random`.** Use `dt` and `rng`.
- **`render` never changes the game.** It may run more or less often than `step`.

## Good to know

- `?seed=5` plays one seed. `?manual` waits for the tool.
- `window.game` stays in the page, so a player could use it to cheat a local score. Remove it if scores matter.
- It finds Chrome, then Edge. Set `CHROME_PATH` for another browser.
- Loading work must be finished, or awaited, before `startGame` is called.

## Check it

```bash
npm test
```
