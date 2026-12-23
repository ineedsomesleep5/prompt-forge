---
name: Handcraft (64 reusable hand animations)
source: https://github.com/kevintngo/handcraft
author: Kevin Ngo (@kevin_t_ngo)
license: MIT (three.js notice in NOTICE)
target: any agent and engine (three.js/glTF, Blender 5.2, Unreal Engine 5.9)
tags: [animation, hands, retarget, grips, interaction, threejs, blender, unreal, gpt-astra]
added: 2026-12-17
engine: Unity, Unreal, Blender, three.js
cost: low
tested: used in Starved Games (grip layer)
for: 64 hand and grip animations, retargetable to your rig
kind: library
install: git submodule update --init references/handcraft
---

# Handcraft: 64 hand animations you can retarget

Post: https://x.com/kevin_t_ngo/status/2133386894805475346 (2026-12-17) · Demo: https://kevintngo.github.io/handcraft/ · Copy: `references/handcraft` (submodule, at `af2c578`, 2026-12-16)

Made by GPT-6.3 Astra, according to the author. It's 64 hand motions at 60fps, and each works for the left or right hand. Examples: catching a rope, drawing with a stylus, passing a ball, carrying a case, carrying a weighted bar. The author's suggested use is to point your agent at the repo and ask it to adapt the animations to your character's rig.

## What's in it

- **`library/hands.glb`:** finger tracks plus an optional wrist layer. **Joint masks** (`bindings.json`), **events** (`catalog.json`) and **object paths** (`objects.json`).
- **Interaction rig** (`library/interactions.md`): 128 sided actions with weight and prop response baked into editable tracks. The fingers tighten before a lift, the wrist gives under load, and the finger pads flatten on the prop.
- **`retarget/`** (`fit.js`, `adapter.js`, `glb.js`): fits the clips to your rig, running locally in the browser.
- **Blender:** `blender/Handcraft.blend` and `blender/Interactions.blend` (Blender 5.2). **Unreal:** `unreal/Plugins/Handcraft` (UE 5.9).
- **Tests** (`tests/*.test.mjs`) and `tools/audit.mjs`, which check the library.
- In the demo, **Export clip → Full interaction** gives a self-contained GLB with the reference hands and the prop. **Finger layer** keeps your own character's reach and adds only the fingers.

## How to use it

- **Grips and hand detail** on any rigged character: weapons, props, climbing, catching, two-handed holds. Layer the finger tracks over your own body animation.
- Fit the clips to your character and prop sizes *before* adding live physics. That's the README's advice.
- Check after retargeting: run a pose gate (joint limits, fingers passing through the prop, thumb opposition) and render close-ups of each grip from 2 angles.
- It's MIT, so it's safe in open-source releases. Keep `LICENSE` and `NOTICE` and credit Kevin Ngo.

## Related

- Same author: `showcase/starglade/`, `studies/starglade.md`
- Hands in film: Meng To's "What the Hand Remembers" skills (`skills/mengto-skills.md`). The hands guide in `studies/cpp-3d-styles.md`.
- Making assets: `toolkits/ai-3d-game-stack.md`
