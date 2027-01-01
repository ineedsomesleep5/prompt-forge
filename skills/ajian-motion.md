---
name: Ajian Motion (200 body animations and a tool that makes more)
source: https://github.com/Ajian-Motion/ajian-motion
author: TY (@dycwjb5992363)
license: MIT (the preview character is separate, non-commercial)
tags: [animation, parkour, vault, ladder, cover, locomotion, turn, stairs, bvh, retarget, unity, blender, humanoid]
added: 2027-01-01
engine: any (BVH or JSON; Unity and others through Blender)
cost: low, ordinary animation clips
tested: on this PC 2027-01-01. All 200 clips measured, and eight played on a Humanoid character in Unity 6000.7. Not used in a game yet. The generator was not run
for: 200 full-body animations (running, vaulting, climbing, cover, pick-ups, stairs)
kind: library
works_with: Codex (bundled skill), any agent for the files
install: git submodule update --init references/ajian-motion
---

# Ajian Motion: 200 body animations

**One line:** 200 ready-made body animations, free to use in commercial games, plus a tool an agent can use to make more.

- **Post:** https://x.com/dycwjb5992363/status/2138961160070390031 (2027-01-01)
- **Preview and download single clips:** https://ajian-motion.github.io/ajian-motion/gallery/
- **Copy:** `references/ajian-motion` (submodule at `f2fcfed`, about 450 MB)

## What's in it

- `Motions/BVH` and `Motions/JSON`: 200 clips, 20 minutes in total, each with a full skeleton of 51 joints, fingers included. Most run at 60 frames a second, and 19 run at 30, 48, 72 or 90.
- `Motions/index.csv`: names in English, Chinese and Japanese.
- `motion.py`: makes new clips from settings such as speed, turn, side and weight. Needs Python with NumPy and SciPy, and Node.
- `.agents/skills/ajian-motion/SKILL.md`: teaches an agent to use all of it.

**There are no fighting moves:** no punches, weapon swings, hit reactions or deaths.

## Clips worth trying in a survival or battle game

| For | Clips |
|---|---|
| Vault a rail or wall without stopping | `flight/RailDash`, `vault/QuickRail`, `vault/HipSwitchCurve` |
| Jump a gap or drop off a ledge and keep running | `cross/Creek`, `flight/AirFast`, `flight/EdgeHigh`, `jump/DownHigh` |
| Jump up onto a low platform | `rise/UpFlat14` |
| Ladder | `climb/LadderWalk`, `climb/LadderCompact` |
| Run into cover, peek, look up | `cover/MovingIn`, `cover/SideWait`, `cover/EyeLine` |
| Sharp turns and sudden starts | `ways/CutLeft`, `ways/CutReturn`, `ways/WaitBurstPass`, `reverse/ApprovedReverse` |
| Grab an item while moving | `pass/FarPass` (walking), `pass/SpeedUp` (running) |
| Carry a crate | `carry/CarryCurve`, `carry/TakeAway` |
| Stumble and recover | `regain/CatchFromRush14` |
| Long parkour runs, for trailers or a chase | the `chain/` group |

## What we measured

- **Feet stay put.** While a foot is planted it drifts 0.7 cm in the middle clip and 3.6 cm in the worst. We used our own checker, not the author's.
- **Hardly any of them loop.** Only 7 of 200 end in the pose they start in. They are one-off moves, so you still need a normal walk and run cycle around them.
- **Few repeats.** No two clips are the same body motion, though many are close variations on one move.
- **They work in Unity, after two fixes.** Eight clips (rail vault, second vault, gap jump, ladder, cover, stumble, sprint-and-reverse, jump) played well on a rigged Humanoid character of our own. Planted feet drifted 2.2 cm at most. Arms and legs pointed 4 to 5 degrees away from the original on average. Flat feet stayed flat, while feet swinging through the air differed more.
- **Hands stay open.** On the ladder they reach the rungs but don't close. Add grips from `skills/handcraft.md`.

## Getting a clip into Unity

**Use `parts/bvh-to-unity/` with `--mirror`, and follow its three Unity steps.** Two things go wrong otherwise, and Unity warns about neither:

1. The files are mirrored compared with what BVH tools expect. Without the fix the body runs back to front, with the head twisted around.
2. Many clips start mid-run. If Unity builds the avatar from such a clip, it takes that pose as standing still, and feet point into the floor. Build it from `rest.fbx`, which the script writes.

We saw both only by looking at pictures.

Then trim each clip and blend it in and out of your run. Move walls, rails and ladders to fit the clip, or adjust hands and feet in the engine, because the clips assume set heights and distances.

## Why it's interesting for prompting

- **The checker names the second.** `python motion.py --check` measures sliding, sinking, sudden jumps and balance, and says when each happens. An agent can go straight to the bad moment.
- **The skill makes the agent say where a motion came from:** new, adjusted, or taken from the library.

## Read with care

- **Don't ship the preview character.** Ajian AC02 may not be used commercially, changed or passed on. The animations are free of that.
- **Keep the MIT license text** and credit the project.
- The author says blending between clips works in their own tests. One commenter doubted it, and we haven't tried it.
- The author says the model learned only from computer-made motion, not from recordings of people. We can't check that.

## Related

- Hands and grips: `skills/handcraft.md`. Free movement cycles: `toolkits/cc0-game-assets.md`. Rigging: `toolkits/character-rigging.md`.
