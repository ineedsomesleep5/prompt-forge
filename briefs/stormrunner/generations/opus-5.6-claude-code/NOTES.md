# Stormrunner

Open `index.html` (a double-click works, no server needed). To watch the autopilot, open it with `?watch&seed=1` and press Play.

## What is here
- `src/tuning.js` holds the designer numbers. `land.js`, `rules.js` and `autopilot.js` contain no drawing. `game-loop.js` is the library file, unchanged.
- `src/shade.js`, `scenery.js`, `courier.js` and `view.js` draw. `audio.js` makes all sound. `main.js` joins them with the menus and controls.
- `vendor/` is three.js 0.188.0. `stormrunner.js` is built from `src/` and `vendor/` by `node tools/build.mjs`, because browsers refuse module files opened from disk. A test fails if it is out of date.
- `test.mjs`: run `node --test`.
- `tools/build.mjs` makes the single script. The agent's other test tools were left out of this copy.

## Choices the brief left open
- A hollow is ground below 3.2 m and a ridge is above 8 m. These are fixed heights, so land colour, flood and the height gauge always agree.
- A strike aimed at you lands 0.6 to 2.4 m to one side, plus some lead if you are moving.
- The first strike lands on the path ahead at 5 s and cannot hit a player who waits. It teaches the ring.
- The run ends at 4:00, when the flood is over the path. Parcels are worth 1 to 3 stars.
- `R` goes straight into a new run. The title shows only on opening, so 0 s on the contact sheet is the title.
- Touch screens have a small Pause button besides the two asked for, because they have no Escape key.

## Cut or simplified
- Rain is still drawn inside huts, though its sound softens.
- Shadows: hills cast them during a flash (not on low quality) and the courier has a soft one. Nothing else casts any.
- Edge smoothing is fixed when the page opens. The rest of the quality setting changes at once.
- The gate stands behind the start, so you only see it by looking back.
- Gates 2 and 3 were built together, so there is no separate contact sheet for gate 2.

## Measured (RTX 2070 SUPER, headless Chrome, seed 1)
Each frame was timed until the card had finished it (one pixel read back), 240 frames at each of 10, 80 and 120 s:

| Quality | Size | Mean | Slowest 5% start at | Worst |
|---|---|---|---|---|
| High | 1920x1080 | 2.2 to 2.5 ms | 2.9 ms | 14.2 ms |
| Medium | 1920x1080 | 1.5 to 1.9 ms | 2.2 ms | 14.3 ms |
| Low | 844x390 | 1.0 ms | 1.3 ms | 13.6 ms |

Running live for 8 s, high quality showed about 132 frames a second, with a worst gap of 14.9 ms.

Autopilot: 29 of 40 seeds won (73%), mean winning time 158 s. A player who follows the path and ignores the rings lost 40 of 40. One who leaves each ring 0.6 s after it appears, and collects nothing on purpose, won 37 of 40.

## Not checked
- No person has played it, so tension, fairness and wanting a second go are untested.
- No real phone. Touch was tested by emulation, and the phone frame rate is unknown.
- The sound was measured (it plays, and no single tone stands out above 2 kHz), but nobody has listened to it.
- Only Chrome was tried.


