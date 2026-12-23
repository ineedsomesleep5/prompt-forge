---
name: Sierra Water (real-time river and lake for three.js)
source: https://patch.gg/rehan/sierra-water
author: rehan (@rehan_shei)
license: code MIT; original art CC BY 4.0; Poly Haven maps CC0 (keep CREDITS.md and licenses/)
target: any agent; three.js r180 + Vite, WebGL2
tags: [water, river, lake, fluid, simulation, threejs, block, patch, gpt-astra]
added: 2026-12-17
engine: three.js; solver ports to any engine
cost: high for the full scene, low for the solver idea
tested: used in Starved Games (flow solver ported to C#)
for: Rivers, lakes, wakes and a flow solver
kind: library
install: git submodule update --init references/sierra-water
---

# Sierra Water: a river and lake you can drop into three.js

Post: https://x.com/rehan_shei/status/2132964165874782597 (2026-12-15) · Live and source: https://patch.gg/rehan/sierra-water (v1.2.1, head `263fa89`, 2026-12-16) · Clone: `https://git.patch.gg/rehan/sierra-water.git` · Copy: `references/sierra-water` (submodule)

The author says GPT 6.3 Astra ran "continuously for 72 hours studying fluid dynamics research" to build it. That's his claim. The repo is real, open source and has tests.

## What it does

- A **depth-averaged river solver** (`src/hydro.js`) with moving sediment and erosion. It runs without a canvas in metres, with discharge set in m³/s.
- **Wind waves, shore refraction, caustics, boat wakes and hull reflections.** One water field drives the moving bed, the boat motion and the surface shading.
- **Activities:** drive a runabout, paddle a kayak, drain the lake (a whirlpool, and a flooded village appears), race 1,000 paper boats.
- **Controls:** light (morning, noon, dusk), wind 0–150%, clarity 40–160%, flow 24–120 m³/s, and a polarizing-filter toggle.
- **Robust startup:**
  - it starts with lighter shading while the full shader compiles
  - it retries a failed WebGL start with smaller targets
  - it drops resolution when frames get slow
  - `?low` and `?high` quality tiers, and a 2D fallback (`?lite`)

## How to use it

- **Whole scene:** `createSierra(canvas)`, then `set({scene, light, wind, flow, clarity})` and call `frame(dt)` from your own loop. `ripple(u,v)` makes a ripple. `ctx` exposes the renderer, camera and water passes.
- **Just the physics:** import `createHydro()` from `src/hydro.js` and `sample()` velocity, depth and gravel at a point. Use it for your own boats, floating props or game logic.
- **Custom boats:** copy the surface-probe approach in `src/kayak.js`.
- **Before release:** run `npm test` (Node 24, half-float tests) and `pch check --seconds 45`.
- **Credit:** keep `LICENSE`, `CREDITS.md` and `licenses/`. Art is CC BY, so credit the author.

## Related

- How to design the water look: `studies/realistic-threejs-room-tips.md` (optics, sound)
- Scenery around the water: TreeGen in `toolkits/ai-3d-game-stack.md`
- Patch itself (it hosts games as repos, with blocks like this): available here through the Patch tools
