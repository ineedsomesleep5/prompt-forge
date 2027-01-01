---
title: Unreal Night Raid prompt and the "AI game studio" workflow
for: Prompting an Unreal shooter mission step by step, with numbers, checks and rollbacks
source: https://x.com/0xKense1/status/2130676295730155525
author: Kensei (@0xKense1)
target: claude (Claude Code, Opus 5.5 builder, Fable 5.2 director, Unreal Engine 5.8)
tags: [unreal, game, step-gated, numbers, subagents, workflow]
added: 2026-12-10
engine: Unreal
cost: unknown
tested: not run here
---

# Study: Unreal Night Raid prompt and the "AI game studio" workflow

Two sources: the 376-word mission prompt (`showcase/unreal-night-raid/prompt.md`) and the author's 13-step workflow article ([link](https://x.com/0xKense1/status/2121711055118213154)). The article's own prompts didn't come through (they were embedded blocks), so this covers the mission prompt and the guidance around the article's prompts.

## The prompt's structure

An opening line (who, what engine, how it works: "through the editor's Python and the cooked game"), then one rule for the whole job: **"One step at a time, stop after each step with stills and numbers."** Then eight numbered steps: map → look → player → shooting → enemies → player damage → checks → versions.

## What it does well

- **Step gates.** The agent stops after every step and shows stills and numbers. The human approves before the next step, so mistakes don't get copied forward.
- **Numbers everywhere a word would be vague.** "~150 m" approach, cover "every 8-12 m", fights "at 15-40 m", lamps "every ~25 m", gun "~25% of the screen width at the hip", health back "after 4 s", "frames over 50 ms", "0 cook errors".
- **A route, not a map description.** The level is a sequence of spaces with a fight distance each (tight street → wide crossing → shop → stairs → roof), which is how players experience it.
- **Behaviour as a ladder.** Enemies go unaware → suspicious (from sounds and seen bodies) → alarm (only if one really sees you) → cover, bursts that tighten, flanks, reloads behind cover. Each rung is testable.
- **Performance is a rule with a consequence:** "If a change costs frame rate, roll it back and say why."
- **Never lose work:** "Save each step as a new version, keep the old one, and give me a launcher to play."
- **"No flat untextured surface anywhere"** names the most common look failure directly.

## What we'd change

- It's a summary written after the build, not what actually ran, so it can't be rerun to get the same game. A published prompt should be the exact one.
- "Pick one real street of the city" leaves the city unnamed.
- No final-reply spec: what should the last message report (fps per area, build path, known issues)?
- Steps 7 and 8 are rules for every step, not steps; they'd read better as a short "For every step" block at the top.

## Lessons from the article

The article's best material is the one-line reason after each instruction. The ones that apply to any agent build:

- **Put the stop line in the prompt**, "because a setup agent with no end keeps going into the next job."
- **Read back every change.** A tool can return true and change nothing (a colour written as `{"R":255}` is ignored). Have the agent read each change back.
- **Read the status of every tool call**, because many tools report failure inside a reply that arrives without an error.
- **"If a route fails, stop and say so"**, because a silent workaround looks finished in a screenshot.
- **Give every task a number to print**, because a screenshot can look finished while a count shows the work isn't.
- **Scale only after the first piece passes** its numbers and your eyes, because every later piece copies the first one's mistakes.
- **A status report never ends the turn**, or each status becomes an idle stop in a long queue.
- **Make long jobs resumable**, because a heavy job can crash the tool halfway.
- **Measure only the real build** (cooked, not in-editor), because the test setup adds problems the product doesn't have.
- **One bug report shape:** "Steps: ... Expected: ... Actual: ... Find the cause before you change anything." If two fixes fail, roll back and ask again in a smaller piece.
- **Split roles by model:** a director model writes the plan, a builder model does the work, a tester checks it; each as a subagent with its own instructions.

## Steal this

Added to `engine/patterns.md`: **Step gates with stills and numbers**, **Roll back what costs**, **Read back every change**, **Fail loudly**, **Count, don't eyeball**, **First piece first**, **Bug report shape**.
