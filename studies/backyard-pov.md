---
title: Backyard POV, a photoreal Blender film by 20 agents (prompt and code study)
for: Natural-looking grass, trees, wind and eyes adapting to light, and running a team of agents on one build
source: https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov
author: Rez (RezAIT00), no license stated
target: claude (Claude Code, 20 Opus 5.6 agents, xhigh)
tags: [blender, photoreal, agent-team, grass, trees, wind, exposure, first-person, film, unity]
added: 2026-12-23
engine: Blender
cost: offline; about 9 s a frame on an RTX 3090 by the author
tested: not run here
license: none stated (ideas only)
---

# Study: Backyard POV

We read the contract, 9 of the 20 briefs, the notes, and parts of the wind, eye, lawn, tree, render and checking code, at commit `d913075`. We didn't run it. Paths are under `prompts/backyard-pov/`; code is in `generations/opus-5.6-claude-code-team/source/`.

**No license is stated.** Everything below is the idea in our own words. Write new code from it; don't copy theirs.

## Why it looks real

1. **The brief asks for an ordinary place.** "NOT archviz, NOT a game, NOT a showroom." For every object it asks what a photo would really show: worn, dusty, faded, mismatched.
2. **Giveaways are listed up front.** Too clean, too uniform, repeated copies, perfect edges, plastic shine, missing contact shadows, greens that are too strong, everything equally sharp.
3. **Detail goes where the eye goes.** Each agent checks its area's screen time and nearest distance along the camera path before modelling.
4. **One wind moves everything.** Grass, leaves, curtains, laundry and the sound of wind all read one function.
5. **The eye is simulated, not only the camera.** Gaze moves first and the head follows. Brightness adapts from room to garden. Edges soften away from the gaze.
6. **Real sources.** Photo-scanned textures, leaf scans, motion-capture walking data, and only recorded sounds.

## How 20 agents stayed out of each other's way

- **One contract, then one brief each.** The contract holds the film, the hard rules, who owns what, and the quality loop. Briefs hold only that agent's job.
- **One published file per agent.** Each works in its own folder and publishes one file. A shared assembler links them, and shows a grey box for anything missing, so there is always a whole scene to judge.
- **Shared facts are code.** Floor plan, ground height, wind and event times are files to import, never numbers to retype.
- **A checker before publishing.** `core/check.py` gives FAIL or WARN on triangle and texture budgets, missing files, and things outside their area.
- **A queue for the graphics card.** One render slot, first come, first served, and it waits until enough memory is free.
- **A critic who builds nothing.** It collects reference photos first, scores every area from 1 to 10, and sends at most five ranked notes per round, each with a picture and a suggested fix.
- **Rules get a test.** "No hands in the picture" became a script that projects every arm point through the camera for all 1,800 frames. The author reports 0 frames failing.
- **Freeze, then render.** The long render reads a frozen copy, and refuses to start without an approval file.

## The parts worth learning from

### Wind (`core/wind.py`)

- Strength is a pure function of time and place, so any frame can be drawn alone.
- **Gust fronts travel** across the yard at 3.6 m/s, with a ragged front and small eddies. Near the house it is calmer.
- A gust rises fast and fades slowly. There are planned lulls as well as gusts.
- **Lean downwind, then flutter.** Things lean with roughly strength to the power 1.6 and never swing evenly around upright. On top comes each thing's own rhythm: grass about 2 Hz, leaves 3 to 6, branches under 1, trunk 0.3.
- **The classic bug:** multiplying time by wind strength inside a sine makes the motion run away. Change how far it moves, not how fast.

### Grass (`work/LAWN/protos.py`, `maps.py`)

- About 26,700 clumps placed from a set of prototypes: several species, dead blades, clover, mown tips.
- **Dead matter does the yellowing.** The green stays dull, and straw-coloured blades and tips shift the lawn's colour. Most game grass is one strong green.
- **Clumps flop to one side.** A tuft that spreads evenly looks like a star.
- **Maps decide what grows where:** worn soil along the walking line and at doorways, taller fringe at fences, trunks and rocks, moss and thin grass in shade, dry patches in sun, clover in blobs.
- Feet press blades down, and they recover over time.

### Trees (`work/TREES/skel.py`, `briefs/09-trees.md`)

- The skeleton grows toward points scattered inside a lumpy crown shape (space colonisation). Branch thickness follows from what each branch carries.
- Leaves are real shapes, not big see-through cards. Many small, irregular gaps let the sky through.
- The brief asks for dead twigs, a scar from a cut limb, moss on one side and a few yellow leaves.

### Eyes adapting (`post/adapt.py`)

- Two speeds at once: a quick part (0.2 to 0.45 s) and a slow part (about 1.5 s).
- **Exposure follows the place, not the view.** Glancing at something dark counts for under half. That stops the pumping that makes automatic exposure look cheap.
- The dark dip on coming indoors is capped at about one stop, and the author shortened the recovery, because the true speed "looks like a mistake" on a small screen.

## Using it in games (Starved Games)

The rendering doesn't carry over: this is 9 seconds a frame, and a game has 0.016. The rules for placing and moving things do, and most cost little.

| Idea | What a player would notice | Likely cost |
|---|---|---|
| Ground maps: worn paths, taller grass at rocks and trunks, straw in the green | Ground stops looking bare and painted on | Low if baked into the terrain; more blades cost more |
| One wind with travelling gusts, shared by grass, trees, cloth and sound | You see a gust cross the field and hear it arrive | Low, in the vertex shader |
| Exposure by place, two speeds, capped | Leaving a cave blinds you briefly; shade stays readable | Very low |
| Trees grown inside a lumpy crown, leaning clumps, small sky gaps | Woods stop repeating | Offline to make; phones need lighter versions |

Starved is painted, not photoreal. Take the variety and the motion, not the realism.

## What we'd borrow for our prompts

- "For every object ask what a photo of this would really show."
- A list of giveaways the agent must hunt for after every render: "write down the three things that most give it away".
- "'It rendered' is not 'it looks real'."
- Give a rule that matters its own pass or fail script.

## Limits

- The author lists weak spots: the door frame fills the view for about two seconds, his body is missing between chair and lawn, and some shrub leaves are plain up close.
- The agents checked the sound by measurements only. They can't listen.
- It cost about $332 in tokens for one minute of film. A smaller team on one scene is a better first test.
