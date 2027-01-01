---
title: One-shot game brief
for: Asking a coding agent for a complete small game in one go, with proof that it works
category: coding
target: claude, gpt
tags: [game, browser, unity, one-shot, gates, autopilot, tests]
score: not scored
status: tested once through `briefs/stormrunner/`; improved after that run, not rerun
added: 2026-12-23
engine: any
---

# One-shot game brief

Fill the placeholders and send it to a coding agent. It asks for a small game that is finished, with proof that it works. Expect a good first playable version, not a released game: the feel still needs a person.

**Knobs:** the squeeze is the most important one. A game needs two pulls that fight each other, such as safe low ground that later floods. If you can't write that sentence, the brief isn't ready.

**What the first test run taught us:** give a number for every word the rules depend on ("hollow", "near", "warning"). Check that a warning can be escaped at walking speed. An autopilot's win rate alone says little, so compare a careless player with a careful one.

```text
Build a complete, playable {{browser game with three.js | Unity 6 URP game}}, "{{TITLE}}": {{ONE SENTENCE: who you are, what you do, what fights you}}. It should feel {{ONE WORD}} in the first ten seconds and fair every time you lose.

The one goal is a game someone plays twice. A smaller game that is finished beats a bigger one that isn't.

My library is at {{PATH TO PROMPT-FORGE}}. Read its AGENTS.md first and use what fits: `catalog.json` lists everything, `parts/` holds tested code. Keep every credit.

## The game
One run lasts {{MINUTES}}. {{START AND GOAL}}
**Moving.** {{VERBS, WITH NUMBERS}}
**The threat.** {{WHAT HURTS YOU, HOW IT WARNS YOU, HOW LONG BEFORE}} A player who reacts within half a second must be able to escape.
**The squeeze.** {{WHAT MAKES THE SAFE CHOICE STOP BEING SAFE}}
**The temptation.** {{OPTIONAL REWARD IN A BAD PLACE}}
**Ending.** Winning and losing each say why in one line. One key starts again at once. The best score is kept.

## The look
{{PLACE, LIGHT, PALETTE, ONE COLOR THAT ALWAYS MEANS HELP}}
**Never:** {{THREE BANS, WITH REASONS}}

## Sound
{{WHAT IS HEARD AND WHAT EACH SOUND TELLS THE PLAYER}}

## Rules for the code
- Fixed steps, seeded chance, and drawing that never changes the game. In a browser, build on `parts/web-game-harness/`.
- An autopilot that plays with only what a player can see. It must win some seeds and lose others.
- A careless player that ignores warnings, and a careful one that obeys them.
- Rules in files with no engine code, so they can be tested without drawing.
- Every designer number in one tuning file, with a comment.

## Performance
{{FRAME RATE, RESOLUTION, NAMED HARDWARE}}. Three quality levels. {{HOW IT OPENS: double-click offline, or a web address}}

## Delivery
Work only inside {{FOLDER}}. The game, its tests, a contact sheet, and NOTES.md: what you built, what you cut, measured frame time, what you could not check.
Tests: same seed, same run; {{TWO RULES THAT MUST NEVER BREAK}}; over 40 seeds the autopilot wins 20% to 80%, the careless player under 10%, and the careful one far more.

## Work in gates
1. Rules, with plain boxes. 2. Feel. 3. Look. 4. Finish: title, settings, endings, performance.
Look at the contact sheet after each gate, list the three worst things, fix them. After three attempts with no progress, take the simpler version and write it down.

## Final reply
Where it is, test output, win rate, frame time and how you measured it, and what you could not check. Delete leftovers you made. Say plainly that no person has played it yet.
```
